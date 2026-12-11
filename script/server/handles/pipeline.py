"Rota do etl"
from fastapi import APIRouter, HTTPException
from script.etl.manage import ManageData
from typing import Literal 

router_pipeline = APIRouter(prefix="/pipeline", tags=["pipeline"])

@router_pipeline.post("/")
async def layer(layer:Literal["gold", "silver", "bronze"]="gold"):

    try:

        instance = ManageData()
        data = instance.execute_layer(layer=layer)

        return data.to_dict(orient="records")

    except Exception as error:
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )

@router_pipeline.patch("/")
async def pipeline():

    try:

        instance = ManageData()
        data = instance.pipeline()
        return data.to_dict(orient="records")

    except Exception as error:
        raise HTTPException(
            status_code=501, 
            detail=str(error)
        )