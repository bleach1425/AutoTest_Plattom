import requests
from requests.exceptions import RequestException, Timeout, ConnectionError, HTTPError
from loguru import logger
from TG_sendMessage import Bot_sendMessage
import importlib
import config
import sys

importlib.reload(config)
URLDICT = config.URLDICT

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

def make_request(method, url, **kwargs):
    """
    發送 HTTP 請求，並處理常見錯誤與回應結果。
    :param method: 'GET' 或 'POST' 等 HTTP 方法
    :param url: 目標 URL
    :param kwargs: requests 支援的參數，如 headers, json, data, timeout, params 等
    :return: dict 格式結果，如：
        {
            "success": True,
            "status_code": 200,
            "data": {...},
            "error": None,
        }
    """
    try:
        response = requests.request(method=method, url=url, **kwargs)

        # 狀態碼不是 200 系列
        if not response.ok:
            logger.warning(f"⚠️ 非預期的狀態碼: {response.status_code} - {response.text}")
            Warning_Message = {
                "site": url,
                "success": False,
                "status_code": response.status_code,
                "data": None,
                "error": f"HTTP {response.status_code}: {response.reason}"
            }
            Bot_sendMessage(Warning_Message)
            return Warning_Message
        
        # 嘗試解析 JSON 回應
        try:
            data = response.json()
        except ValueError:
            data = response.text  # 非 JSON 回應

        return {
            "success": True,
            "status_code": response.status_code,
            "data": data,
            "error": None
        }

    except Timeout:
        logger.error("⏰ 請求逾時")
        Error_Message = {
            "site": url,
            "success": False,
            "status_code": None,
            "data": None,
            "error": "Timeout"
        }
        Bot_sendMessage(Error_Message)
        return Error_Message

    except ConnectionError:
        logger.error("🌐 無法連線")
        Error_Message = {
            "site": url,
            "success": False,
            "status_code": None,
            "data": None,
            "error": "ConnectionError"
        }
        Bot_sendMessage(Error_Message)
        return Error_Message

    except TypeError:
        logger.error("🌐 無法連線，檢查是否IP被阻擋")

    except RequestException as e:
        logger.error(f"🔥 其他 requests 例外: {str(e)}")
        Error_Message =  {
            "site": url,
            "success": False,
            "status_code": None,
            "data": None,
            "error": str(e)
        }
        Bot_sendMessage(Error_Message)
        return Error_Message

    except Exception as e:
        logger.error(f"🔥 其他 requests 例外: {str(e)}")
        Error_Message =  {
            "site": url,
            "success": False,
            "status_code": None,
            "data": None,
            "error": str(e)
        }
        Bot_sendMessage(Error_Message)
        return Error_Message

def main():
    # 尋所有的站
    for state, domain in URLDICT.items():
        logger.info(f"開始檢查 {state} {domain}")
    
        # 變數
        api_login = f"https://api.{domain}/api/login?subDomain=www&lang=zh-Hant"
        api_member = f"https://api.{domain}/api/member?subDomain=www&lang=zh-Hant"
        payload = {
            "last_login_browser": "",
            "last_login_device": "desktop",
            "last_login_system": "",
            "user_identify": "tester03",
            "password": "tester03",
            "captcha": "",
            "isAppLogin": False
        }

        # 檢查登入API
        login_return = make_request("POST", api_login, data=payload)
        if not login_return["success"]:
            logger.error(f"登入 API 失敗: {login_return['error']}")
            return  # 或 continue，依需求決定

        # 確認 data 是否為 dict 且有 result/token
        data = login_return.get("data")
        if not isinstance(data, dict) or "result" not in data or "token" not in data["result"]:
            logger.error(f"登入回傳資料不完整: {data}")
            continue  # 或 continue

        token = data["result"]["token"]
        logger.info("登入API檢查完畢")
        
        # 合併token
        header = {
            "authorization": "Bearer "+ token
        }

        # 檢查API member 
        make_request("GET", api_member, headers=header)
        logger.info("Member API檢查完畢")
        logger.info("")

if __name__ == "__main__":
    main()
    print("Test End")