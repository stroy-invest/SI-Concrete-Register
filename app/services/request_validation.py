from datetime import date, datetime, time, timedelta


def validate_delivery_date(delivery_date):
    today = date.today()
    tomorrow = today + timedelta(days=1)
    now = datetime.now().time()

    if delivery_date <= today:
        return False, "Заявки на сьогодні не приймаються."

    if delivery_date == tomorrow and now >= time(14, 0):
        return False, "Заявки на завтра приймаються тільки до 14:00 поточного дня."

    return True, None