import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "data"
BASE_DIR.mkdir(exist_ok=True)
#Faz a configuração global de logs
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", #Formato que o log vai aparecer no terminal
    handlers=[ 
        logging.StreamHandler(),
         logging.FileHandler(
            BASE_DIR / "app.log",
            encoding="utf-8"
        )     
    ]
)

logger =logging.getLogger(__file__)