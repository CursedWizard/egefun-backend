import logging
from typing import List

from django.core.management.base import BaseCommand
from duels.duel_accounter import duel_accounter
from tasks.models import StringOption, SubjectType
from wait_queue.wait_queue import queue
from wait_queue.queue_accounter import queue_accounter

logging.basicConfig(level=logging.DEBUG)

def manage_redis(cmd: List[str], func=None):
    assert len(cmd) == 1

    if "qclear" in cmd:
        queue.clear()
    elif "qlen" in cmd:
        logging.info(queue.length(SubjectType.RUS) + queue.length(SubjectType.HISTORY))
    elif "qduels" in cmd:
        logging.info(duel_accounter.get_all())
    elif "qaccclear" in cmd:
        rows = queue_accounter.get_all()
        for key in rows.keys():
            queue_accounter.remove_from_queue(key)
    elif "qaall" in cmd:
        print(queue_accounter.get_all())
    elif "daall" in cmd:
        print(duel_accounter.get_all())

def manage_admin(cmd: List[str], func=None):
    assert len(cmd) == 1
    assert cmd[0] == "strip"

    if "strip" in cmd:
        for option in StringOption.objects.all():
            option.option = option.option.strip()
            option.save()

class Command(BaseCommand):
    def add_arguments(self, parser):
        sub = parser.add_subparsers(help='sub-command help')

        redis = sub.add_parser('redis', help='Redis management')
        redis.add_argument('cmd', nargs="+")
        redis.set_defaults(func=manage_redis)

        admin = sub.add_parser('admin', help='Redis management')
        admin.add_argument('cmd', nargs="+")
        admin.set_defaults(func=manage_admin)

    def handle(self, *args, **options):
        options["func"](options.get("cmd"))
