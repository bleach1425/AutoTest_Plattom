from seleniumwire import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from TG_sendMessage import Bot_sendMessage
import config
import importlib
from collections import Counter
import time
import re

importlib.reload(config)
URLDICT = config.URLDICT

# 參數
api_list = []
url = "nice666.net"
account = "tester03"
password = "tester03"

# 配置 Chrome 以啟用 DevTools
chrome_options = Options()
# chrome_options.add_argument("--headless")  # 無頭模式，適合在後台運行
chrome_options.add_argument("window-size=1920x1080")

options = {
    'request_storage_base_dir': '/tmp/seleniumwire',  # 自定義請求儲存目錄
}
driverpath = r"C:\Users\arno\AppData\Local\Programs\Python\Python311\Scripts\chromedriver.exe"

# 啟動 Chrome 瀏覽器
service = Service(driverpath)  # 替換為你的 chromedriver 路徑
driver = webdriver.Chrome(service=service, seleniumwire_options=options,  options=chrome_options)
driver.maximize_window()
wait = WebDriverWait(driver, 30)

# 設置請求攔截器
def request_interceptor(request):
    # 篩選 URL 開頭包含 "api" 的請求
    if f"api.{url}" in request.url:  # 只需要包含 api 這個字串即可
        api_list.append(request.url)

def wait_for_all_api_requests(driver, timeout=8, reset_requests=False):
    start_time = time.time()

    if reset_requests:
        driver.requests.clear()

    baseline_ids = {id(r) for r in driver.requests}

    IGNORE_PATHS = [
        "/broadcasting/auth",
        "/lobby/version",
    ]
    IGNORE_REGEX = re.compile("|".join(re.escape(p) + "$" for p in IGNORE_PATHS))

    while True:
        pending = [
            r for r in driver.requests
            if id(r) not in baseline_ids
            and "api." in r.url
            and "img" not in r.url
            and "imgfly" not in r.url
            and not r.response
            and not IGNORE_REGEX.search(r.url)
        ]
        if not pending:
            break

        if time.time() - start_time > timeout:
            print("⏰ 等待逾時，仍有 API 請求未完成：")
            for req in pending:
                try:
                    print(f"  - {req.method} {req.url}")
                except Exception:
                    print("  - 無法讀取請求資訊")
            break
        time.sleep(0.2)

passList = ["eh", "ek", "el", "en", "ep"]

test_pages = ["games?category=e-game", "lobby/activity",  "user/point/deposit", "user/point/withdraw", "user/wallet", "user/inbox", "user/gift", "vip/center", "vip/raffletickets",  "user/profile", "user/bankbook", "user/point", "user/report", "lobby/announcement", "lobby/service/"]

for station, domain in URLDICT.items():
    print(f"State: {station}")
    # 將攔截器設置到 driver 上
    driver.request_interceptor = request_interceptor

    # 打開頁面
    try:
        driver.get(f"https://{domain}/auth/login/")
    except TimeoutException:
        print(f"載入 {station} 超時，請確認該站狀態")
        continue
    """""""""
    先處理登入前的頁面
    處理完先登入再繼續執行
    """""""""
    # # 執行其他操作...
    Apicount = Counter(api_list)
    # 篩選出出現次數大於等於 2 的元素
    filtered = {key: value for key, value in Apicount.items() if value >= 2}
    if filtered:
        message = f"[{station}] " + "login" + ": " + str(filtered)
        Bot_sendMessage(message)
        # print(f"[{station}] " + "login" + ": " + str(filtered))
    if station not in passList:
        driver.get(f"https://{domain}/auth/register")
        Apicount = Counter(api_list)
        # 篩選出出現次數大於等於 2 的元素
        filtered = {key: value for key, value in Apicount.items() if value >= 2}
        if filtered:
            message = f"[{station}] " + "register" + ": " + str(filtered)
            Bot_sendMessage(message)
            # print(f"[{station}] " + "register" + ": " + str(filtered))
    
    # 登入後繼續測試
    try:
        driver.get(f"https://{domain}/auth/login")
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input")))
        driver.find_elements(By.CSS_SELECTOR, 'input')[0].send_keys(account)
        driver.find_elements(By.CSS_SELECTOR, 'input')[1].send_keys(password)
        driver.find_elements(By.TAG_NAME, "button")[3].click()
        time.sleep(3)
    except:
        driver.save_screenshot("Error.png")

    for page in test_pages:
        try:
            driver.get(f"https://{domain}/{page}")
        except:
            print(f"{station}_{page} 有問題請確認")
            continue
        # 將攔截器設置到 driver 上
        driver.request_interceptor = request_interceptor
        # # 執行其他操作...
        Apicount = Counter(api_list)
        # 篩選出出現次數大於等於 2 的元素
        filtered = {key: value for key, value in Apicount.items() if value >= 2}
        if filtered:
            message = f"[{station}] " + page + ": " + str(filtered)
            Bot_sendMessage(message)
            # print(f"[{station}] " + page + ": " + str(filtered))
# End Test Message
print("Finish")
driver.quit()
