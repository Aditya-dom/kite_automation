#!/usr/bin/env python3
"""
Setup script for Kite Trade Logger
This script helps you generate the access token for Kite Connect
"""

from kiteconnect import KiteConnect
import json
import webbrowser
import sys

def setup_kite_access():
    """Setup Kite access token"""
    print("=== Kite Trade Logger Setup ===\n")
    
    # Get API key
    api_key = input("Enter your Kite API Key: ").strip()
    if not api_key:
        print("API Key is required!")
        return
    
    # Initialize KiteConnect
    kite = KiteConnect(api_key=api_key)
    
    # Get login URL
    login_url = kite.login_url()
    print(f"\n1. Opening login URL in browser...")
    print(f"Login URL: {login_url}")
    
    try:
        webbrowser.open(login_url)
    except:
        print("Could not open browser automatically. Please copy the URL above.")
    
    # Get request token
    print("\n2. After logging in, you'll be redirected to a URL.")
    print("3. Copy the 'request_token' parameter from that URL.")
    request_token = input("\nEnter the request_token: ").strip()
    
    if not request_token:
        print("Request token is required!")
        return
    
    try:
        # Generate access token
        data = kite.generate_session(request_token, api_secret=input("Enter your API Secret: ").strip())
        access_token = data["access_token"]
        
        print(f"\n✅ Success! Access token generated: {access_token}")
        
        # Update config file
        config = {
            "kite": {
                "api_key": api_key,
                "access_token": access_token
            },
            "telegram": {
                "bot_token": "your_telegram_bot_token_here",
                "chat_id": "your_telegram_chat_id_here"
            }
        }
        
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=4)
        
        print("\n✅ Config file updated successfully!")
        print("\nNext steps:")
        print("1. Create a Telegram bot using @BotFather")
        print("2. Get your chat ID by messaging @userinfobot")
        print("3. Update the config.json file with your Telegram details")
        print("4. Run: python trade_logger.py")
        
    except Exception as e:
        print(f"\n❌ Error generating access token: {e}")
        print("Please check your API key, secret, and request token.")

if __name__ == "__main__":
    setup_kite_access()
