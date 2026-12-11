"Retreina o modelo e salva ele"
from .test import Test, logger 
import pandas as pd 
import joblib
from script.exceptions import TrainModelError
import json
import os

class TrainModel(Test): 

    def __init__(self)-> None:

        super().__init__()
        self._retrain_feat_()
        self._retrain_()
        self._save_config_model_()
        self._save_model_()


    #Pega os novos df pra treino
    def _retrain_feat_(self) -> None:

        self.x_train = pd.concat([self.x_train, self.x_test], ignore_index=True)
        self.y_train = pd.concat([self.y_train, self.y_test], ignore_index=True)


    #Retriena o model
    def _retrain_(self) -> None:

        try:

            logger.info("Retraining model...")

            self.model.fit(X=self.x_train, y=self.y_train)

            logger.info("New train executed successfully")

        except Exception as error:

            logger.error(f"Error: {error}")
            raise TrainModelError(error)


    #Salva a configuração do modelo
    def _save_config_model_(self) -> None:

        logger.info("Saving config...")

        path = self.path_model / "config.json"

        self.x_train = self.x_train.drop(columns=["predict"])

        data = {
            "threshold": self.threshold,
            "range": self.range,
            "retry": self._retry,
            "acerts": self.acerts,
            "features": list(self.x_train.columns)
        }

        tmp = path.with_name(path.name + ".tmp")

        with open(tmp, "w", encoding="utf-8") as file:

            json.dump(data, file, ensure_ascii=False, indent=1)

        #Troca atômica, quem lê nunca pega o arquivo pela metade
        os.replace(tmp, path)

        logger.success("Config saved successfully")

    #salva o modelo
    def _save_model_(self) -> None:

        logger.info("Saving model...")

        path = self.path_model / "joblib"

        tmp = path.with_name(path.name + ".tmp")

        joblib.dump(self.model, tmp)

        #Troca atômica, quem lê nunca pega o arquivo pela metade
        os.replace(tmp, path)

        logger.success("Model saved successfully")

