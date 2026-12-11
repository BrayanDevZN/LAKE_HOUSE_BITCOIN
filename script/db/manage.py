"operações no redis: incr, get e delete"
import asyncio
import random
from redis.exceptions import WatchError
from script.logs import logger
from script.exceptions import RedisManageError
from .connect import RedisConnect


class RedisManage(RedisConnect):

    TTL = 60

    #Soma no valor da chave (se não existir começa do 0) e retorna o novo valor
    async def incr(self, key:str, amount:int=1) -> int:

        logger.info(f"Incrementing key '{key}' by {amount}...")

        while True:

            try:

                async with self.client.pipeline(transaction=True) as pipe:

                    await pipe.watch(key)

                    current = await pipe.get(key)

                    try:

                        value = int(current) + amount if current is not None else amount

                    except ValueError:

                        logger.error(f"Value of key '{key}' is not an integer: {current}")
                        raise RedisManageError(f"Value of key '{key}' is not an integer")

                    pipe.multi()

                    if current is None:

                        pipe.set(key, value, ex=self.TTL)

                    else:

                        pipe.set(key, value, keepttl=True)

                    await pipe.execute()

                logger.success(f"Key '{key}' is now {value}")

                return value

            except WatchError:

                logger.warning(f"WatchError in incr of '{key}', trying again...")
                await asyncio.sleep(random.uniform(0, 0.01))


    #Le o valor da chave, retorna None se não existir
    async def get(self, key:str) -> str | None:

        logger.info(f"Getting key '{key}'...")

        while True:

            try:

                async with self.client.pipeline(transaction=True) as pipe:

                    await pipe.watch(key)

                    value = await pipe.get(key)

                if value is None:

                    logger.warning(f"Key '{key}' does not exist")

                else:

                    logger.success(f"Key '{key}' loaded")

                return value

            except WatchError:

                logger.warning(f"WatchError in get of '{key}', trying again...")
                await asyncio.sleep(random.uniform(0, 0.01))


    #Deleta a chave, retorna True se ela existia
    async def delete(self, key:str) -> bool:

        logger.info(f"Deleting key '{key}'...")

        while True:

            try:

                async with self.client.pipeline(transaction=True) as pipe:

                    await pipe.watch(key)

                    pipe.multi()
                    pipe.delete(key)

                    result = await pipe.execute()

                deleted = bool(result[0])

                if deleted:

                    logger.success(f"Key '{key}' deleted")

                else:

                    logger.warning(f"Key '{key}' did not exist")

                return deleted

            except WatchError:

                logger.warning(f"WatchError in delete of '{key}', trying again...")
                await asyncio.sleep(random.uniform(0, 0.01))
