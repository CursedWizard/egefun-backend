# This will make sure the app is always imported when
# Django starts so that shared_task will use this app.
from egefun.settings import DEBUG
from .celery import app as celery_app
import logging
from rich.logging import RichHandler

FORMAT = "%(message)s"
logging.basicConfig(
    level="NOTSET" if DEBUG else "ERROR", format=FORMAT, datefmt="[%X]", handlers=[RichHandler()]
)

__all__ = ('celery_app',)
