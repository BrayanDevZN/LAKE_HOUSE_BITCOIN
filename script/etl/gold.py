"Camada gold"
from .silver import Silver, logger
import pandas as pd

class Gold(Silver):

    def __init__(self)->None:

        super().__init__()


    #usa shift
    def _shift_(self) -> None:

        self.df["before_close"] = self.df["close"].shift(1)
        self.df["before_close"] = self.df["before_close"].fillna(0)
        logger.info("Created collumn before_close")


    

    #Executa a camada
    def get_data(self) -> pd.DataFrame:

        self.df = self.read(layer="gold") if not self.concat else None

        if self.df is None:

            self.get_cleaned() 
            self._shift_()
            self.save(layer="gold", df=self.df)

        return self.df


    

    


    