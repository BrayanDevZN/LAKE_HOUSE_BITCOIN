"camada silver"
from .bronze import Bronze, logger
import pandas as pd

class Silver(Bronze):

    def __init__(self)->None:
        super().__init__()


    #Pega so as colunas necessarias
    def _collumns_(self) -> None:

        self.df = self.df[['open_time', 'open', 'high', 'low', 'close', 'volume', 'close_time']]

    #Transofrmas as colunas em int
    def _convert_to_float_(self) -> None:

        for collumn in self.df.columns:

            if self.df[collumn].dtype != "float64":
                self.df[collumn] = self.df[collumn].astype(float)
                logger.info(f"Converted to int collumn {collumn}")

            


    #usa round nos valores
    def _round_(self) -> None:

        for collumn in self.df.columns:

            if self.df[collumn].dtype == "float64":

                self.df[collumn] = self.df[collumn].round(2)


    #Limpa todos valores nulose colunas tambem
    def _nan_clean_(self) -> None:

        lines = len(self.df)
        drop_collumns = []

        for collumn in self.df.columns:

            nulls = self.df[collumn].isna().mean()

            if nulls > 30:
                drop_collumns.append(collumn)

        if drop_collumns:

            logger.info(f"Droping collumns {" ,".join(drop_collumns)}...")

            self.df = self.df.drop(columns=drop_collumns)

            logger.success("Droped successfully")

        self.df = self.df.dropna()
        logger.info("Droped null lines")

    #Rankeia do maior pro menor 
    def _sorted_(self) -> None:

        self.df = self.df.sort_values("close", ascending=True)
        logger.info("Sorted by collumn close")

    #Executa camada siver
    def get_cleaned(self) -> pd.DataFrame:



        self.df = self.read(layer="silver") if  not self.concat else None

        if self.df is None:
            self.get_external() if not self.concat else self.get_concat()
            self._collumns_()
            self._convert_to_float_()
            self._nan_clean_()
            self._sorted_()
            self._round_()
            self.save(df=self.df, layer="silver")

        return self.df

    





                
            







    