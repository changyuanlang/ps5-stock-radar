
import os
import requests
from datetime import datetime

# PS5 台灣補貨監控
SHOPS = {
    "Sony Store": "https://store.sony.com.tw/",
    "PChome": "https://24h.pchome.com.tw/",
    "momo": "https://www.momoshop.com.tw/",
    "Yahoo購物": "https://tw.buy.yahoo.com/",
}

KEYWORDS = ["PS5 Slim 光碟版", "PS5 光碟版"]

def check_stock():
    print("PS5 庫存監控啟動")
    print("檢查時間：", datetime.now())

    for shop, url in SHOPS.items():
        try:
            response = requests.get(
                url,
                timeout=15,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            print(shop, response.status_code, url)
        except Exception as error:
            print(shop, "檢查失敗：", error)

if __name__ == "__main__":
    check_stock()
