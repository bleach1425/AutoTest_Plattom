from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver import ChromeOptions
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
import config
import importlib
from TG_sendMessage import Bot_sendMessage
from tqdm import tqdm
import os
from datetime import datetime
import requests
import random
import json
import gc
import sys
import time

importlib.reload(config)
URLDICT = config.URLDICT

# 測試平台 版主 ctup(預設), 代理 agup
try:
    mode = sys.argv[1]
except IndexError:
    # 預設檢查版主端
    mode = "ctup"

### 測單站格式 cu ###
### 測多站格式 ab,ag,cu ###

try:
    test_state = sys.argv[2]
    if "," in test_state:
        testStateList = test_state.split(',')
    else:
        testStateList = []
        testStateList.append(test_state)
    # 只要執行特定站時，透過傳入的List篩選並重新生成URLDICT
    URLDICT = {key: URLDICT[key] for key in testStateList if key in URLDICT}
except IndexError:
    pass


test_account = "tester03"

today = str(datetime.now().strftime("%Y%m%d"))

option = webdriver.ChromeOptions()
option.add_argument("--disable-notifications")
# option.add_argument("--headless")
option.add_argument("window-size=1920x1080")

driverpath = r"C:\Users\arno\AppData\Local\Programs\Python\Python311\Scripts\chromedriver.exe"
base_service = Service(executable_path=driverpath)
driver = webdriver.Chrome(service = base_service, options=option)
actions = ActionChains(driver)
wait = WebDriverWait(driver, 30)
driver.maximize_window()
driver.implicitly_wait(20)

outlist = ["marketing/rebate-blacklist-settings", "marketing/get-trial-rebate", "organization/member", "platform/ip-log"]
result = []

with open("url.json", mode='r', encoding="utf-8") as file:
    data = json.load(file)

for state, domain in URLDICT.items():
    # get user_id
    # url = f"https://api.{domain}/api/login?subDomain=www&lang=zh-Hant"
    # payload = {
    #     "last_login_browser": "",
    #     "last_login_device": "desktop",
    #     "last_login_system": "",
    #     "user_identify": test_account,
    #     "password": test_account,
    #     "captcha": ""
    # }
    # r = requests.post(url, json=payload)
    # id = r.json()['result']['id']

    # Log Error Url
    error_list = []

    # 計算耗時
    start_time = time.time()
    try:
        driver.get(f"https://{mode}." + domain)
    except TimeoutException:
        print(f"載入 {state} 超時，請確認該站狀態")
        continue
    except:
        message = f"{state} 網站服務異常，請確認該站狀態"
        print(message)
        Bot_sendMessage(message)
        continue

    # Input Account & Password
    con = driver.find_elements(By.CLASS_NAME, "form-control ")
    if state == "ab" or state == "xxx" or state == "newab" or state == "newac" or state == "newad" or state == "zz" or state == "zx" or state == "zy":
        con[0].send_keys("root")
        con[1].send_keys("NqTWhcX9NZR5bDt6")
    elif state == "ag" or state == "newag":
        con[0].send_keys("upgroot")
        con[1].send_keys("PzsqeQt9EKyPb8Uq")
    elif state == "xx":
        """測試版主&代理自建帳號"""
        con[0].send_keys("ego6868")
        con[1].send_keys("aass1234")
    else:
        con[0].send_keys("root")
        con[1].send_keys("ALeLh7PhYQE9GR8")
    # Login
    driver.find_element(By.CLASS_NAME, "btn.btn-primary.btn-block").click()
    
    # 版主 or 自薦協作需要輸入驗證碼
    if state == "xx" and mode == "ctup":
        input("等待輸入auth驗證碼")

    # Find All Href
    menu = driver.find_elements(By.CLASS_NAME, 'treeview-item.menu-item.icon')
    url_list = [n.get_attribute("href") for n in menu]
    # Not in urllist
    csrftoken = [n.get_attribute("content") for n in driver.find_elements(By.TAG_NAME, "meta") if n.get_attribute("name") == "csrf-token"][0]
    userinfo = f"https://{mode}.{domain}/zh-Hant/organization/member/"
    # userinfoFull = f"https://{mode}.{domain}/zh-Hant/organization/member/{id}"
    agentinfo = f"https://{mode}.{domain}/zh-Hant/organization/agent?_token={csrftoken}&username_like=DFL&name_like=&mobile_like=&block_status%5B%5D=unblock&block_status%5B%5D=block&depth%5B%5D=2&per_page=10"
    stationwallet = f"https://{mode}.{domain}/zh-Hant/finance/station-wallet?member_username={test_account}&member_username_search_type=1"
    
    if mode == "ctup":
        if state == "eh" or state == "ew":
            stationwallet_trade = f"https://{mode}.{domain}/zh-Hant/finance/station-wallet-trade?member_username=tester02"
        else:    
            stationwallet_trade = f"https://{mode}.{domain}/zh-Hant/finance/station-wallet-trade?member_username={test_account}"
        url_list.append(stationwallet)
        url_list.append(stationwallet_trade)
    
    # url_list.append(userinfo)
    # url_list.append(userinfoFull)
    url_list.append(agentinfo)
    url_list = list(set(url_list))
    # print(url_list[-2:])
    # Loop Run All
    try:
        for u in tqdm(url_list):
            # 轉換輸出格式
            if "/zh-Hant/" in u:
                target = u.split("/zh-Hant/")[1]
            elif "undefined" in u:
                print("Page not found: ", u)
                continue
            else:
                target = u
            if "?" in target:
                if target != "finance/payment?type=deposit" and target != "finance/payment?type=withdraw":
                    target = target.split("?")[0]
            # if u == userinfoFull:
            #     continue
            elif target in outlist:
                continue

            # Get Error Append To Error_List
            driver.get(u)
            if driver.title == "Error":
                error_list.append(u) # data[target] Jenkins中文顯示問題
        random.randint(1, 4)
        # End a State, Print Result
        result.append(state)
        print(f"State: {state}, Error List: {error_list}")
        if error_list:
            Bot_sendMessage((state, error_list))
        gc.collect()
    except Exception as e:
        print(u, e)
    finally:
        # 計算耗時
        end_time = time.time()
        cost_time = (round(end_time - start_time, 2))
        transerTime = str(round(cost_time/60, 2))
        print(f"[{state}] Cost Time: {str(transerTime)}")
        if cost_time >= 900:
            transerTime = str(round(cost_time/60, 2))
            Bot_sendMessage([state, transerTime + " min"])
driver.quit()

