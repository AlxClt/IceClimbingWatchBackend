SELECT DISTINCT
r.route_id,
rw.altitude_m as route_inferred_altitude_start_m,
rw.rule_id as route_altitude_precision, -- the order in rule id reflects its precision from best (1) to worst (5, maybe to be excluded)
r.elevation_max AS altitude_end, 
r.global_rating,
r.ice_rating,
r.lat,
r.lon,
ori.orientation, --concat or leave as it is to augment data with several orientation? (only adding around a 100 rows 9984 vs 9809 on 14/12)
o.date as outingDate,
EXTRACT(YEAR FROM o.date)::int as outingyear,
EXTRACT(MONTH FROM o.date)::int as outingmonth,
o.conditions as conditions
FROM routes r
-- altitude
LEFT JOIN route_weather_altitude rw on rw.route_id = r.route_id
-- orientations
LEFT JOIN orientation_mapping orm ON orm.route_id = r.route_id
LEFT JOIN orientations ori ON ori.orientation_id = orm.orientation_id
-- date and conditions
LEFT JOIN outings_mapping om ON om.route_id = r.route_id
LEFT JOIN outings o ON o.outing_id = om.outing_id
-- countries
LEFT JOIN countries_mapping cm on cm.route_id = r.route_id
LEFT JOIN countries c on c.country_id = cm.country_id
WHERE o.conditions IS NOT NULL AND r.ice_climbing=1 AND c."countryName" in ('France', 'Suisse', 'Italie')