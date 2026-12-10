"Faz a requisição pra url do bitcoin"
import requests
from script.logs import logger 
import json 
from pathlib import Path 
from script.exceptions import ExtractError
import time
import pandas as pd
import os
class Extract:

    def __init__(self)->None:

        self.URL = "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=1000"
        self.BASE_DIR = Path(__file__).resolve().parent.parent.parent / "data"
        self.BASE_DIR.mkdir(exist_ok=True)
        self.storage_path = self.BASE_DIR / "storage"
        self.storage_path.mkdir(exist_ok=True)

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
    def _save_json_(self) -> None:

        path = self.storage_path / "raw.json"

        logger.info("Saving raw...")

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

        self.df.to_json(path, index=False)

        logger.success("Raw saved")

    #Le o df 
    def _read_json_(self) -> None:

        path = self.storage_path / "raw.json"

        if os.path.exists(path):

            logger.info("Reading raw...")

            self.df = pd.read_json(path)

            logger.info("Readed successfully")

        else:

            self.df = None 
            logger.warning("Not exists raw")



   
    #Faz a requisição, salva o json e faz virar df
    def get_external(self) -> pd.DataFrame:

        self._read_json_()

        if self.df is None:

            self._request_()
            self._save_json_()
            

        return self.df

        

    




