from abc import ABC, abstractmethod
from typing import Literal, Any

from utils import Feature

#TODO: Assess whether this subclassing system is useful (maybe for new weather feats with a richer compute method?) 

class RouteAltitude(Feature, name="route_altitude"):

    def __init__(self, altitude_min: int, altitude_max: int) -> None:
        super().__init__()
        self.altitude_min = altitude_min
        self.altitude_max = altitude_max

    def _filter_value(self, val) -> bool:
        if val<self.altitude_min:
            return True
        if val>self.altitude_max:
            return True
        return False

    def compute(self, val, **kwargs) -> Any:
        return val


class OutingYear(Feature, name="outingyear"):

    def __init__(self, year_min: int) -> None:
        super().__init__()
        self.year_min = year_min

    def _filter_value(self, val) -> bool:
        if val<self.year_min:
            return True
        return False

    def compute(self, val, **kwargs) -> Any:
        return val