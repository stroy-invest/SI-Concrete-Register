from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

KYIV_TZ = ZoneInfo("Europe/Kyiv")

def get_min_allowed_delivery_date():
    today = datetime.now(KYIV_TZ).date()
    tomorrow = today + timedelta(days=1)
    now = datetime.now(KYIV_TZ).time()

    if now >= time(14, 0):
        return today + timedelta(days=2)

    return tomorrow

def validate_delivery_date(delivery_date):
    min_allowed_date = get_min_allowed_delivery_date()

    if delivery_date < min_allowed_date:
        return (
            False,
            f"Для вибраної дати заявки вже не приймаються. "
            f"Оберіть дату не раніше {min_allowed_date}."
        )

    return True, None