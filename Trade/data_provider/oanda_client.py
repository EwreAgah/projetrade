import os
from dotenv import load_dotenv
import oandapyV20
import oandapyV20.endpoints.accounts as accounts

load_dotenv()

class OandaClient:
    def __init__(self):
        self.access_token = os.getenv("OANDA_API_KEY")
        self.account_id = os.getenv("OANDA_ACCOUNT_ID")
        self.environment = os.getenv("OANDA_ENVIRONMENT", "practice")
        
        if not self.access_token or not self.account_id:
            raise ValueError("Lütfen .env dosyasında OANDA_API_KEY ve OANDA_ACCOUNT_ID bilgilerini tanımlayın.")
            
        self.client = oandapyV20.API(access_token=self.access_token, environment=self.environment)

    def test_connection(self):
        """Hesap detaylarını çekerek bağlantıyı test eder."""
        try:
            r = accounts.AccountSummary(self.account_id)
            response = self.client.request(r)
            return response.get("account", {})
        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    try:
        oanda = OandaClient()
        print("Bağlantı kuruluyor...")
        account_info = oanda.test_connection()
        if "error" in account_info:
            print(f"Hata: {account_info['error']}")
        else:
            print(f"Bağlantı Başarılı! Hesap Bakiyesi: {account_info.get('balance')} {account_info.get('currency')}")
    except Exception as e:
        print(f"Bir hata oluştu: {e}")
