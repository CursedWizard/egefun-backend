import datetime

def now_timestamp():
    return int(datetime.datetime.now().timestamp())

def date_from_seconds(seconds: int):
    return datetime.datetime.fromtimestamp(seconds)

def happened_today(date: datetime.datetime):
    return date.day == datetime.datetime.now().day and \
            date.month == datetime.datetime.now().month and \
            date.year == datetime.datetime.now().year
