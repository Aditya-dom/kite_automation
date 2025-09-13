#!/usr/bin/env python3
"""
Automated Installation Script for Kite Trade Logger
This script will set up everything you need to get started
"""

import os
import subprocess
import sys
import json
import webbrowser
from kiteconnect import KiteConnect

def print_header():
    """Print welcome header"""
    print("=" * 60)
    print("🚀 KITE TRADE LOGGER - AUTOMATED SETUP")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor} is not supported. Need Python 3.8+")
        return False

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing dependencies...")
    
    packages = [
        "kiteconnect>=4.0.0",
        "python-telegram-bot>=20.0",
        "asyncio"
    ]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
            return False
    
    print("✅ All dependencies installed successfully!")
    return True

def setup_kite_credentials():
    """Setup Kite Connect credentials"""
    print("\n📊 Setting up Kite Connect credentials...")
    print("\nYou'll need:")
    print("1. Kite Connect API Key")
    print("2. API Secret")
    print("3. Access to your Kite account")
    
    print("\nIf you don't have API credentials:")
    print("1. Go to https://kite.trade/")
    print("2. Login to your account")
    print("3. Go to 'Apps' section")
    print("4. Create a new app")
    print("5. Note down API Key and Secret")
    
    proceed = input("\nDo you have your API Key and Secret? (y/n): ").lower()
    if proceed != 'y':
        print("Please get your API credentials first and run this script again.")
        return None
    
    api_key = input("\n🔑 Enter your Kite API Key: ").strip()
    if not api_key:
        print("❌ API Key is required")
        return None
    
    api_secret = input("🔐 Enter your API Secret: ").strip()
    if not api_secret:
        print("❌ API Secret is required")
        return None
    
    # Generate access token
    try:
        print("\n🔄 Generating access token...")
        kite = KiteConnect(api_key=api_key)
        
        login_url = kite.login_url()
        print(f"\n🌐 Opening login URL: {login_url}")
        
        try:
            webbrowser.open(login_url)
            print("✅ Login page opened in browser")
        except:
            print("⚠️  Could not open browser. Please manually visit the URL above")
        
        print("\nAfter logging in, you'll be redirected to a URL with 'request_token' parameter")
        request_token = input("📋 Enter the request_token from the URL: ").strip()
        
        if not request_token:
            print("❌ Request token is required")
            return None
        
        # Generate session
        data = kite.generate_session(request_token, api_secret=api_secret)
        access_token = data["access_token"]
        
        print(f"✅ Access token generated successfully!")
        
        return {
            'api_key': api_key,
            'access_token': access_token
        }
        
    except Exception as e:
        print(f"❌ Error generating access token: {e}")
        return None

def setup_telegram_bot():
    """Setup Telegram bot"""
    print("\n🤖 Setting up Telegram Bot...")
    print("\nSteps to create a Telegram bot:")
    print("1. Open Telegram and search for @BotFather")
    print("2. Send /newbot command")
    print("3. Follow the instructions to create your bot")
    print("4. Copy the bot token")
    
    bot_token = input("\n🤖 Enter your Telegram Bot Token: ").strip()
    if not bot_token:
        print("❌ Bot token is required")
        return None
    
    print("\nTo get your Chat ID:")
    print("1. Search for @userinfobot on Telegram")
    print("2. Send any message to it")
    print("3. It will reply with your user info including Chat ID")
    
    chat_id = input("\n💬 Enter your Chat ID: ").strip()
    if not chat_id:
        print("❌ Chat ID is required")
        return None
    
    return {
        'bot_token': bot_token,
        'chat_id': chat_id
    }

def create_config_file(kite_creds, telegram_creds):
    """Create configuration file"""
    print("\n📝 Creating configuration file...")
    
    config = {
        "kite": kite_creds,
        "telegram": telegram_creds
    }
    
    try:
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=4)
        print("✅ Configuration file created: config.json")
        return True
    except Exception as e:
        print(f"❌ Error creating config file: {e}")
        return False

def test_setup():
    """Test the complete setup"""
    print("\n🧪 Testing setup...")
    
    try:
        from config_helper import ConfigHelper
        helper = ConfigHelper()
        success = helper.run_diagnostics()
        
        if success:
            print("\n🎉 Setup completed successfully!")
            return True
        else:
            print("\n⚠️  Setup completed but some tests failed")
            return False
            
    except ImportError:
        print("⚠️  Could not run diagnostics. Manual testing required.")
        return True

def show_next_steps():
    """Show next steps to user"""
    print("\n" + "=" * 60)
    print("🎯 SETUP COMPLETE! NEXT STEPS:")
    print("=" * 60)
    print()
    print("📋 Available Scripts:")
    print("├── 🔧 python config_helper.py      - Test your configuration")
    print("├── 📈 python trade_logger.py       - Basic trade logger")
    print("├── 🚀 python advanced_trade_logger.py - Advanced with stats")
    print("└── 📊 python portfolio_monitor.py  - Portfolio monitoring")
    print()
    print("🚀 Quick Start:")
    print("1. python config_helper.py  (Test everything works)")
    print("2. python trade_logger.py   (Start basic monitoring)")
    print()
    print("📚 Documentation:")
    print("• README.md - Detailed instructions")
    print("• VERSION_COMPARISON.md - Feature comparison")
    print()
    print("🎉 Happy Trading! 📈💫")
    print()

def main():
    """Main installation function"""
    print_header()
    
    # Check Python version
    if not check_python_version():
        return
    
    # Install dependencies
    if not install_dependencies():
        return
    
    # Setup Kite credentials
    kite_creds = setup_kite_credentials()
    if not kite_creds:
        return
    
    # Setup Telegram bot
    telegram_creds = setup_telegram_bot()
    if not telegram_creds:
        return
    
    # Create config file
    if not create_config_file(kite_creds, telegram_creds):
        return
    
    # Test setup
    test_setup()
    
    # Show next steps
    show_next_steps()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
