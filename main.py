
import os
import requests
from datetime import datetime

def send_line_message(message):
    token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
    user_id = os.getenv("LINE_USER_ID")

    if not token or not user_id:
        print("錯誤：找不到 LINE Secrets")
        return False

    url = "https://api.line.me/v2/bot/message/push"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    data = {
        "to": user_id,
        "messages": [
            {
                "type": "text",
                "text": message
            }
        ]
    }

    response = requests.post(
        url,
        headers=headers,
        json=data,
        timeout=20
    )

    print("LINE 回應狀態：", response.status_code)
    print("LINE 回應內容：", response.text)

    return response.status_code == 200


if __name__ == "__main__":
    print("PS5 補貨雷達啟動")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    success = send_line_message(
        f"🎮 PS5 補貨雷達測試成功！\n測試時間：{now}\nLINE 通知功能已連線。"
    )

    if success:
        print("LINE 測試訊息發送成功")
    else:
        print("LINE 測試失敗，請檢查設定")
