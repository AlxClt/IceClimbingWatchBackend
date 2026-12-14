import os
import logging
from pathlib import Path
from typing import Dict
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import create_engine

from abc import ABC, abstractmethod
from typing import Literal, Any

logger = logging.getLogger()

def get_base_outings_data() -> pd.DataFrame :

    dbstring=os.getenv("DATABASE_URL", "")
    engine =  create_engine(dbstring)   

    sql = Path("queries/get_outings_data.sql").read_text(encoding="utf-8")
    data = pd.read_sql(sql, con=engine)

    logger.info(f"{data.shape[0]} rows retrieved")

    return data

class Feature(ABC):
    """
    Implements all filtering and value wise transformations that can be 
    applied to the whole dataset that is pre ML preprocessing
    """

    _name: str

    def __init_subclass__(cls, *, name: str, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        if not name:
            raise ValueError(f"{cls.__name__}: name must be a non-empty string")
        cls._name = name

    def __init__(self) -> None:
        super().__init__()

    @property
    def name(self) -> str:
        return self._name

    def filter_value(self, val) -> Literal[True, False]:
        result = self._filter_value(val)
        if result not in (True, False):
            raise ValueError(
                f"{type(self).__name__}._filter_value returned {result!r}, expected 0 or 1"
            )
        return bool(result)

    @abstractmethod
    def compute(self, val, **kwargs) -> Any:
        """Applies any transformation to the raw feature that is pre ML specific preprocessing"""


    @abstractmethod
    def _filter_value(self, val) -> Literal[True, False]:
        """
        Returns True if the value should be exluded from the data, false otherwise
        """
        ...


