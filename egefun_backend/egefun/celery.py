import logging
import os

from celery import Celery
from celery.schedules import crontab

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'egefun.settings')

app = Celery('egefun', broker='redis://redis:6379/0')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
# - namespace='CELERY' means all celery-related configuration keys
#   should have a `CELERY_` prefix.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks(["egefun"])


#                          minutes  seconds
INTERVAL_TO_CHECK_ROUNDS = 10 *     60
# INTERVAL_TO_CHECK_ROUNDS = 10

#                         days  hours   minutes  seconds
INTERVAL_TO_CHECK_DUELS = 1 *   24 *    60 *     60
# INTERVAL_TO_CHECK_DUELS = 10


app.conf.beat_schedule = {
    # 'debug': {
    #     'task': 'egefun.tasks.test',
    #     'schedule': 10,
    # },
    'check_rounds': {
        'task': 'egefun.tasks.check_rounds',
        'schedule': INTERVAL_TO_CHECK_ROUNDS
    },
    'check_duels': {
        'task': 'egefun.tasks.check_duels',
        'schedule': INTERVAL_TO_CHECK_DUELS
    }
}
