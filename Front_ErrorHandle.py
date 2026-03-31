from seleniumwire import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.wait import WebDriverWait
from urllib.parse import urlparse, parse_qsl
from loguru import logger
import config
import importlib
from TG_sendMessage import Bot_sendMessage
import time
import json
import re

importlib.reload(config)
URLDICT = config.URLDICT

start_time = time.time()

def wait_for_local_token(driver, key="auth._token.local", timeout=15):
    """
    等到 localStorage 中出現指定 key，回傳其 value。
    :param driver: Selenium WebDriver 物件
    :param key: localStorage 的 key（預設 "auth._token.local"）
    :param timeout: 最長等待秒數
    :return: token 字串；若逾時則拋 TimeoutException
    """
    wait = WebDriverWait(driver, timeout, poll_frequency=0.5)
    
    # WebDriverWait 會重複呼叫這個 lambda，直到回傳「非 None、非空字串」為止
    token = wait.until(
        lambda d: d.execute_script(
            "return window.localStorage.getItem(arguments[0]);", key
        ) or None     # localStorage 若回傳 null 會變成 Python 的 None
    )
    return token

def wait_for_api_start(driver, timeout=5):
    start_time = time.time()
    while True:
        api_requests = [r for r in driver.requests if "api." in r.url]
        if api_requests:
            return
        if time.time() - start_time > timeout:
            return
        time.sleep(0.1)

def wait_for_all_api_requests(driver, domain, timeout=8, reset_requests=False):
    start_time = time.time()

    if reset_requests:
        driver.requests.clear()

    baseline_ids = {id(r) for r in driver.requests}

    IGNORE_PATHS = [
        "/broadcasting/auth",
        "/lobby/version",
    ]
    IGNORE_REGEX = re.compile("|".join(re.escape(p) + "$" for p in IGNORE_PATHS))

    pending = []

    while True:
        pending = [
            r for r in driver.requests
            if id(r) not in baseline_ids
            if domain in r.url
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

def process_byte(origin_data):
    json_start = origin_data.find(b'{')
    if json_start == -1:
        pass
        # print("❌ 找不到 JSON 起點 `{`")
    else:
        json_part = origin_data[json_start:]
        try:
            json_str = json_part.decode('utf-8')
            data = json.loads(json_str)
            # print("✅ 成功解析：", data)
            return data
        except Exception as e:
            pass
            # print("❌ 解析錯誤：", e)
# 設置攔截回調函數
def handle_response(request, response):
    # if "api." in request.url:
        # print("🎯 攔截到 API:", request.url)
    if "api." in request.url and "img" not in request.url and "imgfly" not in request.url:
        body = response.body
        payload = request.body
        data = process_byte(body)
        payload = process_byte(payload)

        if response.status_code == 300 or response.status_code >= 400:
            # print("🎯 攔截到 錯誤的API:", request.url)
            error_dict = {
                "request_url": request.url,
                # "request_method": request.method,
                "request_payload": payload,
                "request_date": request.date,
                "response_status_code": response.status_code,
                "response_data": data
            }
            if not any (error_dict["request_url"] == n["request_url"] for n in error_list):
                error_list.append(error_dict)
            else:
                pass
            # logger.error({"station: ": station,"error_list": error_list})
            # 輸出Error資訊
            # print("*" *16)
            # print(f"Request URL: {request.url}")
            # print(f"Request Method: {request.method}")
            # print(f"Reques Payload: ", payload)
            # print(f"Request Date: ", request.date)
            # print(f"Response Status Code: {response.status_code}")
            # print(f"Reponse Body: ", data)
            # print("*" *16)
            # print()

def url_equals_ignore_trailing_slash_and_strict_query(expected_url):
    parsed_expected = urlparse(expected_url)
    expected_path = parsed_expected.path.rstrip('/')
    expected_query = dict(parse_qsl(parsed_expected.query))

    def _predicate(driver):
        parsed_actual = urlparse(driver.current_url)
        actual_path = parsed_actual.path.rstrip('/')
        actual_query = dict(parse_qsl(parsed_actual.query))
        
        return actual_path == expected_path and actual_query == expected_query

    return _predicate

# 設置Logger
logger.add("./Log/app.log", format="{time} - {level} - {message}", rotation="500 MB", level="ERROR", enqueue=True)

# Chromedriver位置
driverpath = r"C:\Users\arno\AppData\Local\Programs\Python\Python311\Scripts\chromedriver.exe"

# Chrome Option設定
chrome_options = Options()
# chrome_options.add_argument("--headless")  # 無頭模式
# chrome_options.add_argument("--remote-debugging-port=5555")  # 啟用 DevTools 協議

# 測試資訊
# error_list = []
passList = ["eh", "ek", "el", "en", "ep"]
test_pages = ["games?category=e-game", "lobby/activity",  "user/point/deposit", "user/point/withdraw", "user/wallet", "user/inbox", "user/gift", "vip/center", "vip/raffletickets",  "user/profile", "user/bankbook", "user/point", "user/report", "lobby/announcement", "lobby/service/"]
account, password = "tester03", "tester03"

# 啟動 Chrome 瀏覽器
base_service = Service(executable_path=driverpath)
driver = webdriver.Chrome(service=base_service, options=chrome_options)
wait = WebDriverWait(driver, 5)
driver.maximize_window()

# 註冊事件監聽
driver.response_interceptor = handle_response

for station, domain in URLDICT.items():
    print(f"station: {station}")
    error_list = []
    logger.info(f"State: {station}")
    """""""""
    首頁>登入頁>其他頁
    """""""""
    try:
        driver.get(f"https://{domain}/")
    except TimeoutException:
        print(f"載入 {station} 超時，請確認該站狀態")
        continue
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")  # 確保 DOM 初始化（必要時）
    driver.requests.clear()
    wait_for_api_start(driver)
    logger.info({"state": "Home"})
    # 等所有api & js執行完畢
    wait_for_all_api_requests(driver, domain, reset_requests=True)

    # print("當前頁面: ", "Login")
    try:
        driver.get(f"https://{domain}/auth/login")
    except TimeoutException:
        print(f"載入 {station} 超時，請確認該站狀態")
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")  # 確保 DOM 初始化（必要時）
    driver.requests.clear()
    wait_for_api_start(driver)
    # 等所有api & js執行完畢
    wait_for_all_api_requests(driver, domain, reset_requests=True)

    # 登入後繼續測試
    try:
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input")))
        driver.find_elements(By.CSS_SELECTOR, 'input')[0].send_keys(account)
        driver.find_elements(By.CSS_SELECTOR, 'input')[1].send_keys(password)
        driver.find_elements(By.TAG_NAME, "button")[3].click()
    except TimeoutException:
        driver.save_screenshot("test.png")
    
    # 確認是否成功登入至會員端 
    try:
        wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "v-window__container")))
    except TimeoutException:
        print("Doesn't Have Container")

    # 確認是否成功登入至會員端 
    try:
        token_value = wait_for_local_token(driver, timeout=60)
    except TimeoutException:
        print("⏰ 30 秒內沒找到 auth._token.local！")
    for page in test_pages:
        # print("當前頁面: ", page)
        logger.info({"state": page})
        target_url = f"https://{domain}/{page}"
        driver.get(target_url)
        wait.until(lambda d: d.execute_script("return document.readyState") == "complete")  # 確保 DOM 初始化（必要時）
        driver.requests.clear()
        wait_for_api_start(driver)
        try:
            wait.until(url_equals_ignore_trailing_slash_and_strict_query(target_url))
        except:
            print(station + ": " + f"Not Found {page}")
            # driver.save_screenshot(f"Error_{page}.png")
            continue
        # 等所有api & js執行完畢
        wait_for_all_api_requests(driver, domain, reset_requests=True)
        # break
    if error_list:
        logger.error({"station: ": station, "error_list": error_list})
        error_list = []
    else:
        pass

    # Bot_sendMessage(str(error_list))
# 結束測試
end_time = time.time()
cost_time = (round(end_time - start_time, 2))
transerTime = str(round(cost_time/60, 2))
print("耗時: ", transerTime)
print("Test Finish")
driver.quit()
