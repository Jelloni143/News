import os
import requests
from telegram import Update
from telegram.ext import Updater, CommandHandler, CallbackContext

# Environment variables से keys लेना (safe)
NEWS_API_KEY = os.environ.get("NEWS_API_KEY")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")

if not NEWS_API_KEY or not TELEGRAM_TOKEN:
    raise ValueError("ERROR: Missing NEWS_API_KEY or TELEGRAM_TOKEN in environment variables!")

# /start command
def start(update: Update, context: CallbackContext):
    update.message.reply_text(
        "Hi Axel! 🤖\nUse /news <category> to get top news.\nCategories: business, entertainment, general, health, science, sports, technology"
    )

# /news command
def news(update: Update, context: CallbackContext):
    if len(context.args) == 0:
        update.message.reply_text("Please provide a category. Example: /news sports")
        return

    category = context.args[0].lower()
    url = f"https://newsapi.org/v2/top-headlines?country=in&category={category}&apiKey={NEWS_API_KEY}"
    
    try:
        response = requests.get(url, timeout=10)  # timeout added for reliability
        data = response.json()

        if data.get("status") != "ok" or not data.get("articles"):
            update.message.reply_text(f"No news found for category '{category}'. 😢")
            return

        articles = data["articles"][:5]  # Top 5 news
        reply_text = f"Top {category} news:\n\n"
        for i, article in enumerate(articles, start=1):
            reply_text += f"{i}. {article['title']}\n{article['url']}\n\n"

        update.message.reply_text(reply_text)

    except requests.exceptions.RequestException:
        update.message.reply_text("Network error! Please try again later. 🌐")
    except Exception as e:
        update.message.reply_text(f"Unexpected error: {e}")

# Bot setup
def main():
    updater = Updater(token=TELEGRAM_TOKEN)
    dispatcher = updater.dispatcher

    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("news", news))

    print("Bot is running... 🤖")
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()