"cria a conexão com o redis"
import asyncio
import redis
import redis.asyncio as aioredis
from script.logs import logger
from script.config import Settings
from script.exceptions import RedisConnectError


class RedisConnect:

    RETRIES = 3
    WAIT = 3

    def __init__(self, db:int=0)->None:

        self.db = db

        self._settings_()
        self._connect_()


    #Cria a conexão e já testa (o __init__ não pode ter await, então use: await RedisConnect.create())
    @classmethod
    async def create(cls, db:int=0) -> "RedisConnect":

        instance = cls(db=db)
        await instance._test_()

        return instance


    #Pega as variaveis
    def _settings_(self) -> None:

        self.settings = Settings()

        ENVS = ["REDIS_HOST", "REDIS_PORT", "REDIS_PASSWORD"]

        self.settings.get_env(content=ENVS)

        envs = self.settings.envs

        self.host = envs["REDIS_HOST"] if envs["REDIS_HOST"] is not None else "localhost"
        self.port = int(envs["REDIS_PORT"]) if envs["REDIS_PORT"] is not None else 6379
        self.password = envs["REDIS_PASSWORD"]


    #Cria o objeto de conexão, ainda não conecta
    def _connect_(self) -> None:

        logger.info(f"Creating redis client for {self.host}:{self.port}/{self.db}...")

        self.client = aioredis.Redis(
            host=self.host,
            port=self.port,
            password=self.password,
            db=self.db,
            decode_responses=True,
            socket_connect_timeout=3,
        )

        logger.success("Redis client created successfully")


    #Testa a conexão com ping, tenta de novo até 3 vezes se falhar
    async def _test_(self) -> None:

        logger.info("Testing redis connection...")

        attempt = 0

        while True:

            try:

                await self.client.ping()

                logger.success("Redis connection OK")
                return

            except redis.exceptions.RedisError as error:

                if attempt >= self.RETRIES:

                    logger.error(f"Redis connection failed after {self.RETRIES} retries: {error}")
                    raise RedisConnectError(error)

                attempt += 1

                logger.warning(f"Connection failed ({error.__class__.__name__}), retry {attempt}/{self.RETRIES} in {self.WAIT} seconds...")
                await asyncio.sleep(self.WAIT)
