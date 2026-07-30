from tracker.collectors.weather import OpenMeteoCollector, OpenMeteoParams
from tracker.collectors.crypto import CoinGeccoCryptoCurrency, CoinGeckoCurrencyCollector
from tracker.unitrack_scheduler import UnitrackScheduler
    
collectors = [
    OpenMeteoCollector([OpenMeteoParams.WIND_SPEED_10M, OpenMeteoParams.TEMPERATURE_2M], lon=54, lat=54),
    CoinGeckoCurrencyCollector([CoinGeccoCryptoCurrency.BITCOIN, CoinGeccoCryptoCurrency.ETHEREUM, CoinGeccoCryptoCurrency.SOLANA])
    ]

sh = UnitrackScheduler(collectors, 1, 'minutes')
sh.do()