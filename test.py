# import threading
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver import ChromeOptions
# from selenium.webdriver.support.wait import WebDriverWait
# from selenium.webdriver.common.action_chains import ActionChains
# from selenium.common.exceptions import TimeoutException
# from selenium.webdriver.chrome.service import Service
# from tqdm import tqdm
# import os
# from datetime import datetime
# import requests
# import random
# import json
# import gc
# import sys
# import time
# from TG_sendMessage import Bot_sendMessage
# from concurrent.futures import ThreadPoolExecutor, as_completed

# # ==========================================================
# # Thread + Selenium 自動化測試版本（保留原特例邏輯）
# # ==========================================================

# # 測試平台 版主 ctup(預設), 代理 agup
# try:
#     mode = sys.argv[1]
# except IndexError:
#     mode = "ctup"

# # 測試站點
# URLDICT = {
#     "cu": "888ry8.com",
#     "cx": "hwnbet8.com",
#     "db": "bm8899.com",
#     "dh": "bc888.net",
#     "dk": "88bwin.net",
#     "dn": "da388.net",
#     "dq": "r8tw.cc",
#     "ds": "sh178.net",
#     "ee": "gb369.net",
#     "eg": "sp88.bet",
#     "eh": "hy6888.net",
#     # "ei":"ubet188.net",
#     "ek": "gcb6688.com",
#     "el": "TC555.net",
#     "en": "9r688.com",
#     "eo": "poly688.com",
#     "ep": "fh1688.com",
#     "et": "9j168.com",
#     "eu": "sp88pro.bet",
#     "ev": "play28.net",
#     "ew": "akbplus.net",
#     "ex": "ego6868.com",
#     "ey": "egou6868.com",
#     "ez": "sy88vip.com",
#     "fa": "ty1788.vip",
#     "fb": "aug8.net",
#     # "newag": "superag.dev",
#     "newab": "superab.dev",
#     # "newac": "superac.dev",
#     # "newad": "superad.dev",
# }

# try:
#     test_state = sys.argv[2]
#     if "," in test_state:
#         testStateList = test_state.split(',')
#     else:
#         testStateList = [test_state]
#     URLDICT = {key: URLDICT[key] for key in testStateList if key in URLDICT}
# except IndexError:
#     pass


# test_account = "tester03"
# today = str(datetime.now().strftime("%Y%m%d"))

# option = webdriver.ChromeOptions()
# option.add_argument("--disable-notifications")
# # option.add_argument("--headless")
# option.add_argument("window-size=1920x1080")

# driverpath = r"C:\\Users\\arno\\AppData\\Local\\Programs\\Python\\Python311\\Scripts\\chromedriver.exe"
# base_service = Service(executable_path=driverpath)

# outlist = ["marketing/rebate-blacklist-settings", "marketing/get-trial-rebate", "organization/member", "platform/ip-log"]

# with open("url.json", mode='r', encoding="utf-8") as file:
#     data = json.load(file)

# start_time = time.time()

# # ========== Worker ==========
# def worker(state, domain, position):
#     error_list = []

#     driver = webdriver.Chrome(service=base_service, options=option)
#     actions = ActionChains(driver)
#     wait = WebDriverWait(driver, 30)
#     driver.maximize_window()
#     driver.implicitly_wait(20)

#     # 輸入帳號密碼特例保留
#     try:
#         driver.get(f"https://{mode}.{domain}")
#     except TimeoutException:
#         print(f"載入 {state} 超時，請確認該站狀態")
#         driver.quit()
#         return
#     except:
#         print(f"{state} 網站服務異常，請確認該站狀態")
#         driver.quit()
#         return

#     con = driver.find_elements(By.CLASS_NAME, "form-control ")
#     if state in ["ab","xxx","newab","newac","newad","zz","zx","zy"]:
#         con[0].send_keys("root")
#         con[1].send_keys("NqTWhcX9NZR5bDt6")
#     elif state in ["ag","newag"]:
#         con[0].send_keys("upgroot")
#         con[1].send_keys("PzsqeQt9EKyPb8Uq")
#     elif state == "xx":
#         con[0].send_keys("akbplus")
#         con[1].send_keys("aass1234")
#     else:
#         con[0].send_keys("root")
#         con[1].send_keys("ALeLh7PhYQE9GR8")

#     driver.find_element(By.CLASS_NAME, "btn.btn-primary.btn-block").click()

#     if state == "xx" and mode == "ctup":
#         input("等待輸入auth驗證碼")

#     menu = driver.find_elements(By.CLASS_NAME, 'treeview-item.menu-item.icon')
#     url_list = [n.get_attribute("href") for n in menu]

#     csrftoken_list = [n.get_attribute("content") for n in driver.find_elements(By.TAG_NAME, "meta") if n.get_attribute("name") == "csrf-token"]
#     csrftoken = csrftoken_list[0] if csrftoken_list else ""

#     stationwallet = f"https://{mode}.{domain}/zh-Hant/finance/station-wallet?member_username={test_account}&member_username_search_type=1"
#     if mode == "ctup":
#         if state == "eh":
#             stationwallet_trade = f"https://{mode}.{domain}/zh-Hant/finance/station-wallet-trade?member_username=tester02"
#         else:
#             stationwallet_trade = f"https://{mode}.{domain}/zh-Hant/finance/station-wallet-trade?member_username={test_account}"
#     agentinfo = f"https://{mode}.{domain}/zh-Hant/organization/agent?_token={csrftoken}&username_like=DFL&name_like=&mobile_like=&block_status%5B%5D=unblock&block_status%5B%5D=block&depth%5B%5D=2&per_page=10"

#     url_list.extend([stationwallet, stationwallet_trade, agentinfo])
#     url_list = list(set(url_list))

#     # tqdm 多行進度條
#     pbar = tqdm(total=len(url_list), position=position, desc=state, ncols=120)

#     for u in url_list:
#         try:
#             # 保留原 target 處理邏輯
#             if "/zh-Hant/" in u:
#                 target = u.split("/zh-Hant/")[1]
#             elif "undefined" in u:
#                 print("Page not found: ", u)
#                 continue
#             else:
#                 target = u
#             if "?" in target:
#                 if target not in ["finance/payment?type=deposit","finance/payment?type=withdraw"]:
#                     target = target.split("?")[0]
#             if target in outlist:
#                 continue

#             driver.get(u)
#             if driver.title == "Error":
#                 error_list.append(u)
#         except Exception as e:
#             error_list.append(u)
#         finally:
#             pbar.update(1)

#     pbar.close()

#     if error_list:
#         Bot_sendMessage((state, error_list))

#     driver.quit()
#     gc.collect()

# # ========== Main ==========
# MAX_WORKERS = 4
# with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
#     futures = []
#     for idx, (state, domain) in enumerate(URLDICT.items()):
#         futures.append(executor.submit(worker, state, domain, idx % MAX_WORKERS))
#     for f in as_completed(futures):
#         pass

# end_time = time.time()
# cost_time = (round(end_time - start_time, 2))
# transerTime = str(round(cost_time/60, 2))
# print(f"Cost Time: {str(transerTime)}")

from TG_sendMessage import Bot_sendMessage
Bot_sendMessage("123", "-5160904905")


