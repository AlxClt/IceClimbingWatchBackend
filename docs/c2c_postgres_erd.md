# PostgreSQL database: entity-relationship diagram

The PostgreSQL database (`DATABASE_URL`) is shared by the camptocamp scraper ([c2c_scraper/](../c2c_scraper/)) and the outing weather scraper ([weather_scraper/](../weather_scraper/)). It is separate from the weather pipeline's SQLite database ([weather/](../weather/)), whose `locations.location_id` has no relation to `routes.route_id`.

Each scraper owns its tables and has its own Alembic history, applied at every start:

| Owner | Tables | Migrations | Revision table | Diagram as of |
|---|---|---|---|---|
| c2c scraper | `routes`, `outings`, `outings_mapping`, `orientations`, `orientation_mapping`, `countries`, `countries_mapping` | [c2c/migrations/versions/](../c2c_scraper/c2c/migrations/versions/) | `alembic_version` | `0002` |
| outing weather scraper | `weather_altitude_rules`, `route_weather_altitude`, `outing_weather_fetch`, `outing_weather_daily` | [outing_weather/migrations/versions/](../weather_scraper/outing_weather/migrations/versions/) | `alembic_version_weather` | `0001` |

The weather scraper's tables reference `routes` and `outings`, so the c2c migrations must have run first.

## Diagram

Reading the diagram:
- Columns are nullable unless marked `NOT NULL` (primary key columns are always `NOT NULL`).
- Solid lines are foreign keys. The dashed line is a logical link without a foreign key: `outing_weather_fetch.route_id` records the route whose position was used, but is not constrained.
- `CASCADE` marks foreign keys declared `ON DELETE CASCADE`. The others have no `ON DELETE` action.
- The two Alembic revision tables are not shown.

```mermaid
erDiagram
    %% c2c scraper (revision 0002)
    routes ||--o{ outings_mapping : "has"
    outings ||--o{ outings_mapping : "reports on"
    routes ||--o{ orientation_mapping : "faces"
    orientations ||--o{ orientation_mapping : ""
    routes ||--o{ countries_mapping : "located in"
    countries ||--o{ countries_mapping : ""

    %% outing weather scraper (revision 0001)
    routes ||--o| route_weather_altitude : "CASCADE"
    weather_altitude_rules ||--o{ route_weather_altitude : "gives altitude"
    outings ||--o| outing_weather_fetch : "CASCADE"
    routes |o..o{ outing_weather_fetch : "position used (no FK)"
    outing_weather_fetch ||--o{ outing_weather_daily : "CASCADE, 61 days"

    routes {
        int route_id PK "camptocamp document_id"
        string name
        float lat "NOT NULL, WGS84"
        float lon "NOT NULL, WGS84"
        int snow_ice_mixed "1 or NULL"
        int mountain_climbing "1 or NULL"
        int ice_climbing "1 or NULL"
        int elevation_min
        int elevation_max
        int difficulties_height
        int height_diff_difficulties
        string glacier
        string global_rating
        string ice_rating
        string mixed_rating
        string rock_free_rating
        date last_updated "DATE since 0002"
    }

    outings {
        int outing_id PK "camptocamp document_id"
        date date "NOT NULL, DATE since 0002"
        string conditions
        date last_updated "DATE since 0002"
    }

    outings_mapping {
        int route_id PK, FK
        int outing_id PK, FK
    }

    orientations {
        int orientation_id PK
        string orientation UK "NOT NULL"
    }

    orientation_mapping {
        int route_id PK, FK
        int orientation_id PK, FK
    }

    countries {
        int country_id PK
        string countryName UK "UNIQUE since 0002"
    }

    countries_mapping {
        int route_id PK, FK
        int country_id PK, FK
    }

    weather_altitude_rules {
        int rule_id PK "seeded 1-5"
        string name UK "NOT NULL"
        string description "NOT NULL"
    }

    route_weather_altitude {
        int route_id PK, FK "CASCADE"
        int altitude_m "NULL = Open-Meteo DEM"
        int rule_id FK "NOT NULL"
        float mean_height_diff_m "rule 3 only"
        timestamptz computed_at "NOT NULL"
    }

    outing_weather_fetch {
        int outing_id PK, FK "CASCADE"
        date outing_date "NOT NULL"
        int route_id "no FK"
        float latitude
        float longitude
        int elevation_m "NULL = Open-Meteo DEM"
        float grid_latitude
        float grid_longitude
        float grid_elevation_m
        string timezone
        string source "historical_forecast | archive"
        string model
        date start_date
        date end_date
        string request_url
        string status "NOT NULL: ok | partial | no_location | out_of_range"
        int n_days "NOT NULL"
        float api_weight "NOT NULL"
        timestamptz fetched_at "NOT NULL, indexed"
        int feature_version "NOT NULL"
    }

    outing_weather_daily {
        int outing_id PK, FK "CASCADE"
        date date_local PK
        int days_before_outing "NOT NULL, 0 = outing day"
        int n_hours "NOT NULL"
        float t_min_c
        float t_max_c
        float t_mean_c
        int hours_above_0c
        int hours_air_le_0c
        float precip_mm
        float rain_mm
        float snow_we_mm
        float snowfall_cm
        float fl_min_m
        float fl_mean_m
        float fl_max_m
        int hours_fl_below_alt
        int night_hours
        int night_clear_h
        int night_partial_h
        int night_cloudy_h
        float night_cloud_mean_pct
        int day_hours
        int day_clear_h
        int day_partial_h
        int day_cloudy_h
        float day_cloud_mean_pct
    }
```

## Constraints not shown in the diagram

| Table | Constraint |
|---|---|
| `outing_weather_fetch` | `outing_weather_fetch_status_check`: `status IN ('ok', 'partial', 'no_location', 'out_of_range')` |
| `outing_weather_fetch` | `outing_weather_fetch_source_check`: `source IS NULL OR source IN ('historical_forecast', 'archive')` |
| `outing_weather_fetch` | Index `ix_outing_weather_fetch_fetched_at` on `fetched_at`, used by the rolling 24 h budget |
| `outing_weather_daily` | `outing_weather_daily_night_check`: `night_clear_h + night_partial_h + night_cloudy_h = night_hours` |
| `outing_weather_daily` | `outing_weather_daily_day_check`: `day_clear_h + day_partial_h + day_cloudy_h = day_hours` |
| `countries` | `countries_countryName_key`: `UNIQUE ("countryName")`, added by c2c revision `0002` (NULL names are allowed) |

## Migration history

| Project | Revision | Change |
|---|---|---|
| c2c scraper | `0001` | Baseline: the original 7 tables, with `outings.date`, `outings.last_updated` and `routes.last_updated` stored as strings |
| c2c scraper | `0002` | Merges countries sharing a `countryName` into the lowest `country_id`, makes `countryName` unique, converts the 3 date columns to `DATE` |
| outing weather scraper | `0001` | Creates the 4 weather tables and seeds `weather_altitude_rules` (rules 1-5) |

Column meanings: [c2c_scraper.md](c2c_scraper.md) for the camptocamp tables, [weather_scraper.md](weather_scraper.md) for the weather tables.
