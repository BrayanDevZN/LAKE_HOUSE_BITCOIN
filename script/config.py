"Le as variaveis de ambiente"
from .logs import logger
import os 
from dotenv import load_dotenv
from pathlib import Path 

class Settings:

    def __init__(self)-> None:

        self.BASE_DIR = Path(__file__).resolve().parent.parent
        self._load_env_()
        self.envs = {}

    #Carrega o .env se exisitir
    def _load_env_(self) -> None:

        path = self.BASE_DIR / ".env"

        if os.path.exists(path):

            logger.info(f"Loading envs in {path}...")

            load_dotenv(path)

        else:

            logger.info("Loading envs...")
            load_dotenv()

        logger.success("Loaded successfully")

    def _read_(self, name:str) -> str:

                logger.info(f"Geting env {name}...")

                env = os.getenv(name)

                if env is None:

                    logger.warning(f"Not exists {name}")

                else:

                    logger.success(f"{name} loaded successfully")

                return env

    def get_env(self, content:str|list[str]) -> None:

        if isinstance(content, list):

            for name in content:

                self.envs[name] = self._read_(name=name)


        else:

             self.envs[content] = self._read_(name=content)
        