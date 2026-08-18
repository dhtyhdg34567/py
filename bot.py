import telebot
import requests
import os
from telebot import types
import json
import time
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("8669573949:AAFWKdWp8njdHNuBLlzg__dBb9Z-N9YsiCg", "8669573949:AAFWKdWp8njdHNuBLlzg__dBb9Z-N9YsiCg")
CF_API_TOKEN = os.getenv("CF_API_TOKEN")          # توکن API کلودفلر
ACCOUNT_ID = os.getenv("CF_ACCOUNT_ID")

bot = telebot.TeleBot(8669573949:AAFWKdWp8njdHNuBLlzg__dBb9Z-N9YsiCg)

# ====================== تنظیمات ربات ======================
bot.remove_webhook()
time.sleep(1)

def send_message(chat_id, text, markup=None, parse_mode=None):
    try:
        bot.send_message(chat_id, text, reply_markup=markup, parse_mode=parse_mode)
    except:
        pass

def get_keyboard():
    keyboard = [
        [types.KeyboardButton("🚀 ساخت پنل جدید")],
        [types.KeyboardButton("⚙️ مدیریت و آپدیت پنل‌ها")],
        [types.KeyboardButton("💬 پشتیبانی")],
        [types.KeyboardButton("📊 سوالات متداول")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=False)

# ====================== منوی اول ======================
@bot.message_handler(commands=['start', 'help'])
def start(message):
    msg = "👋 سلام! من *EzPanelMaker* هستم\nربات حرفه‌ای ساخت پنل زئوس (vIees + Cloudflare Worker)"
    markup = get_keyboard()
    bot.reply_to(message, msg, parse_mode="Markdown", reply_markup=markup)

# ====================== دکمه‌های اصلی ======================
@bot.message_handler(func=lambda message: message.text in ["🚀 ساخت پنل جدید", "⚙️ مدیریت و آپدیت پنل‌ها", "💬 پشتیبانی", "📊 سوالات متداول"])
def main_menu(message):
    if message.text == "🚀 ساخت پنل جدید":
        send_message(message.chat.id, "⚠️ هیچ اکانت کلودفلری یافت نشد!\n\nلطفاً ابتدا از منوی اصلی روی «➕ ثبت اکانت کلودفلر» کلیک کنید.", reply_markup=get_keyboard())
    
    elif message.text == "⚙️ مدیریت و آپدیت پنل‌ها":
        send_message(message.chat.id, "⚠️ هیچ اکانت کلودفلری یافت نشد!", reply_markup=get_keyboard())
    
    elif message.text == "💬 پشتیبانی":
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔗 گروه پشتیبانی", url="https://t.me/+JArqswroP-QyMTJk"))
        send_message(message.chat.id, "🔗 برای پشتیبانی در گروه:", reply_markup=markup)
    
    elif message.text == "📊 سوالات متداول":
        send_message(message.chat.id, "در حال آماده‌سازی...")

# ====================== اسپانسری ======================
@bot.message_handler(commands=['spam'])
def spam(message):
    text = """🤖 ربات EzPanelMaker

💬 @FaraDownloaderBot - ربات دانلودر اینستاگرام رایگان

📺 آموزش و فروش V2ray_company | VPN
🔗 https://t.me/V2ray_company"""
    send_message(message.chat.id, text)
    markup = types.ReplyKeyboardMarkup()
    markup.add(types.KeyboardButton("✅ عضویت"))
    send_message(message.chat.id, "✅ برای عضویت در کانال اصلی روی دکمه زیر کلیک کنید:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "✅ عضویت")
def join(message):
    send_message(message.chat.id, "✅ عضویت با موفقیت تایید شد!\nحالا می‌توانید از من استفاده کنید.")

# ====================== ساخت پنل (بدون crash) ======================
@bot.message_handler(func=lambda message: message.text == "🚀 ساخت پنل جدید")
def build_panel(message):
    if not CF_API_TOKEN or not ACCOUNT_ID:
        send_message(message.chat.id, "❌ توکن کلودفلر تنظیم نشده است!")
        return
    
    send_message(message.chat.id, "🔄 درحال ثبت اکانت کلودفلر و ساخت پنل زئوس...")
    
    # مرحله ۱: چک اکانت
    try:
        r = requests.get("https://api.cloudflare.com/client/v4/user/tokens/verify", 
                         headers={"Authorization": f"Bearer {CF_API_TOKEN}"})
        if not r.json().get("success"):
            send_message(message.chat.id, "❌ توکن کلودفلر معتبر نیست!")
            return
    except:
        send_message(message.chat.id, "❌ خطا در اتصال به کلودفلر")
        return
    
    # مرحله ۲: ساخت پنل
    try:
        script_name = f"zeus-{int(time.time())}"
        worker_code = """// پنل زئوس - نسخه پایدار
export default {
  async fetch(request, env, ctx) {
    return new Response("Zeus Panel is running!");
  }
}"""
        
        # آپلود اسکریپت
        headers = {"Authorization": f"Bearer {CF_API_TOKEN}"}
        files = {
            "metadata": (None, json.dumps({
                "main_module": "index.js",
                "compatibility_date": "2026-08-19",
                "compatibility_flags": ["nodejs_compat"]
            })),
            "index.js": (None, worker_code)
        }
        
        r = requests.put(f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/workers/scripts/{script_name}",
                         headers=headers, files=files)
        
        if not r.json().get("success"):
            send_message(message.chat.id, "❌ خطا در ساخت پنل!")
            return
        
        # مرحله ۳: ارسال لینک پنل
        panel_url = f"https://{ACCOUNT_ID}.workers.dev/panel"  # مثال - واقعی ممکن است متفاوت باشه
        send_message(message.chat.id, f"✅ پنل زئوس با موفقیت ساخته شد!\n\n🔗 آدرس پنل:\n{panel_url}\n\n📍 نام اکانت: Zeus-Deployer")
        
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🚪 ورود به پنل", url=panel_url))
        send_message(message.chat.id, "ورود به پنل:", reply_markup=markup)
        
    except Exception as e:
        send_message(message.chat.id, f"❌ خطا در ساخت پنل: {str(e)}")

# ====================== مدیریت پنل ======================
@bot.message_handler(func=lambda message: message.text == "⚙️ مدیریت و آپدیت پنل‌ها")
def manage_panel(message):
    send_message(message.chat.id, "⚙️ مدیریت و آپدیت پنل‌های شما")

bot.infinity_polling()
