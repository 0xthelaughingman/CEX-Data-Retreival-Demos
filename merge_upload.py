import pandas as pd
import traceback
import os
from dune_client import client
from dotenv import load_dotenv

load_dotenv()


try:
    df_bybit = pd.read_csv('bybit_obol_spot_data.csv')
    df_gateio = pd.read_csv('gateio_obol_spot_data.csv')

    merge_file = 'merged_data.csv'
    if os.path.exists(merge_file):
        os.remove(merge_file)

    combined_df = pd.concat([df_bybit, df_gateio], ignore_index=True)

    combined_df.to_csv(merge_file, mode='a', index=False, header=True)

    dune = client.DuneClient()

    with open(merge_file) as file:
        data = file.read()

    table = dune.upload_csv(
        data=str(data),
        description="OBOL - Bybit & Gateio Spot Candlestick data",
        table_name="obol_cex_spot_data",
        is_private=False
    )



except Exception:
    print("An exception occurred!")
    traceback.print_exc()
