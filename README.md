# UniTrack

Лёгкий фреймворк для периодического сбора данных из внешних API (погода, курсы криптовалют и т.д.) и сохранения их в PostgreSQL в виде JSONB.

Идея простая: пишешь коллектор под нужный API → регистрируешь его в планировщике с нужным интервалом → получаешь историю значений в базе.

## Архитектура

```
AbstractCollector      — базовый интерфейс коллектора (метод collect() -> dict)
├── OpenMeteoCollector       — погода (Open-Meteo API)
└── CoinGeckoCurrencyCollector — курсы криптовалют (CoinGecko API)

UniTracker             — вызывает collect() у списка коллекторов и кладёт результат в StorageManager
StorageManager          — обёртка над psycopg2, инсерт данных в таблицу unitrack (jsonb)
UnitrackScheduler       — по расписанию (schedule) запускает UniTracker.fetch_all()
ThreadManager           — запускает несколько UnitrackScheduler параллельно (ThreadPoolExecutor)
```

Каждый шедулер работает в своём потоке и может иметь собственный набор коллекторов и собственный интервал опроса.

## Требования

- Python 3.10+
- PostgreSQL
- Библиотеки: `psycopg2`, `loguru`, `schedule`, `python-dotenv`, `requests`

Установка зависимостей:

```bash
pip install psycopg2-binary loguru schedule python-dotenv requests
```

## Настройка

Создайте `.env` файл в корне проекта с параметрами подключения к БД:

```env
dbname=unitrack
user=postgres
password=your_password
```

При старте `UnitrackScheduler.do()` сам подключится к базе, создаст таблицу `unitrack` (если её ещё нет) и начнёт работу по расписанию.

Схема таблицы:

```sql
CREATE TABLE IF NOT EXISTS unitrack(
    id SERIAL PRIMARY KEY,
    collector_name VARCHAR(64),
    dtime timestamp,
    data jsonb
)
```

## Пример использования

`main.py` в репозитории отсутствует (добавлен в `.gitignore`), так как содержит реальные API-ключи и адрес развёртывания. Ниже — пример того, как он устроен, просто как иллюстрация использования библиотек:

```python
from tracker.collectors.weather import OpenMeteoCollector, OpenMeteoParams
from tracker.collectors.crypto import CoinGeckoCryptoCurrency, CoinGeckoCurrencyCollector
from tracker.unitrack_scheduler import UnitrackScheduler
from tracker.thread_manager import ThreadManager

# коллектор погоды: опрашиваем раз в 2 минуты
weather_collectors = [
    OpenMeteoCollector(
        [OpenMeteoParams.WIND_SPEED_10M, OpenMeteoParams.TEMPERATURE_2M],
        lon=54, lat=54
    )
]
weather_scheduler = UnitrackScheduler(weather_collectors, 2, 'minutes')

# коллектор курсов крипты: опрашиваем раз в минуту
crypto_collectors = [
    CoinGeckoCurrencyCollector(
        api_key='YOUR_COINGECKO_API_KEY',
        cryptos=[
            CoinGeckoCryptoCurrency.BITCOIN,
            CoinGeckoCryptoCurrency.ETHEREUM,
            CoinGeckoCryptoCurrency.SOLANA,
        ],
        target='usd'
    )
]
crypto_scheduler = UnitrackScheduler(crypto_collectors, 1, 'minutes')

# запускаем оба шедулера параллельно
ThreadManager([weather_scheduler, crypto_scheduler]).run()
```

Скопируйте этот пример в свой `main.py`, подставьте реальные ключи и координаты — и запускайте.

## Доступные коллекторы

### OpenMeteoCollector (погода, Open-Meteo API)

```python
OpenMeteoCollector(
    asking=[OpenMeteoParams.TEMPERATURE_2M, OpenMeteoParams.WEATHER_CODE],
    lon=25.28,
    lat=54.68,
)
```

Доступные параметры (`OpenMeteoParams`): `TEMPERATURE_2M`, `APPARENT_TEMPERATURE`, `RELATIVE_HUMIDITY_2M`, `WIND_SPEED_10M`, `PRECIPITATION`, `WEATHER_CODE`, `CLOUD_COVER`.

### CoinGeckoCurrencyCollector (курсы криптовалют, CoinGecko API)

```python
CoinGeckoCurrencyCollector(
    api_key='CG-...',
    cryptos=[CoinGeckoCryptoCurrency.BITCOIN, CoinGeckoCryptoCurrency.ETHEREUM],
    target='usd',  # 'usd' | 'rub' | 'eur'
)
```

Требует API-ключ CoinGecko (demo-ключ передаётся параметром `x_cg_demo_api_key`).

## Как добавить свой коллектор

Нужно унаследоваться от `AbstractCollector` и реализовать `collect() -> dict`:

```python
from tracker.base_collector import AbstractCollector
from dataclasses import dataclass

@dataclass
class MyCollector(AbstractCollector):
    name: str = 'MyCollector'

    def collect(self) -> dict:
        # любая логика получения данных
        return {"value": 42}
```

После этого коллектор можно передать в `UnitrackScheduler` наравне с остальными.

## Логирование

Все компоненты используют `loguru`. Сбор данных, запись в БД, ошибки и остановка по `Ctrl+C` логируются в консоль.

## Известные ограничения

- Планировщик (`schedule`) синхронный и блокирующий — параллелизм достигается за счёт отдельных потоков в `ThreadManager`, а не asyncio.
- `StorageManager` хранит соединение с БД как атрибут класса — при работе нескольких потоков одновременно используется одно и то же соединение.
- Ключи API в примерах — тестовые/демо, для продакшена храните их в `.env`, а не в коде.