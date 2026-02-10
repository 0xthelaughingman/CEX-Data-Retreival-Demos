# Docs:
# https://bybit-exchange.github.io/docs/v5/market/kline
# LIMIT 1000 items, default 200

# timestamp obol TGE date 7th may UTC/GMT: 1746576000000
# timestamp 13th may 23:00: 1747177200000
# Date and time (GMT): Saturday, 31 January 2026 23:00:00
from pybit.unified_trading import HTTP
from datetime import datetime, timedelta, timezone
import requests
import time
import numpy as np

import pandas as pd
import os

current_utc_datetime = datetime.now(timezone.utc)
date_minus_eight = (current_utc_datetime - timedelta(days=8)).date()

ms_week = 604800*1000
session = HTTP(testnet=False)
# session.return_response_headers = True
start_time = 1746576000000
end_time = 1747177200000

csv_file = 'bybit_obol_spot_data.csv'
if os.path.exists(csv_file):
    os.remove(csv_file)


def write_to_csv(data_arr):

    columns = ['timestamp', 'open', 'high','low', 'close', 'volume_obol', 'turnover_usd']

    df = pd.DataFrame(data_arr, columns=columns)
    # print(df.dtypes)
    df = df.apply(pd.to_numeric, errors='coerce')
    # print(df.dtypes)

    df['date_time'] = pd.to_datetime(df['timestamp'], unit="ms")
    df.insert(0, 'label', 'bybit')

    df.sort_values('timestamp', ascending=True, inplace=True)

    if not os.path.isfile(csv_file):
        df.to_csv(csv_file, mode='a', index=False, header=True)
    else:
        df.to_csv(csv_file, mode='a', index=False, header=False)


while datetime.fromtimestamp(start_time/1000.0, timezone.utc).date() <= date_minus_eight:
    response_ob = session.get_kline(
        category="spot",
        symbol="OBOLUSDT",
        interval=60,
        start=start_time,
        end=end_time,
    )
    print(datetime.fromtimestamp(start_time/1000.0, timezone.utc).date())
    start_time += ms_week
    end_time += ms_week
    write_to_csv(response_ob['result']['list'])
    time.sleep(5)
