import json
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

def load_config(config_path="../../config/config.json"):
    """Load configuration from JSON file"""
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Config file not found: {config_path}")
        raise
    except json.JSONDecodeError:
        print("❌ Invalid JSON in config file")
        raise

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.message.chat
    await update.message.reply_text(f"Chat ID: {chat.id}")
    print(f"Chat ID: {chat.id}, Chat Type: {chat.type}, Title: {chat.title}")

def main():
    config = load_config()
    token = config['telegram']['bot_token']
    
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.run_polling()

if __name__ == "__main__":
    main()
