import sys
import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from technical_analysis.indicators import TechnicalAnalysis

app = FastAPI()
ta = TechnicalAnalysis()

base_dir = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(base_dir, "templates"))

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/api/instruments")
async def get_instruments():
    instrs = ta.get_instruments()
    return [{"id": i['name'], "name": i['displayName']} for i in instrs]

@app.get("/api/candles/{pair}/{granularity}")
async def get_candles(pair: str, granularity: str):
    try:
        df = ta.get_candles(pair=pair, granularity=granularity, count=1000)
        if df is not None and not df.empty:
            candles = []
            for _, row in df.iterrows():
                candles.append({
                    "time": int(row['time'].timestamp()),
                    "open": row['open'], "high": row['high'],
                    "low": row['low'], "close": row['close']
                })
            return {
                "candles": candles,
                "server_time": int(datetime.utcnow().timestamp()),
                "last_candle_time": candles[-1]['time']
            }
        return {"candles": []}
    except Exception as e:
        return {"candles": []}

@app.get("/api/orderbook/{pair}")
async def get_orderbook(pair: str):
    """Footprint grafiği için işlenmiş emir defteri verisi."""
    data = ta.get_order_book(pair)
    if not data: return {"buckets": []}
    
    # Oanda verisinde 'buckets' içinde fiyat seviyeleri ve oranlar bulunur
    # longCountPercent ve shortCountPercent: O seviyedeki emir yoğunluğu
    raw_buckets = data.get('buckets', [])
    
    # Fiyat seviyelerini ve yoğunlukları temizleyelim
    processed_buckets = []
    for b in raw_buckets:
        processed_buckets.append({
            "price": float(b['price']),
            "long": float(b['longCountPercent']),
            "short": float(b['shortCountPercent'])
        })
    
    return {
        "pair": pair,
        "price": float(data.get('price', 0)),
        "buckets": processed_buckets
    }

if __name__ == "__main__":
    import threading
    import webview
    import time
    
    def start_server():
        # Sunucuyu arka planda sessizce başlatıyoruz
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")
        
    # Sunucuyu ayrı bir kanalda çalıştır (Uygulama kapanınca bu da kapanır)
    t = threading.Thread(target=start_server)
    t.daemon = True
    t.start()
    
    # Sunucunun ayaklanması için 1 saniye bekle
    time.sleep(1)
    
    # Gerçek Masaüstü Penceresini Oluştur
    window = webview.create_window(
        title="AI Trade Pro - Professional Terminal", 
        url="http://127.0.0.1:8000",
        width=1280, 
        height=800,
        background_color="#0b0e11",
        min_size=(800, 600)
    )
    
    # Uygulamayı Başlat
    webview.start(private_mode=False)
