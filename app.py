from flask import Flask, jsonify, request
import yfinance as yf
from flask_cors import CORS
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

def format_datetime_column(df):
    """Convert datetime to ISO format for JSON compatibility."""
    if 'Date' in df.columns:
        df['Date'] = df['Date'].dt.strftime('%Y-%m-%dT%H:%M:%S')
    elif 'Datetime' in df.columns:
        df['Datetime'] = df['Datetime'].dt.strftime('%Y-%m-%dT%H:%M:%S')
    elif df.index.name in ['Date', 'Datetime']:
        df.index = df.index.strftime('%Y-%m-%dT%H:%M:%S')
    return df

@app.route('/')
def home():
    return jsonify({"message": "Flask API is running on Render!"})

@app.route('/stock/<ticker>', methods=['GET'])
def get_stock_data(ticker):
    try:
        interval = request.args.get('interval', '5m')
        stock = yf.Ticker(ticker)
        data = stock.history(period='1d', interval=interval).reset_index()
        data = format_datetime_column(data)
        return jsonify({
            "ticker": ticker,
            "interval": interval,
            "data": data.to_dict('records')
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 👇 only run locally, not on Render
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
