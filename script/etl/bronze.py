"Faz a requisição pra url do bitcoin"
import requests
from script.logs import logger 
import json 
from pathlib import Path 
from script.exceptions import ExtractError
import time
import pandas as pd
import os
from .file import File
class Bronze(File):

    def __init__(self)->None:

        self.URL = "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=1000"
        super().__init__()

    #Faz a requisição
    def _request_(self) -> None:

        countdown = 0

        logger.info("Creating request...")

        while True:

            response = requests.get(url=self.URL)

            if response.status_code >= 400:

                if countdown !=3:
                    logger.warning("Error in request, try again in 3 seconds...")
                    countdown+=1
                    time.sleep(3)
                    continue

                logger.error(f"Error in request: \ncontent: {response.text}\n status code: {response.status_code}")
                raise ExtractError(response.text)

            self.response = response.json()
            break

    #Salva o json
    def _save_df_(self) -> None:

        self.df = pd.DataFrame(self.response, columns=[
            "open_time",
            "open",
            "high",
            "low",
            "close",
            "volume",
            "close_time",
            "quote_asset_volume",
            "number_of_trades",
            "taker_buy_base_volume",
            "taker_buy_quote_volume",
            "ignore",
        ])

        self.save(layer="bronze", df=self.df)

   


   
    #Faz a requisição, salva o json e faz virar df
    def get_external(self) -> pd.DataFrame:

        self.df = self.read(layer="bronze")

        if self.df is None:

            self._request_()
            self._save_df_()
            

        return self.df

        

    




