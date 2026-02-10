# Docs:
# https://www.gate.com/docs/developers/apiv4/en/#market-k-line-chart
# LIMIT 1000 items, default 200
# RESPONSE ORDERING:
# Candlestick data for each time granularity, from left to right:
#
# - Unix timestamp with second precision
# - Trading volume in quote currency
# - Closing price
# - Highest price
# - Lowest price
# - Opening price
# - Trading volume in base currency
# - Whether window is closed; true means this candlestick data segment is complete, false means not yet complete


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

ms_week = 604800
session = HTTP(testnet=False)
# session.return_response_headers = True
start_time = 1746576000
end_time = 1747177200

csv_file = 'gateio_obol_spot_data.csv'
if os.path.exists(csv_file):
    os.remove(csv_file)


def write_to_csv(data_arr):

    columns = ['timestamp', 'turnover_usd', 'close', 'high', 'low', 'open', 'volume_obol', 'window_closed']

    df = pd.DataFrame(data_arr, columns=columns)
    df.drop('window_closed', axis=1)
    new_columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume_obol', 'turnover_usd']
    df = df[new_columns]
    # print(df.dtypes)
    df = df.apply(pd.to_numeric, errors='coerce')
    # print(df.dtypes)

    df['date_time'] = pd.to_datetime(df['timestamp'], unit="s")
    df.insert(0, 'label', 'gateio')

    if not os.path.isfile(csv_file):
        df.to_csv(csv_file, mode='a', index=False, header=True)
    else:
        df.to_csv(csv_file, mode='a', index=False, header=False)


while datetime.fromtimestamp(start_time, timezone.utc).date() <= date_minus_eight:
    # Base URL for the API endpoint
    url = "https://api.gateio.ws/api/v4/spot/candlesticks"
    payload = {
        'from': start_time,
        'to': end_time,
        'interval': '1h',
        'currency_pair': 'OBOL_USDT'
    }
    headers = {'Accept': 'application/json', 'Content-Type': 'application/json'}

    response_ob = requests.request('GET', url, params=payload, headers=headers)
    print(datetime.fromtimestamp(start_time, timezone.utc).date())
    start_time += ms_week
    end_time += ms_week
    write_to_csv(response_ob.json())
    time.sleep(5)
