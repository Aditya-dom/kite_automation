# Kite Zerodha Trade Logger to Telegram

A simple Python script that monitors your Kite Zerodha trades and sends real-time notifications to your Telegram chat whenever you place a trade.

## Features

- 🔔 Real-time trade notifications
- 📊 Detailed trade information (Symbol, Type, Quantity, Price, etc.)
- ⚡ Lightweight and efficient using `python-telegram-bot` library
- 🔒 Secure configuration management
- 📱 Beautiful formatted Telegram messages with inline buttons
- 📈 Daily trading statistics (Advanced version)
- 🤖 Robust error handling and connection testing
- 💎 Two versions: Basic and Advanced
- 🛡️ No hardcoded credentials - all loaded from configuration
- 🔍 Built-in security scanning tools

## Quick Setup

### 1. Install Dependencies

```bash
cd /Users/arawn/Desktop/kite_telegram_logger
pip install -r requirements.txt
```

### 2. Setup Configuration

1. Copy the example configuration:
   ```bash
   cp config/config.example.json config/config.json
   ```

2. Edit `config/config.json` with your credentials:
   ```json
   {
       "kite": {
           "user_id": "your_user_id",
           "password": "your_password",
           "api_key": "your_api_key",
           "api_secret": "your_api_secret",
           "auth_secret": "your_auth_secret",
           "access_token": "your_access_token"
       },
       "telegram": {
           "bot_token": "your_bot_token",
           "chat_id": "your_chat_id"
       }
   }
   ```

### 3. Setup Kite Connect

1. Go to [Kite Connect](https://kite.trade/) and create an app
2. Note down your **API Key** and **API Secret**
3. Run the setup script:

```bash
python setup.py
```

This will:
- Open the Kite login page
- Help you generate the access token
- Update your config file

### 3. Setup Telegram Bot

1. **Create a Bot:**
   - Message [@BotFather](https://t.me/BotFather) on Telegram
   - Send `/newbot` and follow instructions
   - Save the **Bot Token**

2. **Get Your Chat ID:**
   - Message [@userinfobot](https://t.me/userinfobot)
   - Note your **Chat ID**

3. **Update Config:**
   - Open `config.json`
   - Add your Telegram bot token and chat ID

### 4. Run the Logger

**Basic Version:**
```bash
python trade_logger.py
```

**Advanced Version (with statistics and inline buttons):**
```bash
python advanced_trade_logger.py
```

## Configuration File (config.json)

```json
{
    "kite": {
        "api_key": "your_kite_api_key_here",
        "access_token": "your_access_token_here"
    },
    "telegram": {
        "bot_token": "your_telegram_bot_token_here",
        "chat_id": "your_telegram_chat_id_here"
    }
}
```

## Sample Telegram Message

```
🔔 Trade Alert - Kite Zerodha

📊 Symbol: RELIANCE
🔄 Type: BUY
📈 Quantity: 10
💰 Price: ₹2,450.50
📋 Order Type: MARKET
✅ Status: COMPLETE
🔢 Order ID: 123456789
⏰ Time: 2025-01-15 14:30:25

---
Happy Trading! 📈
```

## How It Works

1. **Monitoring**: The script checks your Kite orders every 5 seconds
2. **Detection**: When a new completed trade is found
3. **Notification**: A formatted message is sent to your Telegram chat using `python-telegram-bot`
4. **Statistics**: Advanced version tracks daily trading stats
5. **Logging**: All activities are logged for debugging

## Two Versions Available

### Basic Version (`trade_logger.py`)
- Simple trade notifications
- Clean, formatted messages
- Connection testing
- Error handling

### Advanced Version (`advanced_trade_logger.py`)
- All basic features plus:
- Daily trading statistics
- Inline keyboard buttons
- Trading summaries
- Enhanced message formatting
- Session tracking

## Customization

### Change Check Interval

Edit the `run()` method call in `trade_logger.py`:

```python
logger.run(check_interval=10)  # Check every 10 seconds instead of 5
```

### Modify Message Format

Edit the `format_trade_message()` method to customize the Telegram message format.

## Security

### 🔒 Credential Protection
- All credentials are stored in `config/config.json` (ignored by git)
- No hardcoded credentials in source code
- Use `config/config.example.json` as a template
- Run security check: `python scripts/security_check.py`

### 🛡️ Security Features
- Comprehensive `.gitignore` patterns
- Configuration validation
- Error handling for missing credentials
- Security documentation in `docs/SECURITY.md`

## Security Notes

- Keep your `config.json` file secure and never share it
- The access token expires daily - you may need to regenerate it
- Consider using environment variables for sensitive data in production

## Troubleshooting

### Common Issues:

1. **"Access token expired"**
   - Run `python setup.py` again to generate a new token

2. **"Telegram bot not responding"**
   - Check your bot token and chat ID
   - Make sure you've started a chat with your bot

3. **"No orders found"**
   - Ensure you're connected to the correct Kite account
   - Check if your API app has the required permissions

### Debug Mode

Add logging to see what's happening:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Support

- For Kite API issues: [Kite Connect Documentation](https://kite.trade/docs/connect/v3/)
- For Telegram Bot issues: [Telegram Bot API](https://core.telegram.org/bots/api)

## License

This project is for educational purposes. Use at your own risk and ensure compliance with Zerodha's terms of service.

---

**Happy Trading!** 📈🚀
