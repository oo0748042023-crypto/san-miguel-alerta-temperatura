from flask import Flask, jsonify
from flask_cors import CORS  # Permite conectar con el frontend en la web
import pandas as pd
import os

app = Flask(__name__)
CORS(app)  

@app.route("/api/temperaturas")
def temperaturas():
    df = pd.read_excel("sistema_alerta_olas_calor.xlsx")
    
    datos = {
        "fechas": df["fecha"].astype(str).tolist(),
        "temperaturas": df["temperatura_maxima"].tolist(),
        "alertas": df["nivel_alerta"].tolist()
    }
    return jsonify(datos)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
