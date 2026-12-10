from sklearn.ensemble import HistGradientBoostingRegressor
from script.logs import logger 
from script.etl.manage import ManageData
from script.exceptions import TrainModelError
class Train(ManageData):

    def __init__(self)->None:

        super().__init__()
        self.path_model = self.BASE_DIR / "model"
        self.path_model.mkdir(exist_ok=True)
        self.df = self.execute_layer()
        self._feats_()
        self._instance_()
        self._train_()


    #Pega as features
    def _feats_(self) -> None:

        logger.info("Geting features...")

        x, y = self.df.drop(columns=["target"]), self.df["target"]

        percent = int(len(self.df) * 0.8)

        self.x_train, self.y_train = x.iloc[:percent], y.iloc[:percent]
        self.x_test, self.y_test = x.iloc[percent:], y.iloc[percent:]


    #cria o objeto do gradient
    def _instance_(self) -> None:

        self.model = HistGradientBoostingRegressor(
            learning_rate=0.1,
            max_iter=200,
            max_depth=3,
            max_leaf_nodes=8,
            min_samples_leaf=50
        )


    #Treina o modelo 
    def _train_(self) -> None:

        try:

            logger.info("Training model...")

            self.model.fit(X=self.x_train, y=self.y_train)

            logger.success("Trained successfully")

        except Exception as error:

            logger.error(f"Error: {error}")
            raise TrainModelError(error)

            




        




    





    
        

        