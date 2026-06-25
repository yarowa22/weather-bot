import os
import time
import asyncio
import threading
import requests
import schedule
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Load environment variables
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
CITY = os.getenv("CITY", "London")
LAT = os.getenv("LATITUDE", "51.5074")
LON = os.getenv("LONGITUDE", "-0.1278")

# We will store active chat IDs in a set in memory for this simple example.
# In a real app, use a database.
active_chats = set()
app = None  # global Application instance

def get_current_weather():
    """Fetch current weather from OpenWeatherMap"""
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={LAT}&lon={LON}&appid={WEATHER_API_KEY}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        desc = data['weather'][0]['description']
        temp = data['main']['temp']
        return f"Weather in {CITY}: {desc.capitalize()}, {temp}°C"
    return "Could not fetch weather data at the moment."

def get_weather_forecast():
    """Fetch 5-day / 3-hour forecast to check for rain/significant changes"""
    url = f"https://api.openweathermap.org/data/2.5/forecast?lat={LAT}&lon={LON}&appid={WEATHER_API_KEY}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        # Look at the next 4 forecasts (approx 12 hours)
        for item in data['list'][:4]:
            weather_main = item['weather'][0]['main'].lower()
            if 'rain' in weather_main or 'snow' in weather_main or 'storm' in weather_main:
                time_str = item['dt_txt']
                desc = item['weather'][0]['description']
                return f"Alert: {desc.capitalize()} expected around {time_str}."
    return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    active_chats.add(chat_id)
    await update.message.reply_text(
        f"Hello! I will send you daily weather updates for {CITY} at 8:00 AM, and alert you if rain is expected.\n"
        f"You can also use /weather to get the current weather."
    )

async def weather(update: Update, context: ContextTypes.DEFAULT_TYPE):
    weather_info = get_current_weather()
    await update.message.reply_text(weather_info)

async def send_scheduled_message(text: str):
    """Helper to send a message to all active chats"""
    if app:
        for chat_id in active_chats:
            try:
                await app.bot.send_message(chat_id=chat_id, text=text)
            except Exception as e:
                print(f"Failed to send message to {chat_id}: {e}")

def daily_job():
    """Scheduled task for 8 AM daily update"""
    weather_info = get_current_weather()
    message = f"Good morning! Here is your daily update:\n{weather_info}"
    if app:
        asyncio.run_coroutine_threadsafe(send_scheduled_message(message), app.loop)

def check_changes_job():
    """Scheduled task to check for significant weather changes (runs periodically)"""
    alert = get_weather_forecast()
    if alert and app:
        # Avoid spamming alerts by implementing state, but for this simple version we just send it.
        asyncio.run_coroutine_threadsafe(send_scheduled_message(alert), app.loop)

def run_scheduler():
    """Run the scheduler in a separate thread"""
    schedule.every().day.at("08:00").do(daily_job)
    schedule.every(3).hours.do(check_changes_job)
    
    while True:
        schedule.run_pending()
        time.sleep(60)

def main():
    global app
    if not TELEGRAM_BOT_TOKEN or not WEATHER_API_KEY:
        print("Please set TELEGRAM_BOT_TOKEN and WEATHER_API_KEY in your .env file.")
        return

    # Initialize Telegram Bot Application
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("weather", weather))

    # Start the scheduler thread
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    import os
    if os.name == 'nt':
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    main()

