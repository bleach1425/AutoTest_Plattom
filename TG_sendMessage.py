import asyncio
from telegram import Bot

# 設定 Telegram Bot 的 Token 和你的 chat_id（將 chat_id 換成你自己 Telegram 帳戶的 chat_id）
TOKEN = '7406712805:AAGllF1VSQ_aMmDwy9ddKdiv8lqMgvu1th4'  # 替換成你的 Bot API Token
CHAT_ID = '-5036704819'  # 替換成你的 Telegram chat ID

def Bot_sendMessage(message, CHAT_ID=CHAT_ID):
    async def send_message(message):
        # 創建 Bot 物件
        bot = Bot(token=TOKEN)
        # 發送訊息到指定的 chat_id
        MAX_LEN = 4096
        MAX_LEN_CUT = int(len(message) / MAX_LEN)
        if MAX_LEN_CUT >= 1:
            for n in range(int(MAX_LEN_CUT+1)):
                if n > 10:
                    await bot.send_message(chat_id=CHAT_ID, text="一堆API噴錯請看LOG")
                elif n >= 1:
                    print([(MAX_LEN * n)+1, MAX_LEN * (n+1)])
                    message = message[(MAX_LEN * n): MAX_LEN * (n+1)]
                    message.strip()
                    await bot.send_message(chat_id=CHAT_ID, text=message)
                else:
                    await bot.send_message(chat_id=CHAT_ID, text=message[n : MAX_LEN])
        else:
            await bot.send_message(chat_id=CHAT_ID, text=message)
        

    async def main():
        # 這裡是你的程式邏輯，例如運行某些任務
        print("請Bot通知中...")

        # 這裡代表程式的執行完畢，當一切處理完畢後傳送訊息
        await send_message(message)

    # # 讓程式運行異步事件循環
    # if __name__ == "__main__":
    asyncio.run(main())