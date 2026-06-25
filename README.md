# Telegram Weather Bot

A Telegram bot that sends daily weather updates at 8:00 AM and alerts you when there are significant weather changes (e.g., rain expected).

## Setup Instructions

### 1. Get an OpenWeatherMap API Key
1. Go to [OpenWeatherMap](https://openweathermap.org/) and sign up for a free account.
2. Navigate to your account settings and generate an API key.

### 2. Get a Telegram Bot Token
1. Open Telegram and search for `@BotFather`.
2. Send the `/newbot` command and follow the instructions to create a new bot.
3. Once created, `@BotFather` will give you a token (e.g., `123456789:ABCdefGHIjklMNOpqrSTUvwxYZ`).

### 3. Configure the Project
1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```
2. Open `.env` and fill in your `TELEGRAM_BOT_TOKEN`, `WEATHER_API_KEY`, and the location details (`CITY`, `LATITUDE`, `LONGITUDE`).

### 4. Install Dependencies
Make sure you have Python installed. Then, create a virtual environment and install the required packages:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Run the Bot
```bash
python bot.py
```

### 6. Link to GitHub
To link this project to your existing GitHub repository, run these commands in the terminal (make sure to replace `YOUR_REPO_URL` with your actual repository URL):
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin YOUR_REPO_URL
git push -u origin main
```
### Test