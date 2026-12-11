from .gold import Gold
from typing import Literal
import pandas as pd
class ManageData(Gold):

    def __init__(self)->None:

        super().__init__()

    #Excuta o pipeline apartir da camada escolhida 
    def execute_layer(self, layer:Literal["gold", "silver", "bronze"]="gold") -> pd.DataFrame:

        layers = {
            "gold": self.get_data,
            "silver": self.get_cleaned,
            "bronze": self.get_external
        }

        result = layers[layer]()

        return result

    def pipeline(self) -> None:

        self.concat = True 
        return self.get_data()




    