"Inicia a aplicação"
from fastapi import FastAPI
from .handles.pipeline import router_pipeline
from .handles.predict import router_predict
from .handles.health import router_health
from script.logs import logger 
from .midlleware import MIdlleware
from contextlib import asynccontextmanager
from script.config import Settings
from script.exceptions import EnvNotFoundError
from script.db.manage import RedisManage
@asynccontextmanager
async def lifespan(app:FastAPI):

    logger.info("Started aplication")

    yield

    logger.success("Finish aplication!!")


app = FastAPI(lifespan=lifespan)

ROUTES = [router_health, router_predict, router_pipeline]

for router in ROUTES:
    app.include_router(router=router)

ENVS = ["RATE_LIMIT", "GLOBAL_RATE_LIMIT", "API_KEY"]
settings = Settings()
settings.get_env(content=ENVS)

api_key = settings.envs["API_KEY"]

if api_key is None:
    raise EnvNotFoundError("Expeted env API_KEY")


global_rate_limit = settings.envs["GLOBAL_RATE_LIMIT"] if settings.envs["GLOBAL_RATE_LIMIT"] is not None else 10000
rate_limit = settings.envs["RATE_LIMIT"] if settings.envs["RATE_LIMIT"] is not None else 100
db = RedisManage()
app.add_middleware(
    middleware_class=MIdlleware,
    db=db,
    api_key=api_key,
    rate_limit=rate_limit,
    global_rate_limit=global_rate_limit
)
