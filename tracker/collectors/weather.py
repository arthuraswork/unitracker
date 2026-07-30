from tracker.base_collector import AbstractCollector
from dataclasses import dataclass
import requests
from enum import Enum

class OpenMeteoParams(str, Enum):
    TEMPERATURE_2M = "temperature_2m"
    APPARENT_TEMPERATURE = "apparent_temperature"
    RELATIVE_HUMIDITY_2M = "relative_humidity_2m"
    WIND_SPEED_10M = "wind_speed_10m"
    PRECIPITATION = "precipitation"
    WEATHER_CODE = "weather_code"
    CLOUD_COVER = "cloud_cover"


@dataclass
class OpenMeteoCollector(AbstractCollector):
    asking: list[OpenMeteoParams | str]
    lon: float
    lat: float
    #
    description: str = 'collecting meteo data of your city'
    base_url: str = 'https://api.open-meteo.com/v1/forecast'
    name: str = ''

    def __post_init__(self):

        if not self.name:
            self.name = self.__class__.__name__

        self.query_params = {
            'longitude': self.lon,
            'latitude': self.lat,
            'current': ','.join(self.asking)
        }

    def collect(self) -> dict:
        return self.request()

    def request(self):
        response = requests.get(
            self.base_url,
            params= self.query_params
        )
        return response.json()
        