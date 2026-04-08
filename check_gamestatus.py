import requests, time, random
from bs4 import BeautifulSoup
from selenium import webdriver
from loguru import logger
import time
import sys
from functools import wraps
import config
import importlib

importlib.reload(config)
URLDICT = config.URLDICT

# 先移除預設的處理器（避免重複輸出）
logger.remove()

# 重新添加處理器，自定義格式
# {time:YYYY-MM-DD HH:mm:ss} 就是你要的漂亮格式
logger.add(
    sys.stderr, 
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> - <level>| {level} |</level> - <cyan>{name}:{function}:{line}</cyan> - {message}",
    colorize=True
)

def timing(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()  # 開始時間
        result = func(*args, **kwargs)
        end = time.perf_counter()    # 結束時間
        if int(end - start) >= 60:
            print(f"function {func.__name__} 執行耗時 {str(round(int(end - start)/60, 2))} min")
        else:
            print(f"function {func.__name__} 執行耗時 {str(int(end - start))} s")
        return result
    return wrapper

@timing
def main():
    # Param
    DEVICE_L = ["PC", "MOBILE"]

    # Set Logger
    logger.add("./Log/GameStaus.log", format="{time} - {level} - {message}", rotation="500 MB", level="ERROR", enqueue=True)

    # Login Api Payload
    payload = {
        "last_login_browser": "",
        "last_login_device": "desktop",
        "last_login_system": "",
        "user_identify": "tester03",
        "password": "tester03",
        "captcha": "",
        "isAppLogin": False
    }

    def unicode_text(text: str):
        unicodeText = text.encode('utf-8').decode('unicode_escape')
        return unicodeText

    def get_all_ids(data):
        """
        遞迴抓取 dict/list 裡面所有的 'id'
        """
        ids = []
        
        if isinstance(data, dict):
            # 如果自己有 'id'，先加入
            if 'id' in data:
                ids.append(data['id'])
            # 遞迴搜尋每個 value
            for v in data.values():
                ids.extend(get_all_ids(v))
                # break 是因為只要第一個
                break
        
        elif isinstance(data, list):
            for item in data:
                ids.extend(get_all_ids(item))
        
        return ids

    def compare_lists(list_a, list_b, key_index=0):
        """
        比對兩個 list 中指定欄位是否相同，若相同則執行 action。
        
        :param list_a: [(...), (...)] 第一個 list
        :param list_b: [(...), (...)] 第二個 list
        :param key_index: 要比對的欄位索引（預設比對第 0 欄）
        """
        # 將 B list 指定欄位建立成查詢字典，加速比對
        SAMELIST = []
        x_dict = {x[key_index]: x for x in list_b if len(x) > key_index}
        for a_item in list_a:
            if len(a_item) <= key_index:
                continue  # 跳過欄位不足的項
            key = a_item[key_index]
            if key in x_dict:
                b_item = x_dict[key]
                SAMELIST.append(b_item)
        return SAMELIST

    def transfer_(domain, header, masterId, targetId):
        transfer_api = f"https://api.{domain}/api/station-wallet/transfer?subDomain=www&lang=zh-Hant"
        payload = {
            "fromWallet": masterId,
            "toWallet": targetId,
            "amount": "1"
        }
        req = requests.post(transfer_api, headers=header, data=payload)
        req.status_code
        try:
            return (req.status_code, req.json())
        except:
            return (req.status_code, req.text)

    for site, domain in URLDICT.items():
        logger.info(f"Start Test {site}")
        # Get Token
        param = {"subDomain": "www", "lang": "zh-Hant"}
        r = requests.post(f"https://api.{domain}/api/login", data=payload, params=param)
        token = r.json()["result"]['token']

        # Generate Header
        header = {
            "authorization": "Bearer " + token
        }

        # Get Station
        param = {"subDomain": "www", "lang": "zh-Hant"}
        url = f"https://api.{domain}/api/station-wallet/get-list"
        r = requests.get(url, headers=header, params=param)
        data = r.json()

        # Params
        GAME_WALLET = []
        # Get DIY Lobby & SKIP LIST(維護中、即將上線，休館直接忽略)
        DIYLIST = []
        SKIPLIST = []

        for n in data:
            if data[n]["status"] == "normal":
                GAME_WALLET.append((n, data[n]["id"]))

        station = requests.get(f"https://api.{domain}/api/station", headers=header)
        gameTypeList = ['hots', 'live', 'keno', 'e-game', 'e-battle', 'sport']
        for gametype in gameTypeList:
            if gametype not in station.json()['result']:
                continue
            gameData = station.json()['result'][gametype]
            for data in gameData:
                if 'lobby_url' not in data or "current_mode" not in data or data['current_mode'] == None:
                    continue
                if data['lobby_url'] != "":
                    DIYLIST.append((data["provider"], data["lobby_url"]))
                if data['current_mode']['message'] != "上線中":
                    # print(data['provider'], data['current_mode']['message'])
                    SKIPLIST.append((data['provider'], data['current_mode']['message']))

        repeat_game = compare_lists(DIYLIST, GAME_WALLET)

        # Run Main Proces
        for game, wallet in GAME_WALLET:
            dict_b = {k: v for k, v in SKIPLIST}
            if game == "master":
                masterId = wallet
                continue
            elif game in dict_b:
                # 把 list_b 轉成 dict 方便直接查
                # print(f"SITE: {site}, GAME: {game}, MES: {dict_b[game]}")
                logger.info(f"SITE: {site}, GAME: {game}, MES: {dict_b[game]}")
                continue
            waitTime = random.randint(1, 3)

            # 處理轉點
            response = transfer_(domain, header, masterId, wallet)
            if response[0] != 200:
                logger.error(f"SITE: {site}, GAME: {game}, MES: {response}")
            else:
                logger.info(f"SITE: {site}, GAME: {game}, MES: Transfer OK")         

            # 處理進遊戲
            for device in DEVICE_L:
                ## 有自製大廳處理方式
                if any(re_game == game for re_game, re_wallet in repeat_game):
                    # 進自製大廳就暫定不管裝置類型，後續再判斷
                    param = {"subDomain": "www", "lang": "zh-Hant", "game_id": "", "category": "e-game"}
                    station_playV2 = requests.get(f"https://api.{domain}/api/station-play-v2/{wallet}", headers=header, params=param)
                    try:
                        id = get_all_ids(station_playV2.json())[0]
                    except:
                        logger.error(f"SITE: {site}, DEVICE: {device}, GAME: {game}, MES: {unicode_text(station_playV2.text)}")
                        continue

                    # 第一層
                    param = {"subDomain": "www", "lang": "zh-Hant", "game_id": f"{id}", "is_transfer": "0"}
                    if device == "MOBILE":
                        station_play = requests.get(f"https://api.{domain}/api/station-play/{wallet}", headers=header, params=param)
                    else:
                        station_play = requests.get(f"https://api.{domain}/api/station-play/{wallet}", headers=header, params=param)

                    try:
                        if game == "yz_slot" or device == "PC":
                            apirole = station_play.json()['result']
                        else:
                            apirole = station_play.json()['result'] + "?mobile=true"
                    except KeyError:
                        logger.error(f"SITE: {site}, DEVICE: {device}, GAME: {game}, MES: {unicode_text(station_play.text)}")
                        continue
                else:
                    ## 非自製大廳處理方式
                    ### 判斷裝置類型
                    param = {"mobile": "true", "platform": "zh-1"}
                    if device == "MOBILE":
                        station_play = requests.get(f"https://api.{domain}/api/station-play/{wallet}?mobile=true&platform=1", headers=header, params=param)
                    else:
                        station_play = requests.get(f"https://api.{domain}/api/station-play/{wallet}", headers=header)
                    try:
                        if game == "yz_slot" or device == "PC":
                            apirole = station_play.json()['result']
                        else:
                            apirole = station_play.json()['result'] + "?mobile=true"
                    except KeyError:
                        logger.error(f"SITE: {site}, DEVICE: {device}, GAME: {game}, MES: {unicode_text(station_play.text)}")
                        continue

                if game == "golden_poker" or game == "ob_slot":
                    """
                    容易訪問頻繁的遊戲管
                    """
                    time.sleep(5)
                else:
                    time.sleep(waitTime)
                
                # 處理HTML & 判斷有沒有回傳網址
                newa = requests.get(apirole)
                soup = BeautifulSoup(newa.text, "html.parser")

                ### 找所有 <section> 內的 <a>
                sections = soup.find_all("section")

                for sec in sections:
                    links = sec.find_all("a")
                    for link in links:
                        href = link.get("href")
                        ### 判斷 href 是空或無效
                        if not href or href in ("", "#", "javascript:void(0)"):
                            logger.info(f"SITE: {site}, DEVICE: {device}, GAME: {game}, MES: 無效 href:, HTML: {link}")
                        else:
                            logger.info(f"SITE: {site}, DEVICE: {device}, GAME: {game}, MES: OK")
            # time.sleep(waitTime)
        logger.info(f"END Test {site}")


if __name__ == "__main__":
    main()