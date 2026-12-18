import streamlit as st
import pandas as pd
from weather import COLUMNS, condition, date_label, degree, day_name, today, now, load_history, load_live, prepare_history, forecast_arima

st.set_page_config(page_title='Погода в Архангельске', page_icon='🌨️', layout='wide')

st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background:linear-gradient(180deg,#dcecf4 0%,#f1f6fa 52%,#edf3f7 100%);color:#18314a}
[data-testid="stHeader"] {background:transparent}
[data-testid="stMainBlockContainer"] {max-width:1450px;padding-top:2rem;padding-bottom:2.5rem}
.forecast-day {display:block;text-decoration:none!important;cursor:pointer;transition:background .15s,transform .15s}.forecast-day:hover {background:#dff0f6;transform:translateY(-2px);border-color:#67b9cf}.forecast-day:focus-visible {outline:3px solid #1485aa;outline-offset:2px}
.weather-hero {background:radial-gradient(ellipse at 92% 10%,#a7f3e7 0%,transparent 34%),radial-gradient(ellipse at 70% 100%,#4987a6 0%,transparent 56%),linear-gradient(120deg,#102c48 5%,#1d5777 70%,#2d6c89 100%);border-radius:26px;padding:32px 38px;display:grid;grid-template-columns:1.2fr 0.8fr;gap:24px;color:#fff;box-shadow:0 12px 35px #153d5826;margin:0 0 24px;overflow:hidden}
.weather-hero h1 {font-size:clamp(1.7rem,3vw,2.7rem);font-weight:750;line-height:1.1;margin:7px 0 14px;padding:0;color:white;letter-spacing:-.04em}
.hero-date {font-size:14px;color:#d4e9f4;font-weight:600;letter-spacing:.025em}
.hero-reading {display:flex;align-items:center;gap:18px;margin:17px 0 8px}
.hero-icon {font-size:68px;line-height:1.05;filter:drop-shadow(0 8px 12px #112c4b50)}
.hero-temp {font-size:clamp(3.2rem,7vw,5.4rem);line-height:1;letter-spacing:-.085em;font-weight:650}
.hero-condition {font-size:19px;color:#e5f4fa;margin-top:8px}
.hero-stats {display:grid;grid-template-columns:repeat(2,minmax(100px,1fr));gap:10px;align-content:center}
.hero-stat {background:#133c5970;border:1px solid #ffffff36;border-radius:17px;padding:17px 16px}
.hero-stat span {display:block;font-size:12px;color:#d2e8f4;margin-bottom:8px}
.hero-stat b {font-weight:650;font-size:24px;white-space:nowrap;letter-spacing:-.03em}
.forecast-panel {background:#fff;border:1px solid #dfeaf1;border-radius:23px;padding:20px 20px 12px;box-shadow:0 8px 28px #1737540c;margin-top:16px}
.forecast-panel h2 {font-size:21px;color:#19354f;font-weight:700;letter-spacing:-.025em;margin:0 0 7px;padding:0}
.chart-legend {font-size:12px;color:#587389;display:flex;align-items:center;gap:14px;margin-bottom:16px}
.chart-legend i {display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}
.chart-legend .warm {background:#eea653}
.chart-legend .cold {background:#65accd}
.forecast-scroll {overflow-x:auto;padding:2px 2px 10px}
.forecast-grid {display:grid;gap:6px;min-width:100%;align-items:stretch}
.forecast-day {background:#f5f9fc;border:1px solid #e4edf4;border-radius:14px;padding:12px 7px 9px;text-align:center;min-width:0;color:#18314a}
.forecast-day.selected {background:#e6f4f9;border-color:#a6d8e6;box-shadow:inset 0 3px #1497a6}
.day-name {font-size:13px;font-weight:750;color:#254a63;white-space:nowrap}
.weekend .day-name {color:#b34f45}
.day-date {font-size:12px;color:#668096;margin-top:3px;white-space:nowrap}
.day-icon {font-size:35px;line-height:1.4;margin-top:9px}
.day-condition {height:31px;font-size:11px;color:#587287;line-height:1.15;display:flex;justify-content:center;align-items:center}
.temp-track {height:160px;position:relative;margin:6px 0 5px;background:repeating-linear-gradient(to top,transparent 0,transparent 39px,#dce8f0 39px,#dce8f0 40px);border-radius:10px}
.temp-bar {position:absolute;left:50%;width:13px;transform:translateX(-50%);border-radius:10px;background:linear-gradient(to top,#64abc8 0%,#93c6d6 45%,#f3bf72 100%);box-shadow:0 2px 7px #3a7b9b30}
.temp-high,.temp-low {position:absolute;left:50%;transform:translateX(-50%);font-size:14px;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums}
.temp-high {color:#b76a22}
.temp-low {color:#247d9f}
.metric-title {font-size:11px;color:#6b8296;margin:10px 0 4px;white-space:nowrap}
.wind-value {font-size:13px;font-weight:700;background:#e4edf3;padding:6px 3px;border-radius:8px;font-variant-numeric:tabular-nums}
.precip-track {height:41px;position:relative;background:#eaf1f5;border-radius:7px;overflow:hidden}
.precip-fill {position:absolute;bottom:0;left:0;right:0;background:linear-gradient(0deg,#339ac6,#8fdddf);border-radius:7px}
.precip-number {font-size:12px;font-weight:700;margin:4px 0 0;font-variant-numeric:tabular-nums;color:#245674}
.forecast-foot {font-size:12px;color:#526c82;line-height:1.6;margin:10px 0 1px}
@media(max-width:750px){.weather-hero{grid-template-columns:1fr;padding:22px;border-radius:18px;gap:12px}.hero-stats{grid-template-columns:repeat(2,1fr)}.hero-stat{padding:10px}.hero-stat b{font-size:20px}.forecast-panel{padding:14px 10px}.hero-icon{font-size:53px}}
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=43200, show_spinner=False)
def get_archive():
    return load_history()

@st.cache_data(ttl=300, show_spinner=False)
def get_forecasts():
    live = load_live()
    received = now()
    future = live.loc[live.index >= today()].head(10)
    history = prepare_history(get_archive(), live)
    arima = forecast_arima(history, future.index)
    return history, future, arima, received

def number(value):
    return f'{value:.1f}'.replace('.', ',')

def day_card(day, row, scale_min, scale_max, max_rain, selected):
    mean, low, high, wind, rain, code = row
    icon, description = condition(code)
    bottom = 24 + 112 * (low - scale_min) / (scale_max - scale_min)
    top = 24 + 112 * (high - scale_min) / (scale_max - scale_min)
    height = max(4, top - bottom)
    rain_height = 100 * rain / max_rain
    classes = 'forecast-day' + (' selected' if selected else '') + (' weekend' if day.weekday() >= 5 else '')
    wind_color = '#e4edf3' if wind < 8 else '#ffe3b4' if wind < 13 else '#ffd4cf'
    return f'<a class="{classes}" href="?day={day.date().isoformat()}" target="_self" aria-current="{"true" if selected else "false"}" aria-label="Прогноз на {date_label(day)}"><div class="day-name">{day_name(day, True)}</div><div class="day-date">{date_label(day)}</div><div class="day-icon" role="img" aria-label="{description}">{icon}</div><div class="day-condition">{description}</div><div class="temp-track"><div class="temp-high" style="bottom:{top + 3:.1f}px">{degree(high)}</div><div class="temp-bar" style="bottom:{bottom:.1f}px;height:{height:.1f}px"></div><div class="temp-low" style="bottom:{bottom - 19:.1f}px">{degree(low)}</div></div><div class="metric-title">Ветер, м/с</div><div class="wind-value" style="background:{wind_color}">{number(wind)}</div><div class="metric-title">Осадки, мм</div><div class="precip-track"><div class="precip-fill" style="height:{rain_height:.1f}%"></div></div><div class="precip-number">{number(rain)}</div></a>'

try:
    refresh, status = st.columns([1, 4], vertical_alignment='center')
    if refresh.button('↻ Обновить станицу прогноза', use_container_width=True):
        get_forecasts.clear()
    with st.spinner('Получаем актуальный прогноз и рассчитываем ARIMA…'):
        history, forecast, arima, received = get_forecasts()
    status.markdown(f'<div style="font-size:13px;color:#526c82;text-align:right">Получено: {received.strftime("%d.%m.%Y %H:%M:%S")} МСК · черезOpen-Meteo</div>', unsafe_allow_html=True)
    selected_date = st.query_params.get('day', today().date().isoformat())
    day = next((d for d in forecast.index if d.date().isoformat() == selected_date), forecast.index[0])
    row = forecast.loc[day]
    mean, low, high, wind, rain, code = row
    icon, description = condition(code)
    st.markdown(f'<section class="weather-hero"><div><div class="hero-date">{day_name(day)} · {date_label(day)}</div><h1>Погода в Архангельске</h1><div class="hero-reading"><span class="hero-icon" role="img" aria-label="{description}">{icon}</span><span class="hero-temp" title="Средняя температура за день">{degree(mean)}</span></div><div class="hero-condition">{description} · средняя температура за день</div></div><div class="hero-stats"><div class="hero-stat"><span>Макс. ветер</span><b>{number(wind)} м/с</b></div><div class="hero-stat"><span>Осадки</span><b>{number(rain)} мм</b></div><div class="hero-stat"><span>Расчёт ARIMA</span><b>{degree(arima.loc[day])}</b></div><div class="hero-stat"><span>Мин. — макс. температура</span><b>{degree(low)} … {degree(high)}</b></div></div></section>', unsafe_allow_html=True)
    scale_min = float(forecast[COLUMNS[1]].min()) - 1
    scale_max = max(scale_min + 4, float(forecast[COLUMNS[2]].max()) + 1)
    max_rain = max(1, float(forecast[COLUMNS[4]].max()))
    cards = ''.join(day_card(date, row, scale_min, scale_max, max_rain, date == day) for date, row in forecast.iterrows())
    st.markdown(f'<section class="forecast-panel"><h2>Прогноз погоды на 10 дней</h2><div class="chart-legend"><span>Нажмите на нужный день</span><span><i class="warm"></i>Максимум</span><span><i class="cold"></i>Минимум</span></div><div class="forecast-scroll"><div class="forecast-grid" style="grid-template-columns:repeat(10,minmax(102px,1fr))">{cards}</div></div></section>', unsafe_allow_html=True)
    combined = forecast.drop(columns='Код погоды').join(arima)
    combined['Погода'] = forecast['Код погоды'].map(lambda x: condition(x)[1])
    st.download_button('Скачать прогноз в CSV', combined.round(2).to_csv(sep=';', decimal=',').encode('utf-8-sig'), 'Прогноз_Архангельск.csv', 'text/csv')
    with st.expander('Модель ARIMA и сравнение прогнозов'):
        st.write('Прогноз на основе данных сайта "Open-Meteo". ARIMA независимо рассчитывает среднюю температуру по архиву и недавним данным за прошедшие дни')
        comparison = pd.concat([forecast[COLUMNS[0]].rename('Метеопрогноз'), arima], axis=1)
        st.line_chart(comparison)
        st.dataframe(combined.round(1), width='stretch')
        st.download_button('Скачать исторические данные для Kaggle', history.to_frame().to_csv(index_label='Дата').encode('utf-8-sig'), 'arkhangelsk_history.csv', 'text/csv')
except Exception as error:
    st.error(f'Не удалось получить прогноз. Проверьте подключение к интернету и нажмите «Обновить страницу прогноза». ({error})')
