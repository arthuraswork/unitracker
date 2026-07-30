import requests
from typing import Literal
from tracker.base_collector import AbstractCollector
from enum import Enum
from dataclasses import dataclass

class CoinGeccoCryptoCurrency(str, Enum):
    BITCOIN = "bitcoin"
    ETHEREUM = "ethereum"
    BINANCE_COIN = "binancecoin"
    SOLANA = "solana"
    RIPPLE = "ripple"
    CARDANO = "cardano"
    DOGECOIN = "doge"
    POLKADOT = "polkadot"
    CHAINLINK = "chainlink"
    POLYGON = "polygon"

@dataclass
class CoinGeckoCurrencyCollector(AbstractCollector):
    base_url = 'https://api.coingecko.com/api/v3/simple/price'
    cryptos: list[str | CoinGeccoCryptoCurrency]
    target: Literal['usd', 'rub','eur'] = 'usd'
    name: str = ''

    def __post_init__(self):
        self.name = self.__class__.__name__ if not self.name else self.name

    def collect(self):
        return self.request()

    def request(self):
        response = requests.get(self.base_url, params=[{"vs_currency": self.target, 'ids':','.join(self.cryptos)}])
        return response.json()