
import os
import re
import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from urllib.parse import urljoin

MAX_PRICE = 28000
STATE_FILE = "seen.json"

# 商品網址清單
PRODUCTS = [
    # Sony Store：你提供的網址
    {
        "store": "Sony Store",
        "version": "數位版",
        "name": "PS5 Slim CFI-2118B01",
        "url": "https://store.sony.com.tw/product/show/8a818bc39abee3b1019ae7ff35b30f15"
    },
    {
        "store": "Sony Store",
        "version": "光碟版",
        "name": "PS5 Slim CFI-2118A01",
        "url": "https://store.sony.com.tw/product/show/8a818bc39abee3b1019ae7e393340f04"
    },

    # momo：你提供的網址
    {
        "store": "momo",
        "version": "數位版",
        "name": "PS5 Slim CFI-2118B01",
        "url": "https://momo.dm/3zAQVy"
    },
    {
        "store": "momo",
        "version": "光碟版",
        "name": "PS5 Slim CFI-2118A01",
        "url": "https://momo.dm/3vEbMv"
    },

    # Yahoo：你提供的網址
    {
        "store": "Yahoo購物中心",
        "version": "數位版",
        "name": "PS5 Slim 數位版",
        "url": "https://tw.buy.yahoo.com/gdsale/gdsale.asp?gdid=11829912"
    },

    # myfone：你提供的兩款組合
    {
        "store": "myfone",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版＋雙手把組",
        "url": "https://www.myfone.com.tw/mfo/buy/prod/P0000203764058?prodSortUid=35055"
    },
    {
        "store": "myfone",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版＋收納包＋風扇",
        "url": "https://www.myfone.com.tw/mfo/buy/prod/P0000203648389?prodSortUid=35055"
    },
    {
        "store": "myfone",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版",
        "url": "https://www.myfone.com.tw/mfo/buy/prod/P0000203659804?prodSortUid=35055"
    },

    # PChome
    {
        "store": "PChome 24h",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版",
        "url": "https://24h.pchome.com.tw/prod/DGBJG9-1900KFREG"
    },
    {
        "store": "PChome 24h",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版組合",
        "url": "https://24h.pchome.com.tw/prod/DGBJG9-1900KFFCK"
    },

    # 燦坤
    {
        "store": "燦坤",
        "version": "數位版",
        "name": "PS5 Slim 數位版",
        "url": "https://www.tk3c.com/product/263749"
    },
    {
        "store": "燦坤",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版",
        "url": "https://www.tk3c.com/product/263750"
    },

    # 神腦
    {
        "store": "神腦",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版",
        "url": "https://online.senao.com.tw/Mart/1388654"
    },

    # Acer 官方商城
    {
        "store": "Acer官方商城",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版",
        "url": "https://store.acer.com/zh-tw/marketplace-0047587"
    },

    # 德周電玩
    {
        "store": "德周電玩",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版",
        "url": "https://texas.com.tw/index.php/product/info?id=5812&lang=zh_tw&product_type=new"
    },
    {
        "store": "德周電玩",
        "version": "數位版",
        "name": "PS5 Slim 數位版",
        "url": "https://texas.com.tw/index.php/product/info?id=5813&lang=zh_tw&product_type=new"
    },

    # 金石堂
    {
        "store": "金石堂",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版組合",
        "url": "https://www.kingstone.com.tw/basic/3030000097779/"
    },
    {
        "store": "金石堂",
        "version": "光碟版",
        "name": "PS5 Slim 光碟版組合",
        "url": "https://www.kingstone.com.tw/basic/3030000098453/"
    }
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
    ),
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8"
}

SOLD_WORDS = [
    "已售完", "售完", "缺貨", "無庫存", "補貨中",
    "貨到通知我", "預購", "預售", "福利品",
    "福利機", "二手", "整新機", "展示機"
]

IN_STOCK_WORDS = [
    "加入購物車", "立即購買", "立即結帳",
    "有現貨", "庫存充足"
]


def send_line_message(message):
    token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
    user_id = os.getenv("LINE_USER_ID")

    if not token or not user_id:
        print("錯誤：找不到 LINE Secrets")
        return False

    try:
        response = requests.post(
            "https://api.line.me/v2/bot/message/push",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            json={
                "to": user_id,
                "messages": [
                    {"type": "text", "text": message[:4900]}
                ]
            },
            timeout=20
        )
        print("LINE 回應：", response.status_code, response.text)
        return response.status_code == 200
    except requests.RequestException as error:
        print("LINE 發送失敗：", error)
        return False


def load_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as file:
        json.dump(state, file, ensure_ascii=False, indent=2)


def walk_json(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk_json(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_json(child)


def extract_product_data(soup):
    prices = []
    availability = []
    names = []

    for tag in soup.find_all("meta"):
        prop = (
            tag.get("property")
            or tag.get("name")
            or tag.get("itemprop")
            or ""
        ).lower()
        content = tag.get("content", "").strip()

        if not content:
            continue

        if prop in ("product:price:amount", "og:price:amount", "price"):
            prices.append(content)

        if prop in ("og:title", "twitter:title"):
            names.append(content)

    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or script.get_text())
        except (json.JSONDecodeError, TypeError):
            continue

        for item in walk_json(data):
            if item.get("@type") in ("Product", ["Product"]):
                if item.get("name"):
                    names.append(str(item["name"]))

                offers = item.get("offers", [])
                if isinstance(offers, dict):
                    offers = [offers]

                for offer in offers:
                    if not isinstance(offer, dict):
                        continue

                    if offer.get("price") is not None:
                        prices.append(str(offer["price"]))

                    if offer.get("priceSpecification", {}).get("price"):
                        prices.append(
                            str(offer["priceSpecification"]["price"])
                        )

                    if offer.get("availability"):
                        availability.append(
                            str(offer["availability"]).lower()
                        )

    price = None
    for raw in prices:
        match = re.search(r"\d[\d,]*(?:\.\d+)?", raw)
        if match:
            try:
                value = int(float(match.group().replace(",", "")))
                if 5000 <= value <= 100000:
                    price = value
                    break
            except ValueError:
                pass

    return price, availability, names


def check_product(product):
    url = product["url"]

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=25,
            allow_redirects=True
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        page_text = soup.get_text(" ", strip=True)

        # 確認頁面與 PS5 商品相關
        combined_text = (
            page_text + " " + " ".join(
                tag.get("content", "")
                for tag in soup.find_all("meta")
            )
        ).lower()

        if "ps5" not in combined_text and "playstation 5" not in combined_text:
            print("頁面不是可辨識的 PS5 商品：", product["store"])
            return None

        # 排除福利品、二手、預購、明確缺貨
        if any(word in page_text for word in SOLD_WORDS):
            print("排除缺貨或不符合條件：", product["store"])
            return None

        price, availability, names = extract_product_data(soup)

        # 價格必須能從商品結構資料確認
        if price is None or price >= MAX_PRICE:
            print("價格無法確認或超過門檻：", product["store"])
            return None

        # 必須有明確的 InStock 資料或頁面購買按鈕
        has_structured_stock = any(
            "instock" in item or "limitedavailability" in item
            for item in availability
        )
        has_purchase_button = any(
            word in page_text for word in IN_STOCK_WORDS
        )

        if not has_structured_stock and not has_purchase_button:
            print("沒有可靠的可購買標示：", product["store"])
            return None

        title = names[0] if names else product["name"]

        return {
            "store": product["store"],
            "version": product["version"],
            "name": title,
            "price": price,
            "url": response.url
        }

    except requests.RequestException as error:
        print("網站讀取失敗：", product["store"], error)
        return None


def main():
    print("PS5 Stock Monitor 啟動")
    print("時間：", datetime.now(timezone.utc).isoformat())
    print("價格上限：NT$", MAX_PRICE)

    state = load_state()

    for product in PRODUCTS:
        print("\n檢查：", product["store"], product["name"])
        result = check_product(product)

        if not result:
            continue

        key = product["store"] + "|" + product["url"]
        current_status = str(result["price"]) + "|IN_STOCK"

        if state.get(key) == current_status:
            print("已通知過，略過")
            continue

        message = (
            "🎮 PS5 可能有現貨！\n\n"
            f"商城：{result['store']}\n"
            f"版本：{result['version']}\n"
            f"商品：{result['name']}\n"
            f"價格：NT${result['price']:,}\n\n"
            f"商品網址：\n{result['url']}\n\n"
            "請立即進入商城確認台灣公司貨、賣家身分及實際結帳狀態。"
        )

        if send_line_message(message):
            state[key] = current_status
            save_state(state)
            print("LINE 通知成功")
        else:
            print("LINE 通知失敗，保留下一次重試")

    print("\n本次監控完成")


if __name__ == "__main__":
    main()
