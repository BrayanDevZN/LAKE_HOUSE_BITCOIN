#Salva e le arquivos 
from pathlib import Path 
import os 
import pandas as pd 
from script.logs import logger 
from typing import Literal
class File:
    def __init__(self)->None:

        self.BASE_DIR = Path(__file__).resolve().parent.parent.parent / "data" 
        self.BASE_DIR.mkdir(exist_ok=True, parents=True)
        self.path = self.BASE_DIR / "storage"
        self.path.mkdir(exist_ok=True)


    def save(self, layer:Literal["bronze", "silver", "gold"], df:pd.DataFrame) -> None:

        path = self.path / (layer + ".parquet" if layer != "bronze" else layer + ".json")

        logger.info(f"Saving df in {layer}...")

        if layer != "bronze":

            df.to_parquet(path=path, index=False)

        else:

            df.to_json(path, index=False)

        logger.success("Saved successfully")


    def read(self, layer:Literal["bronze", "silver", "gold"]) -> pd.DataFrame|None:

        logger.info(f"Reading leayer {layer}...")

        path = self.path / (layer + ".parquet" if layer != "bronze" else layer +  ".json")

        if not os.path.exists(path):

            logger.warning(f"Not exists {layer}")
            return None 

        df = pd.read_parquet(path=path) if layer != "bronze" else pd.read_json(path)

        logger.success("Read successfully")

        return df

    
        