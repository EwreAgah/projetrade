import os
import requests
from dotenv import load_dotenv

load_dotenv()

def list_oanda_accounts():
    api_key = os.getenv("OANDA_API_KEY")
    env = os.getenv("OANDA_ENVIRONMENT", "practice")
    
    if not api_key or api_key == "your_api_key_here":
        print("Hata: Lütfen önce .env dosyasına OANDA_API_KEY bilginizi yapıştırın!")
        return

    # Oanda API URL (practice veya live)
    base_url = "https://api-fxpractice.oanda.com" if env == "practice" else "https://api-fxtrade.oanda.com"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.get(f"{base_url}/v3/accounts", headers=headers)
        if response.status_code == 200:
            accounts = response.json().get("accounts", [])
            print("\n--- OANDA HESAPLARINIZ ---")
            for acc in accounts:
                print(f"Account ID: {acc.get('id')} (Tag: {acc.get('tags')})")
            print("--------------------------\n")
            print("Bu ID'lerden birini kopyalayıp .env dosyasındaki OANDA_ACCOUNT_ID kısmına yapıştırın.")
        else:
            print(f"Hata oluştu: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Bağlantı hatası: {e}")

if __name__ == "__main__":
    list_oanda_accounts()
