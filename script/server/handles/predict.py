"Rota do modelo"
import time
import requests
from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from script.model.inference import InferenceModel
from script.logs import logger

router_predict = APIRouter(prefix="/predict", tags=["predict"])

URL = "https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=3"

#Pega os dois ultimos candles fechados (anteontem e ontem)
def _get_yesterday() -> dict:

    response = requests.get(url=URL, timeout=10)
    response.raise_for_status()

    now = int(time.time() * 1000)

    #Descarta o candle de hoje, que ainda não fechou
    closed = [candle for candle in response.json() if int(candle[6]) < now]

    if len(closed) < 2:

        raise ValueError("Not enough closed candles")

    before, yesterday = closed[-2], closed[-1]

    return {
        "open_time": round(float(yesterday[0]), 2),
        "open": round(float(yesterday[1]), 2),
        "high": round(float(yesterday[2]), 2),
        "low": round(float(yesterday[3]), 2),
        "close": round(float(yesterday[4]), 2),
        "volume": round(float(yesterday[5]), 2),
        "close_time": round(float(yesterday[6]), 2),
        "before_close": round(float(before[4]), 2),
    }


@router_predict.get("/")
async def config():

    try:

        return InferenceModel().config

    except Exception as error:
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )


@router_predict.post("/")
async def predict():

    try:

        features = await run_in_threadpool(_get_yesterday)
        result = InferenceModel().predict(**features)

        return {"predict": result, "features": features}

    except Exception as error:
        logger.error(f"Error in predict: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )
