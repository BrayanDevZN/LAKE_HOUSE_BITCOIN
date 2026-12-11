"Executa os testes do modelo e calcula sua faixa"
from .train import Train, logger 
import pandas as pd 

class Test(Train):

    def __init__(self)->None:

        super().__init__()

        self.threshold = 0.4
        self.range = 0.01
        self._predict_()
        self._test_()

    #Função pra gerar as respostas
    def _predict_(self) -> None:

        logger.info("Generating predict to tests...")

        self.x_test["predict"] = self.model.predict(self.x_test)
        self.test = pd.concat([self.x_test, self.y_test], axis=1)

        logger.success("Predict generated")


    #Função que serve pra calcular o range aceitavel
    def _range_(self, line):

        percent = line["predict"] * self.range
        inf = line["predict"] - percent
        sup = line["predict"] + percent

        line["acert"] = (line["target"] >= inf) & (line["target"] <= sup)

        return line 

    #Executa o teste
    def _test_(self) -> None:

        self._retry = 0

        

        while True:

            logger.info(f"Executing model test with range {self.range}...")

            self.test = self.test.apply(self._range_, axis=1)

            #Calcula a media
            mean = self.test["acert"].mean()
            if mean < self.threshold:

                self.range+=0.01
                self.range = round(self.range, 2)
                logger.warning("Invalid range, executing again...")
                self._retry+=1
                continue 

            
            break 

        self.acerts = round((mean * self.test["acert"].count()), 2)

        logger.success(f"Test successfully, your range is {self.range} and your mean acerts is {self.acerts}!!")




    

        



