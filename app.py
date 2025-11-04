from flask import Flask, render_template, request, jsonify, make_response
import pandas as pd
import os

app = Flask(__name__)

# Ruta donde están Reposo.csv, Normal.csv y Falla.csv dentro del proyecto
DATA_FOLDER = os.path.join(app.root_path, "static", "data")

# Columnas esperadas (permitimos ligeras variaciones en encabezados)
COLMAPS = {
    "acc_x": ["acc_x[mg]", "acc_x", "acc x[mg]"],
    "acc_y": ["acc_y[mg]", "acc_y", "acc y[mg]"],
    "acc_z": ["acc_z[mg]", "acc_z", "acc z[mg]"],
    "gyro_x": ["gyro_x[mdps]", "gyro_x", "gyro x[mdps]"],
    "gyro_y": ["gyro_y[mdps]", "gyro_y", "gyro y[mdps]"],
    "gyro_z": ["gyro_z[mdps]", "gyro_z", "gyro z[mdps]"],
}

def _match_col(df, candidates):
    for c in candidates:
        if c in df.columns:
            return c
    raise KeyError(f"No se encontró alguna de las columnas: {candidates} en el CSV.")

def cargar_df(estado: str) -> pd.DataFrame:
    """
    Lee el CSV del estado y salta la 1ª fila (comentario # IKS4A1).
    También intenta auto-detectar separador (coma/;).
    """
    path = os.path.join(DATA_FOLDER, f"{estado}.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"No existe {path}")

    # Intento 1: coma
    try:
        df = pd.read_csv(path, skiprows=1)
    except Exception:
        # Intento 2: punto y coma
        df = pd.read_csv(path, skiprows=1, sep=";")

    # Normalizamos nombres (el resto del código usa claves lógicas)
    acc_x = _match_col(df, COLMAPS["acc_x"])
    acc_y = _match_col(df, COLMAPS["acc_y"])
    acc_z = _match_col(df, COLMAPS["acc_z"])
    gyro_x = _match_col(df, COLMAPS["gyro_x"])
    gyro_y = _match_col(df, COLMAPS["gyro_y"])
    gyro_z = _match_col(df, COLMAPS["gyro_z"])

    return df[[acc_x, acc_y, acc_z, gyro_x, gyro_y, gyro_z]].rename(
        columns={
            acc_x: "acc_x", acc_y: "acc_y", acc_z: "acc_z",
            gyro_x: "gyro_x", gyro_y: "gyro_y", gyro_z: "gyro_z",
        }
    )

@app.after_request
def add_no_cache_headers(resp):
    # Evita que el navegador “congele” JS/JSON mientras desarrollas
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = "0"
    return resp

@app.route("/")
def index():
    # Render de templates/index.html
    return render_template("index.html")

@app.route("/get_data", methods=["POST"])
def get_data():
    try:
        data = request.get_json(silent=True) or {}
        estado = data.get("estado", "Reposo")
        df = cargar_df(estado)

        # Downsample si hay demasiados puntos (para que Chart.js vaya fluido)
        MAX_POINTS = 3000
        if len(df) > MAX_POINTS:
            step = max(1, len(df) // MAX_POINTS)
            df = df.iloc[::step].copy()

        acelerometro = {
            "x": df["acc_x"].tolist(),
            "y": df["acc_y"].tolist(),
            "z": df["acc_z"].tolist(),
        }
        giroscopio = {
            "x": df["gyro_x"].tolist(),
            "y": df["gyro_y"].tolist(),
            "z": df["gyro_z"].tolist(),
        }

        return jsonify({"ok": True, "acelerometro": acelerometro, "giroscopio": giroscopio})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400

@app.route("/health")
def health():
    return make_response("ok", 200)

if __name__ == "__main__":
    # Puedes usar: python app.py
    app.run(debug=True, host="127.0.0.1", port=5000)
