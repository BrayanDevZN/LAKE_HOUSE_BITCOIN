from .connect import app
from celery.schedules import crontab

app.conf.timezone = "America/Sao_Paulo"

app.conf.beat_schedule = {
    "retreino-diario": {
        "task": "script.tasks.retrain",         
        "schedule": crontab(hour=0, minute=10),  
    },
    "coleta-a-cada-hora": {
        "task": "script.tasks.ingest",
        "schedule": 3600.0,                      
    },
}