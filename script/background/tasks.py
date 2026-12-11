from .connect import app
from script.etl.manage import ManageData
from script.model.retrain import TrainModel
from celery import chain


@app.task(name="retrain")
def retrain():

    instance = TrainModel()


@app.task(name="pipeline")
def pipeline():

    instance =  ManageData()
    instance.pipeline()


@app.task(name="daily")
def daily():
    chain(pipeline.si(), retrain.si())()