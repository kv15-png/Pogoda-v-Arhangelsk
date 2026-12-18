import numpy as np
import pandas as pd
import requests
from statsmodels.tsa.arima.model import ARIMA

ARCHIVE = 'https://archive-api.open-meteo.com/v1/archive'
LIVE = 'https://api.open-meteo.com/v1/forecast'
LOCATION = {'latitude': 64.54, 'longitude': 40.54, 'timezone': 'Europe/Moscow'}
COLUMNS = ['Средняя температура, °C', 'Минимум, °C', 'Максимум, °C', 'Ветер, м/с', 'Осадки, мм', 'Код погоды']
WEEKDAYS = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']

def now():
    return pd.Timestamp.now(tz='Europe/Moscow')

def today():
    return now().tz_localize(None).normalize()

def load_history():
    end = today() - pd.Timedelta(days=5)
    start = end - pd.Timedelta(days=730)
    response = requests.get(ARCHIVE, params={**LOCATION, 'start_date': start.date().isoformat(), 'end_date': end.date().isoformat(), 'hourly': 'temperature_2m'}, timeout=45)
    response.raise_for_status()
    data = pd.DataFrame(response.json()['hourly'])
    data['time'] = pd.to_datetime(data['time'])
    return data.set_index('time')['temperature_2m'].resample('D').mean().dropna().rename(COLUMNS[0]).to_frame()

def load_live():
    response = requests.get(LIVE, params={**LOCATION, 'daily': 'temperature_2m_mean,temperature_2m_min,temperature_2m_max,wind_speed_10m_max,precipitation_sum,weather_code', 'past_days': 10, 'forecast_days': 10, 'wind_speed_unit': 'ms'}, timeout=30)
    response.raise_for_status()
    data = pd.DataFrame(response.json()['daily'])
    data['time'] = pd.to_datetime(data['time'])
    data = data.set_index('time')[['temperature_2m_mean','temperature_2m_min','temperature_2m_max','wind_speed_10m_max','precipitation_sum','weather_code']]
    data.columns = COLUMNS
    data.index.name = 'Дата'
    if len(data.loc[data.index >= today()].dropna()) < 10:
        raise ValueError('Не вернул сервер.')
    return data

def prepare_history(archive, recent=None):
    history = archive[COLUMNS[0]].dropna()
    if recent is not None:
        history = pd.concat([history, recent.loc[recent.index < today(), COLUMNS[0]].dropna()])
    history = history[~history.index.duplicated(keep='last')].sort_index()
    history = history.loc[history.index < today()].asfreq('D').interpolate()
    if len(history) < 60:
        raise ValueError('Недостаточно исторических данных для ARIMA.')
    history.index.name = 'Дата'
    return history

def forecast_arima(history, dates):
    gap = (dates[-1] - history.index[-1]).days
    if gap < len(dates):
        raise ValueError('Исторические и будущие даты пересекаются.')
    model = ARIMA(history, order=(2, 1, 2)).fit(method_kwargs={'maxiter': 150})
    return model.forecast(gap).reindex(dates).rename('Прогноз ARIMA, °C')

def condition(code):
    if pd.isna(code): return '—', 'Нет данных'
    code = int(code)
    if code == 0: return '☀️', 'Ясно'
    if code in (1, 2): return '🌤️', 'Переменная облачность'
    if code == 3: return '☁️', 'Пасмурно'
    if code in (45, 48): return '🌫️', 'Туман'
    if code in (56, 57, 66, 67): return '🌧️', 'Ледяной дождь'
    if code in (51, 53, 55): return '🌦️', 'Морось'
    if code in (61, 63, 65, 80, 81, 82): return '🌧️', 'Дождь'
    if code in (71, 73, 75, 77, 85, 86): return '🌨️', 'Снег'
    if code in (95, 96, 97, 99): return '⛈️', 'Гроза'
    return '—', 'Нет данных'

def date_label(day):
    return f'{day.day} {MONTHS[day.month - 1]}'

def degree(number):
    return f'{number:+.0f}°'.replace('-', '−').replace('−0°', '0°').replace('+0°', '0°')

def day_name(day, short=False):
    offset = (day - today()).days
    if offset == 0: return 'Сегодня'
    if offset == 1: return 'Завтра'
    return ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'][day.weekday()] if short else WEEKDAYS[day.weekday()]
