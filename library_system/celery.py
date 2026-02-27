import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_system.settings')

app = Celery('library_system')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.task_default_queue = 'default'

app.conf.beat_schedule={
	'send_overdue_loans':{
	"task" : "library.tasks.check_overdue_loans",
	"schedule": crontab(hour=12, minutes=0),
	"options": {'queue': 'reports'}
	}
}

app.conf.timezone='UTC'