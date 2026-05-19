# SISTEMA DE ALERTA TEMPRANA DE OLAS DE CALOR
# SAN MIGUEL, EL SALVADOR
# MACHINE LEARNING, GRÁFICAS,MAPA DE CALOR

import openmeteo_requests
import pandas as pd
import numpy as np
import requests_cache
from retry_requests import retry

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.ensemble import RandomForestRegressor

cache_session = requests_cache.CachedSession(
    '.cache',
    expire_after=3600
)

retry_session = retry(
    cache_session,
    retries=5,
    backoff_factor=0.2
)

openmeteo = openmeteo_requests.Client(
    session=retry_session
)

url = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": 13.4852,
    "longitude": -88.2202,
    "start_date": "2024-01-01",
    "end_date": "2025-12-31",
    "daily": "temperature_2m_max",
    "timezone": "America/El_Salvador"
}

responses = openmeteo.weather_api(
    url,
    params=params
)

response = responses[0]

daily = response.Daily()

daily_temperature_max = daily.Variables(0).ValuesAsNumpy()

daily_data = {
    "fecha": pd.date_range(
        start=pd.to_datetime(
            daily.Time(),
            unit="s"
        ),
        end=pd.to_datetime(
            daily.TimeEnd(),
            unit="s"
        ),
        freq=pd.Timedelta(days=1),
        inclusive="left"
    )
}

daily_data["temperatura_maxima"] = daily_temperature_max

df = pd.DataFrame(daily_data)

df["anio"] = df["fecha"].dt.year
df["mes"] = df["fecha"].dt.month
df["dia"] = np.arange(len(df))

alertas = []

for temp in df["temperatura_maxima"]:
    if temp >= 38:
        alertas.append("ALERTA EXTREMA")
    elif temp >= 35:
        alertas.append("PRECAUCIÓN")
    else:
        alertas.append("NORMAL")

df["nivel_alerta"] = alertas

df["calor_extremo"] = (
    df["temperatura_maxima"] >= 38
)

contador = 0

print("\n====================================")
print("OLAS DE CALOR DETECTADAS")
print("====================================\n")

for i in range(len(df)):
    if df.loc[i, "calor_extremo"]:
        contador += 1
    else:
        contador = 0

    # Detectar 3 días seguidos
    if contador == 3:
        print("⚠️ OLA DE CALOR DETECTADA")
        print(
            "Fecha:",
            df.loc[i, "fecha"]
        )
        print(
            "Temperatura:",
            round(
                df.loc[i, "temperatura_maxima"],
                2
            ),
            "°C"
        )
        print("--------------------------------")

df.to_excel(
    "sistema_alerta_olas_calor.xlsx",
    index=False
)

print("\nArchivo Excel generado.")

plt.figure(figsize=(15,6))

plt.plot(
    df["fecha"],
    df["temperatura_maxima"],
    label="Temperatura"
)

# linea de alerta
plt.axhline(
    y=38,
    linestyle="--",
    label="Límite Ola de Calor"
)

calor = df[
    df["temperatura_maxima"] >= 38
]

plt.scatter(
    calor["fecha"],
    calor["temperatura_maxima"],
    label="Calor Extremo"
)

plt.title(
    "Sistema de Alerta de Olas de Calor"
)

plt.xlabel("Fecha")
plt.ylabel("Temperatura °C")

plt.xticks(rotation=45)

plt.legend()

plt.tight_layout()

plt.show()

promedio_mensual = df.groupby(
    "mes"
)["temperatura_maxima"].mean()

plt.figure(figsize=(10,5))

plt.plot(
    promedio_mensual.index,
    promedio_mensual.values,
    marker="o"
)

plt.title(
    "Promedio Mensual de Temperatura"
)

plt.xlabel("Mes")
plt.ylabel("Temperatura °C")

plt.tight_layout()

plt.show()

tabla_calor = df.pivot_table(
    values="temperatura_maxima",
    index="anio",
    columns="mes",
    aggfunc="mean"
)

plt.figure(figsize=(12,5))

sns.heatmap(
    tabla_calor,
    annot=True
)

plt.title(
    "Mapa de Calor Climático"
)

plt.show()

X = df[["dia"]]
y = df["temperatura_maxima"]

modelo = RandomForestRegressor(n_estimators=100, random_state=42)
modelo.fit(X, y)

dias_futuros = np.arange(
    len(df),
    len(df) + 30
).reshape(-1,1)

predicciones = modelo.predict(
    dias_futuros
)

plt.figure(figsize=(12,5))

plt.plot(
    df["dia"],
    y,
    label="Datos Reales"
)

plt.plot(
    dias_futuros,
    predicciones,
    linestyle="--",
    label="Predicción Futura (Random Forest)"
)

plt.title(
    "Predicción de Temperaturas Futuras"
)

plt.xlabel("Días")
plt.ylabel("Temperatura °C")

plt.legend()

plt.tight_layout()

plt.show()

print("\n====================================")
print("SISTEMA FINALIZADO")
print("====================================")

print("""
Datos climáticos reales obtenidos
Olas de calor detectadas
Alertas automáticas generadas
Gráficas climáticas creadas
Mapa de calor generado
Predicción futura realizada con Random Forest
Archivo Excel exportado

Sistema listo para proyecto de
Machine Learning ambiental.
""")