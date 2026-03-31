from seleniumwire import webdriver
from selenium.webdriver.chrome.options import Options
import config
from TG_sendMessage import Bot_sendMessage
from loguru import logger
import time
import json
import importlib

importlib.reload(config)
URLDICT = config.URLDICT

def check_all_js_requests(driver, wait_time=5):
    # 開啟 Network 監聽
    driver.execute_cdp_cmd("Network.enable", {})

    time.sleep(wait_time)  # 等待請求送出

    logs = driver.get_log("performance")

    id_to_url = {}  # 用來存放 requestId 對應的 URL
    success_js = []
    failed_js = []
    blocked_js = []

    for entry in logs:
        msg = json.loads(entry["message"])["message"]
        method = msg.get("method")
        params = msg.get("params", {})

        # 關鍵點 1：先抓請求發出的瞬間，存下 ID 與 URL 的對應關係
        if method == "Network.requestWillBeSent":
            url = params.get("request", {}).get("url", "")
            if url.endswith(".js") or params.get("type") == "Script":
                id_to_url[params["requestId"]] = url

        # 關鍵點 2：處理 Response
        elif method == "Network.responseReceived":
            rid = params.get("requestId")
            url = id_to_url.get(rid, params.get("response", {}).get("url", "unknown"))
            status = params.get("response", {}).get("status")
            
            if url.endswith(".js"):
                if status == 200:
                    success_js.append(url)
                else:
                    failed_js.append((url, status))

        # 關鍵點 3：處理 LoadingFailed (解決你看到的數字問題)
        elif method == "Network.loadingFailed":
            rid = params.get("requestId")
            # 從剛才存的表裡面查出真正的網址
            url = id_to_url.get(rid, f"未知資源({rid})")
            error_text = params.get("errorText", "unknown")
            
            if params.get("type") == "Script" or url.endswith(".js"):
                blocked_js.append((url, error_text))

    # 這次回傳 3 個，不會再報錯了
    return success_js, failed_js, blocked_js


if __name__ == "__main__":
    options = Options()
    # options.add_argument("--headless")
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})

    driver = webdriver.Chrome(options=options)

    for state, domain in URLDICT.items():
        logger.info(f"開始檢查 {state} {domain}")

        driver.get(f"https://{domain}")
        driver.maximize_window()
        time.sleep(3)
        success, failed, blocked = check_all_js_requests(driver, wait_time=5)
        message = ""
        if failed and blocked:
            print("❌ 失敗的 JS：", failed)
            print("🚫 被阻擋的 JS：", blocked)
            message = f"站台: {state}\n❌ 失敗的 JS：{str(failed)}\n🚫 被阻擋的 JS：{str(blocked)}"
            Bot_sendMessage(message, "-5160904905")
        if failed:
            print("❌ 失敗的 JS：", failed)
            message = f"站台: {state}\n❌ 失敗的 JS：{str(failed)}"
            Bot_sendMessage(message, "-5160904905")
        if blocked:
            print("🚫 被阻擋的 JS：", blocked)
            message = f"站台: {state}\n🚫 被阻擋的 JS：{str(blocked)}"
            Bot_sendMessage(message, "-5160904905")
        # print("*" * 12)

    driver.quit()