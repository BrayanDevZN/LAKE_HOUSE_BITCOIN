"Rota pra verificar saude"
from fastapi import APIRouter

router_health = APIRouter(prefix="/health")

@router_health.get("/")
async def health():

    return {"status": True}