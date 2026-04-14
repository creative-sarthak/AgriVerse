from datetime import datetime

def get_season():
    month = datetime.now().month

    if month in [3, 4, 5]:
        return "summer"
    elif month in [6, 7, 8, 9]:
        return "monsoon"
    else:
        return "winter"