import requests
import time
import threading
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = "8714452903:AAG-TBRGb49yhgH8Q8K-A1FE6ECKz-EBwMg"

API_URL = f"https://api.telegram.org/bot{TOKEN}"

quran = []
running = False
index = 0
targets = set()

# تحميل القرآن
def load_quran():
    global quran
    url = "https://api.alquran.cloud/v1/quran/quran-uthmani"
    data = requests.get(url).json()

    for surah in data["data"]["surahs"]:
        for ayah in surah["ayahs"]:
            quran.append(ayah["text"])

    print(f"✔ Loaded {len(quran)} ayahs")

# إرسال رسالة
def send_message(chat_id, text):
    requests.post(f"{API_URL}/sendMessage", json={
        "chat_id": chat_id,
        "text": text
    })

# تشغيل الإرسال التلقائي
def sender_loop():
    global index

    while True:
        if running and quran:
            if index >= len(quran):
                index = 0

            ayah = quran[index]

            for chat_id in list(targets):
                try:
                    send_message(chat_id, ayah)
                except:
                    pass

            index += 1

        time.sleep(150)  # 2.5 دقيقة


# أوامر البوت
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("البوت يعمل ✅")

async def run(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global running
    running = True
    await update.message.reply_text("تم التشغيل ▶️")

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global running
    running = False
    await update.message.reply_text("تم الإيقاف ⛔")

async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    targets.add(chat_id)
    await update.message.reply_text("تمت الإضافة ✔")

async def setstart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global index
    try:
        index = int(context.args[0])
        await update.message.reply_text("تم تحديد البداية ✔")
    except:
        await update.message.reply_text("استخدم: /setstart رقم")

async def list_chats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("\n".join(map(str, targets)) or "فارغ")


# تشغيل البوت
def main():
    load_quran()

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("run", run))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("setstart", setstart))
    app.add_handler(CommandHandler("list", list_chats))

    # تشغيل الإرسال في Thread
    threading.Thread(target=sender_loop, daemon=True).start()

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()