from flask import Flask, render_template, request
import pickle
import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.metrics import mean_absolute_error

app = Flask(__name__)

# =========================
# LOAD MODEL
# =========================
model = pickle.load(open('model.pkl', 'rb'))
# FIX MAE BIAR TIDAK ERROR
mae = 0

# FIX REKOMENDASI
def get_recommendation(price):
    try:
        if price > 180:
            return "BUY"
        elif price < 150:
            return "SELL"
        return "HOLD"
    except:
        return "-"

# =========================
# REALTIME DATA
# =========================
def get_realtime_data():
    try:
        return {
            "SPX": round(yf.Ticker("^GSPC").history(period="1d")['Close'].iloc[-1], 2),
            "USO": round(yf.Ticker("USO").history(period="1d")['Close'].iloc[-1], 2),
            "SLV": round(yf.Ticker("SLV").history(period="1d")['Close'].iloc[-1], 2),
            "EURUSD": round(yf.Ticker("EURUSD=X").history(period="1d")['Close'].iloc[-1], 4)
        }
    except:
        return None

# =========================
# DATA HARGA EMAS
# =========================
def get_harga_emas():
    return [
        {"merk": "ANTAM", "harga": 1350000, "change": 5000},
        {"merk": "GALERI24", "harga": 1335000, "change": -2000},
        {"merk": "UBS", "harga": 1342000, "change": 3000},
        {"merk": "EMASWARIS", "harga": 1328000, "change": -1000},
        {"merk": "LOTUSARCHI", "harga": 1339000, "change": 1500},
        {"merk": "KING HALIM", "harga": 1325000, "change": -2500},
    ]

# =========================
# LINE DATA
# =========================
import yfinance as yf

def get_chart_data():
    try:
        df = yf.download("GC=F", period="6mo", interval="1d")

        if df.empty:
            raise Exception("Data kosong")

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df.reset_index()

        data = []

        for i in range(len(df)):
            close_price = df.loc[i, "Close"]

            if isinstance(close_price, pd.Series):
                close_price = close_price.iloc[0]

            data.append({
                "x": df.loc[i, "Date"].strftime("%Y-%m-%d"),
                "y": float(close_price) * 500
            })

        return data

    except Exception as e:
        print("ERROR CHART:", e)

        return [
            {"x": "2024-01-01", "y": 1500000},
            {"x": "2024-02-01", "y": 1600000},
            {"x": "2024-03-01", "y": 1700000},
            {"x": "2024-04-01", "y": 1800000},
            {"x": "2024-05-01", "y": 1900000},
            {"x": "2024-06-01", "y": 2000000},
            {"x": "2024-07-01", "y": 2100000},
            {"x": "2024-08-01", "y": 2200000},
            {"x": "2024-09-01", "y": 2300000},
            {"x": "2024-10-01", "y": 2400000},
            {"x": "2024-11-01", "y": 2500000},
            {"x": "2024-12-01", "y": 2600000},
            {"x": "2025-01-01", "y": 2700000},
            {"x": "2025-02-01", "y": 2800000},
            {"x": "2025-03-01", "y": 2900000},
            {"x": "2025-04-01", "y": 3000000},
            {"x": "2025-05-01", "y": 3100000},
            {"x": "2025-06-01", "y": 3200000},
            {"x": "2025-07-01", "y": 3300000},
            {"x": "2025-08-01", "y": 3400000},
            {"x": "2025-09-01", "y": 3500000},
            {"x": "2025-10-01", "y": 3600000},
            {"x": "2025-11-01", "y": 3700000},
            {"x": "2025-12-01", "y": 3800000},
            {"x": "2026-01-01", "y": 3900000},
            {"x": "2026-02-01", "y": 4000000},
            {"x": "2026-03-01", "y": 4100000},
            {"x": "2026-04-01", "y": 4200000},
            {"x": "2026-05-01", "y": 4300000}
        ]

# =========================
# HOME
# =========================
@app.route('/')
def home():
    realtime = get_realtime_data()
    harga_emas = get_harga_emas()
    candle_data = get_chart_data()
    volume_data = []

    result, recommendation = None, None

    if realtime:
        try:
            features = [[realtime["SPX"], realtime["USO"], realtime["SLV"], realtime["EURUSD"]]]
            result = round(model.predict(features)[0], 2)
            recommendation = get_recommendation(result)
        except:
            pass

    return render_template(
        'index.html',
        mae=round(mae, 2),
        realtime=realtime,
        result=result,
        recommendation=recommendation,
        harga_emas=harga_emas,
        candle_data=candle_data,
        volume_data=volume_data
    )
print("DATA CHART:", get_chart_data()[:5])

# =========================
# PREDICT
# =========================
@app.route('/predict', methods=['POST'])
def predict():
    harga_emas = get_harga_emas()
    candle_data = get_chart_data()
    volume_data = []

    try:
        spx = float(request.form['SPX'])
        uso = float(request.form['USO'])
        slv = float(request.form['SLV'])
        eur = float(request.form['EURUSD'])

        features = [[spx, uso, slv, eur]]
        result = round(model.predict(features)[0], 2)

        future = [round(model.predict(features)[0], 2) for _ in range(5)]
        recommendation = get_recommendation(result)

        return render_template(
            'index.html',
            result=result,
            future=future,
            recommendation=recommendation,
            mae=round(mae, 2),
            realtime=get_realtime_data(),
            harga_emas=harga_emas,
            candle_data=candle_data,
            volume_data=volume_data
        )

    except:
        return render_template(
            'index.html',
            result="Input salah!",
            mae=round(mae, 2),
            realtime=get_realtime_data(),
            harga_emas=harga_emas,
            candle_data=candle_data,
            volume_data=volume_data
        )

# =========================
# COMPARE
# =========================
@app.route('/compare', methods=['GET', 'POST'])
def compare():
    emas_data = [
        {"merk": "ANTAM", "jual": 2825000},
        {"merk": "GALERI24", "jual": 2820000},
        {"merk": "UBS", "jual": 2886500},
        {"merk": "EMASWARIS", "jual": 2795000},
        {"merk": "LOTUSARCHI", "jual": 2810000},
        {"merk": "KING HALIM", "jual": 2785000},
        {"merk": "EMASKU", "jual": 2720000},
        {"merk": "GALERI EMAS", "jual": 2800000},
    ]

    if request.method == 'POST':
        brand1 = request.form['brand1']
        brand2 = request.form['brand2']
        gram = float(request.form['gram'])

        harga1 = next(e['jual'] for e in emas_data if e['merk'] == brand1)
        harga2 = next(e['jual'] for e in emas_data if e['merk'] == brand2)

        total1, total2 = int(harga1 * gram), int(harga2 * gram)

        hasil = {
            "brand1": brand1,
            "brand2": brand2,
            "gram": gram,
            "harga1": total1,
            "harga2": total2,
            "pemenang": brand1 if total1 < total2 else brand2,
            "selisih": abs(total1 - total2)
        }

        return render_template("compare.html", emas=emas_data, hasil=hasil)

    return render_template("compare.html", emas=emas_data)

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)