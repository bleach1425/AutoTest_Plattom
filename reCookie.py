from seleniumwire import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from TG_sendMessage import Bot_sendMessage
import importlib
import config
from collections import Counter
import time
import re

importlib.reload(config)
URLDICT = config.URLDICT

driver = webdriver.Chrome()

for station, domain in URLDICT.items():
    print(f"State: {station}")
    driver.get(f"https://{domain}")
    #     except:
    #         print(f"{station}_{page} 有問題請確認")
    #         continue
    #     # 將攔截器設置到 driver 上
    #     driver.request_interceptor = request_interceptor
    #     # # 執行其他操作...
    #     Apicount = Counter(api_list)
    #     # 篩選出出現次數大於等於 2 的元素
    #     filtered = {key: value for key, value in Apicount.items() if value >= 2}
    #     if filtered:
    #         message = f"[{station}] " + page + ": " + str(filtered)
    #         Bot_sendMessage(message)
            # print(f"[{station}] " + page + ": " + str(filtered))
# End Test Message
print("Finish")
driver.quit()
