"usa o modelo criado"
from pathlib import Path 
from script.logs import logger
import joblib
import pandas as pd
from pydantic import BaseModel, ValidationError
from .retrain import TrainModel
import json
import os
#Schema das features do modelo, todas opcionais
class FeaturesSchema(BaseModel):

    open_time: float | None = None
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float | None = None
    volume: float | None = None
    close_time: float | None = None
    before_close: float | None = None


class InferenceModel:

    def __init__(self)->None:

        self.BASE_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "model"
        self._load_model_()
        self._load_config_()


    #Carrega o modelo
    def _load_model_(self) -> None:

        logger.info("Loading model...")

        path = self.BASE_DIR / "joblib"

        if not os.path.exists(path):
            
            logger.warning("Model not found, training a new one...")

            TrainModel()

        self.model = joblib.load(path)

        logger.success("Model loaded")

    #Carrega a configuração do modelo
    def _load_config_(self) -> None:

        logger.info("Loading config...")

        path = self.BASE_DIR / "config.json"
        with open(path, "r", encoding="utf-8") as file:

            self.config = json.load(file)

        logger.success("Loaded successfully")

    #Faz o predict, as features que não forem passadas (None) são preenchidas com 0
    def predict(
        self,
        open_time:float|None = None,
        open:float|None = None,
        high:float|None = None,
        low:float|None = None,
        close:float|None = None,
        volume:float|None = None,
        close_time:float|None = None,
        before_close:float|None = None,
    ) -> float:

        values = {
            "open_time": open_time,
            "open": open,
            "high": high,
            "low": low,
            "close": close,
            "volume": volume,
            "close_time": close_time,
            "before_close": before_close,
        }

        #Usa a ordem e os nomes que o modelo aprendeu
        features = list(self.model.feature_names_in_)

        logger.info("Building features to predict...")

        row = {}

        for feature in features:

            value = values.get(feature)

            if value is None:

                logger.warning(f"Feature '{feature}' is None, filling with 0")
                value = 0

            row[feature] = float(value)

        ignored = [name for name, value in values.items() if value is not None and name not in features]

        if ignored:

            logger.warning(f"Features not used by the model: {', '.join(ignored)}")

        logger.info(f"Predicting with features: {row}")

        x = pd.DataFrame([row], columns=features)

        result = float(self.model.predict(x)[0])

        logger.success(f"Predict generated: {result}")

        return result


    #Faz o predict de varios dados, valida cada dict com o schema e preenche os None com 0
    def predict_data(self, data:list[dict]) -> list[float]:

        if not data:

            logger.warning("Empty data, nothing to predict")
            return []

        logger.info(f"Validating {len(data)} row(s)...")

        rows = []

        for index, item in enumerate(data):

            try:

                rows.append(FeaturesSchema.model_validate(item).model_dump())

            except ValidationError as error:

                logger.error(f"Invalid row at index {index}: {error}")
                raise

        logger.success("All rows are valid")

        #Usa a ordem e os nomes que o modelo aprendeu
        features = list(self.model.feature_names_in_)

        df = pd.DataFrame(rows).reindex(columns=features)

        nulls = df.isna().sum()
        nulls = nulls[nulls > 0]

        for feature, count in nulls.items():

            logger.warning(f"Feature '{feature}' is None in {count} row(s), filling with 0")

        df = df.fillna(0).astype("float64")

        logger.info(f"Predicting {len(df)} row(s)...")

        result = self.model.predict(df).tolist()

        logger.success("Predict generated for all rows")

        return result
