import os
import pandas as pd
from dotenv import load_dotenv
from oandapyV20 import API
import oandapyV20.endpoints.instruments as instruments
import oandapyV20.endpoints.accounts as accounts

load_dotenv()

class TechnicalAnalysis:
    def __init__(self):
        self.access_token = os.getenv("OANDA_API_KEY")
        self.account_id = os.getenv("OANDA_ACCOUNT_ID")
        self.environment = os.getenv("OANDA_ENVIRONMENT", "practice")
        self.client = API(access_token=self.access_token, environment=self.environment)

    def get_instruments(self):
        try:
            r = accounts.AccountInstruments(accountID=self.account_id)
            self.client.request(r)
            return r.response.get('instruments', [])
        except Exception as e:
            return []

    def get_candles(self, pair="EUR_USD", count=500, granularity="H1"):
        params = {"count": count, "granularity": granularity, "price": "M"}
        try:
            r = instruments.InstrumentsCandles(instrument=pair, params=params)
            self.client.request(r)
            candles = []
            for candle in r.response.get('candles', []):
                if candle['complete']:
                    candles.append({
                        "time": candle['time'],
                        "open": float(candle['mid']['o']),
                        "high": float(candle['mid']['h']),
                        "low": float(candle['mid']['l']),
                        "close": float(candle['mid']['c'])
                    })
            if not candles: return None
            df = pd.DataFrame(candles)
            df['time'] = pd.to_datetime(df['time'])
            return df
        except Exception as e:
            return None

    def get_order_book(self, pair="EUR_USD"):
        """Oanda Order Book verisini çeker."""
        try:
            r = instruments.InstrumentsOrderBook(instrument=pair)
            self.client.request(r)
            return r.response.get('orderBook', {})
        except Exception as e:
            print(f"Order Book hatası: {e}")
            return {}
