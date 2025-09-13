#!/usr/bin/env python3
"""
Configuration Helper for Kite Trade Logger
This script helps you validate and test your configuration
"""

import json
import asyncio
from telegram import Bot
from telegram.error import TelegramError
from kiteconnect import KiteConnect

class ConfigHelper:
    def __init__(self):
        self.config = None
        
    def load_config(self):
        """Load and validate configuration file"""
        try:
            with open('config.json', 'r') as f:
                self.config = json.load(f)
                print("✅ Config file loaded successfully")
                return True
        except FileNotFoundError:
            print("❌ Config file 'config.json' not found")
            return False
        except json.JSONDecodeError:
            print("❌ Invalid JSON format in config file")
            return False
    
    def validate_config_structure(self):
        """Validate config file structure"""
        if not self.config:
            return False
            
        required_keys = {
            'kite': ['api_key', 'access_token'],
            'telegram': ['bot_token', 'chat_id']
        }
        
        print("\n🔍 Validating configuration structure...")
        
        for section, keys in required_keys.items():
            if section not in self.config:
                print(f"❌ Missing section: {section}")
                return False
            
            for key in keys:
                if key not in self.config[section]:
                    print(f"❌ Missing key: {section}.{key}")
                    return False
                
                if not self.config[section][key] or 'your_' in str(self.config[section][key]):
                    print(f"❌ Please set value for: {section}.{key}")
                    return False
        
        print("✅ Configuration structure is valid")
        return True
    
    async def test_telegram_bot(self):
        """Test Telegram bot connection"""
        print("\n🤖 Testing Telegram bot connection...")
        
        try:
            bot = Bot(token=self.config['telegram']['bot_token'])
            
            # Test bot info
            bot_info = await bot.get_me()
            print(f"✅ Bot connected: @{bot_info.username}")
            print(f"   Bot ID: {bot_info.id}")
            print(f"   Bot Name: {bot_info.first_name}")
            
            # Test sending message
            test_message = "🧪 Test message from Kite Trade Logger setup"
            await bot.send_message(
                chat_id=self.config['telegram']['chat_id'],
                text=test_message
            )
            print("✅ Test message sent successfully")
            
            return True
            
        except TelegramError as e:
            print(f"❌ Telegram error: {e}")
            if "chat not found" in str(e).lower():
                print("💡 Tip: Make sure you've started a chat with your bot")
            return False
        except Exception as e:
            print(f"❌ Error testing Telegram: {e}")
            return False
    
    def test_kite_connection(self):
        """Test Kite Connect API connection"""
        print("\n📊 Testing Kite Connect API...")
        
        try:
            kite = KiteConnect(api_key=self.config['kite']['api_key'])
            kite.set_access_token(self.config['kite']['access_token'])
            
            # Test API connection
            profile = kite.profile()
            print(f"✅ Kite API connected")
            print(f"   User ID: {profile.get('user_id', 'N/A')}")
            print(f"   User Name: {profile.get('user_name', 'N/A')}")
            print(f"   Broker: {profile.get('broker', 'N/A')}")
            
            # Test orders access
            orders = kite.orders()
            print(f"✅ Orders access working ({len(orders)} orders found)")
            
            return True
            
        except Exception as e:
            print(f"❌ Kite API error: {e}")
            if "token" in str(e).lower():
                print("💡 Tip: Your access token may have expired. Run setup.py to get a new one")
            return False
    
    def run_diagnostics(self):
        """Run complete diagnostic tests"""
        print("🔧 Running Kite Trade Logger Diagnostics\n")
        print("=" * 50)
        
        # Load config
        if not self.load_config():
            return False
        
        # Validate structure
        if not self.validate_config_structure():
            return False
        
        # Test Kite API
        kite_ok = self.test_kite_connection()
        
        # Test Telegram
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            telegram_ok = loop.run_until_complete(self.test_telegram_bot())
            loop.close()
        except Exception as e:
            print(f"❌ Error testing Telegram: {e}")
            telegram_ok = False
        
        # Final report
        print("\n" + "=" * 50)
        print("📋 DIAGNOSTIC REPORT")
        print("=" * 50)
        print(f"Config File: {'✅ OK' if True else '❌ ERROR'}")
        print(f"Kite API: {'✅ OK' if kite_ok else '❌ ERROR'}")
        print(f"Telegram Bot: {'✅ OK' if telegram_ok else '❌ ERROR'}")
        
        if kite_ok and telegram_ok:
            print("\n🎉 All systems ready! You can now run the trade logger.")
            print("\nCommands to start:")
            print("• Basic version: python trade_logger.py")
            print("• Advanced version: python advanced_trade_logger.py")
        else:
            print("\n⚠️  Some issues found. Please fix them before running the logger.")
        
        return kite_ok and telegram_ok

def main():
    helper = ConfigHelper()
    helper.run_diagnostics()

if __name__ == "__main__":
    main()
