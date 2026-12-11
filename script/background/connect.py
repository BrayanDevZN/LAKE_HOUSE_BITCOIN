"cria conexão com celery"
from celery import Celery
from celery.schedules import crontab
from script.logs import logger
from script.config import Settings
class CeleryConnect:

    def __init__(self)->None:

        self._settings_()
        self._format_()
        self._connect_()
        self._schedule_()


    #Formata a url 
    def _format_(self) -> None:

        host = self.settings.envs["REDIS_HOST"] if self.settings.envs["REDIS_HOST"] is not None else "localhost"
        port = self.settings.envs["REDIS_PORT"] if self.settings.envs["REDIS_PORT"] is not None else 6379
        password = self.settings.envs["REDIS_PASSWORD"]

        
        url = (f"redis://{host}:{port}" if password is None 
               else f"redis://{password}@{host}:{port}")

        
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

    #Pega as variaveis
    def _settings_(self) -> None:
        self.settings = Settings()

        ENVS = ["SCHEDULE", "REDIS_HOST", "REDIS_PORT", "REDIS_PASSWORD"]

        self.settings.get_env(content=ENVS)
        

       # Agenda as tasks
    def _schedule_(self) -> None:

        schedule = self.settings.envs["SCHEDULE"]

        self.client.conf.timezone = "America/Sao_Paulo"
        self.client.conf.beat_schedule = {
            "daily": {
                "task": "daily",
                "schedule": crontab(minute=0, hour="*/12") if schedule is None else schedule,
            },
        }




instance = CeleryConnect()
app = instance.client


