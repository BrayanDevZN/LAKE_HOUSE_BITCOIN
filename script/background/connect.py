"cria conexão com celery"
from celery import Celery
from celery.schedules import crontab
from script.logs import logger
class CeleryConnect:

    def __init__(self, host:str|None=None, port:int|None=None, password:str|None=None)->None:

        self.host = host if host is not None else "localhost"
        self.port = port if port is not None else 6379
        self.password = password
        self._format_()
        self._connect_()
        self._schedule_()

    #Formata a url 
    def _format_(self) -> None:

        
        url = (f"redis://{self.host}:{self.port}" if self.password is None 
               else f"redis://{self.password}@{self.host}:{self.port}")

        
        self.broker = url + "/0"
        self.backend = url + "/1"

    #Cria a conexão
    def _connect_(self) -> None:

        logger.info("Creating celery instance...")

        self.client = Celery(
            broker=self.broker,
            backend=self.backend,
            include="script.background.tasks"
        )

        logger.success("Created successfully")

       # Agenda as tasks
    def _schedule_(self) -> None:
        self.client.conf.timezone = "America/Sao_Paulo"
        self.client.conf.beat_schedule = {
            "daily": {
                "task": "daily",
                "schedule": crontab(minute=0, hour="*/12"),
            },
        }




instance = CeleryConnect()
app = instance.client


