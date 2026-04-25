import telebot
import subprocess
import os
import signal
from flask import Flask
from threading import Thread

# --- ⚙️ CONFIG ---
TOKEN = '8265056415:AAGS3qguLbEL26-vG_lfKqr00YCThz0vEJQ'
ADMIN_IDS = [8338131451, 6576245378]
bot = telebot.TeleBot(TOKEN)

# Running လုပ်နေတဲ့ Bot စာရင်းကို မှတ်ရန်
active_processes = {}

app = Flask('')
@app.route('/')
def home(): return "HOSTING SERVER IS ALIVE"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

@bot.message_handler(commands=['start'])
def start(message):
    if message.from_user.id in ADMIN_IDS:
        bot.reply_to(message, "🛠 **TITAN HOSTING SYSTEM READY**\n\nပို့ပေးလာတဲ့ .py သို့မဟုတ် .js ဖိုင်တွေကို Host လုပ်ပေးဖို့ အဆင်သင့်ပဲ သားကြီး!")

# ဖိုင်လက်ခံရရှိရင် Run ပေးမယ့်အပိုင်း
@bot.message_handler(content_types=['document'])
def handle_docs(message):
    if message.from_user.id not in ADMIN_IDS: return

    file_info = bot.get_file(message.document.file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    file_name = message.document.file_name

    with open(file_name, 'wb') as new_file:
        new_file.write(downloaded_file)

    bot.reply_to(message, f"📥 {file_name} ကို လက်ခံရရှိပါတယ်။\n🚀 Deploy စတင်နေပါပြီ...")

    try:
        # အရင် Run နေတာရှိရင် ပိတ်မယ်
        if file_name in active_processes:
            os.kill(active_processes[file_name].pid, signal.SIGTERM)

        # ဖိုင်အမျိုးအစားအလိုက် Run မယ်
        if file_name.endswith('.py'):
            process = subprocess.Popen(['python', file_name])
        elif file_name.endswith('.js'):
            process = subprocess.Popen(['node', file_name])
        else:
            bot.reply_to(message, "❌ .py ဒါမှမဟုတ် .js ဖိုင်ပဲ လက်ခံပါတယ်")
            return

        active_processes[file_name] = process
        bot.send_message(message.chat.id, f"✅ **{file_name}** is now ONLINE!")
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")

@bot.message_handler(commands=['status'])
def status(message):
    if message.from_user.id in ADMIN_IDS:
        msg = "📊 **Active Bots:**\n"
        for name, proc in active_processes.items():
            status = "🟢 Running" if proc.poll() is None else "🔴 Stopped"
            msg += f"• {name} - {status}\n"
        bot.reply_to(message, msg)

if __name__ == "__main__":
    Thread(target=run_web).start()
    bot.polling(none_stop=True)
      
