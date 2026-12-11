"cria conexão com celery"
from celery import Celery
from script.logs import logger
class CeleryConnect:

    def __init__(self, host:str|None=None, port:int|None=None, password:str|None=None)->None:

        self.host = host if host is not None else "localhost"
        self.port = port if port is not None else 6379
        self.password = password

    #Formata a url 
    def _format_(self) -> None:

        
        url = f"redis://{self.host}:{self.port}" if self.password else f"redis://{self.password}@{self.host}:{self.port}"
        self.broker = url + "/0"
        self.backend = url + "/1"

    #Cria a conexão
    def _connect_(self) -> None:

        logger.info("Creating celery instance...")

        self.client = Celery(
            broker=self.broker,
            backend=self.backend
        )

        logger.success("Created successfully")


    