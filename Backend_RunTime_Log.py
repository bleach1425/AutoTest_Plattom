from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver import ChromeOptions
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from tqdm import tqdm
import requests
# import chromedriver_autoinstaller
import concurrent.futures
import time
from functools import wraps
from datetime import datetime
import pandas as pd
import gc
import os
import json
import random

# chromedriver_autoinstaller.install()
option = webdriver.ChromeOptions()
option.add_argument("--disable-notifications") 
option.add_argument("--incognito")
option.add_argument("--headless")

def Diff(li1, li2): 
    return (list(set(li1).symmetric_difference(set(li2))))

# 輸出位置
output_path = "C:/Users/arno/BackendLog"
# 日期 & 資料夾初始化
get_today = datetime.now()
today = get_today.strftime('%Y-%m-%d')
if not os.path.exists(os.path.join(output_path, today)):
    os.mkdir(os.path.join(output_path, today))

# 特定站點清單
URLDICT = {
    # "ab": "superab.dev",
    # "ai": "q8.bet",
    "cu": "888ry8.com",
    "dk": "88bwin.net",
    "eg": "sp88.bet",
}

# 排除畫面
outlist = ["marketing/rebate-blacklist-settings", "marketing/get-trial-rebate", "organization/member", "platform/ip-log"]

# 讀取轉換字典
with open("url.json", mode='r', encoding="utf-8") as file:
    data = json.load(file)


test_account = "tester03"
result = []

# 初始化
driverpath = r"C:\Users\arno\AppData\Local\Programs\Python\Python311\Scripts\chromedriver.exe"
base_service = Service(executable_path=driverpath)
driver = webdriver.Chrome(service = base_service, options=option)
actions = ActionChains(driver)
wait = WebDriverWait(driver, 10)
driver.maximize_window()
driver.implicitly_wait(10)

for i, n in enumerate(URLDICT):
    globals()[n] = []
    if n in result:
        continue
    # get user_id
    url = f"https://api.{URLDICT[n]}/api/login?subURLDICT[n]=www&lang=zh-Hant"
    payload = {
        "last_login_browser": "",
        "last_login_device": "desktop",
        "last_login_system": "",
        "user_identify": test_account,
        "password": test_account,
        "captcha": ""
    }
    r = requests.post(url, json=payload)
    # print(r.status_code, r.text)
    id = r.json()['result']['id']

    # Log Error Url
    error_list = []
    try:
        driver.get("https://ctup." + URLDICT[n])
        # Input Account & Password
        con = driver.find_elements(By.CLASS_NAME, "form-control ")
        if n == "ab" or n == "xx":
            con[0].send_keys("root")
            con[1].send_keys("NqTWhcX9NZR5bDt6")
        elif n == "ag":
            con[0].send_keys("upgroot")
            con[1].send_keys("PzsqeQt9EKyPb8Uq")
        elif n == "NEW_AB" or n == "NEW_AA":
            con[0].send_keys("root")
            con[1].send_keys("aRQU2nPxDTagWQV0")
        else:
            con[0].send_keys("root")
            con[1].send_keys("ALeLh7PhYQE9GR8")
        # Login
        driver.find_element(By.CLASS_NAME, "btn.btn-primary.btn-block").click()
        # Find All Href
        menu = driver.find_elements(By.CLASS_NAME, 'treeview-item.menu-item.icon')
        url_list = [n.get_attribute("href") for n in menu]
        # Not in urllist
        csrftoken = [n.get_attribute("content") for n in driver.find_elements(By.TAG_NAME, "meta") if n.get_attribute("name") == "csrf-token"][0]
        userinfo = f"https://ctup.{URLDICT[n]}/zh-Hant/organization/member/"
        userinfoFull = f"https://ctup.{URLDICT[n]}/zh-Hant/organization/member/{id}"
        agentinfo = f"https://ctup.{URLDICT[n]}/zh-Hant/organization/agent?_token={csrftoken}&username_like=DFL&name_like=&mobile_like=&block_status%5B%5D=unblock&block_status%5B%5D=block&depth%5B%5D=2&per_page=10"
        stationwallet = f"https://ctup.{URLDICT[n]}/zh-Hant/finance/station-wallet?member_username={test_account}&member_username_search_type=1"
    
        if n == "eh":
            stationwallet_trade = f"https://ctup.{URLDICT[n]}/zh-Hant/finance/station-wallet-trade?member_username=tester02"
        else:    
            stationwallet_trade = f"https://ctup.{URLDICT[n]}/zh-Hant/finance/station-wallet-trade?member_username={test_account}"
        url_list.append(stationwallet)
        url_list.append(stationwallet_trade)


        url_list.append(userinfo)
        url_list.append(userinfoFull)
        url_list.append(agentinfo)
        # Loop Run All
        p_url_list = sorted(list(set(url_list)))
        # diff1 = [x for x in url_list if x not in p_url_list]  # list1 中有但 list2 沒有
        # print(diff1)
        for u in tqdm(p_url_list):
            # 轉換輸出格式
            # print(u, )
            target = u.split("/zh-Hant/")[1]
            if "?" in target:
                if target != "finance/payment?type=deposit" and target != "finance/payment?type=withdraw":
                    target = target.split("?")[0]
            elif target in outlist:
                continue
            # 輸贏報表特例
            if "win-lose-report-v2" in u:
                start_t = time.time()
                driver.get(u)
                wait.until_not(EC.visibility_of_element_located((By.CLASS_NAME, "swal2-container.swal2-center.swal2-fade.swal2-shown")))
                end_t = time.time()
            else:
                start_t = time.time()
                driver.get(u)
                end_t = time.time()
            if u == userinfoFull:
                unit_time = ("會員詳細", round((end_t-start_t), 2))
                globals()[n].append(unit_time)
            else:
                try:
                    unit_time = (f"{data[target]}", round((end_t-start_t), 2))
                    globals()[n].append(unit_time)
                except:
                    print("This Page Doesn't Exist: ", target)
            # Get Error Append To Error_List
            if driver.title == "Error":
                error_list.append(data[target])
            random.randint(1, 3)
        # End a State, Print Result
        result.append(n)
        print(f"State: {n}, Error List: {error_list}")
    except Exception as e:
        print(u, e)

# 輸出檔案調整位置
filePath = os.path.join(output_path, today, f"{today}_後台各單元開啟時間.xlsx")
with pd.ExcelWriter(filePath, engine='openpyxl') as writer:
    for i, n in enumerate(URLDICT):
        df = pd.DataFrame(globals()[n], columns=["單元", "耗時"])
        df.to_excel(writer, sheet_name=n, index=False)

gc.collect()
