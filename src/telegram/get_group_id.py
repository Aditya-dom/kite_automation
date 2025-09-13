#!/usr/bin/env python3
"""
Get Group Chat ID for Telegram Bot
This script helps you find the Chat ID of your Telegram group
"""

import asyncio
import json
from telegram import Bot

async def get_group_chat_id():
    """Get group chat ID by checking bot updates"""
    
    # Load config to get bot token
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        
        bot_token = config['telegram']['bot_token']
        bot = Bot(token=bot_token)
        
        print("🤖 Getting group chat ID...")
        print("=" * 50)
        
        # Get recent updates
        updates = await bot.get_updates()
        
        if not updates:
            print("❌ No recent messages found.")
            print("\n💡 To get your group chat ID:")
            print("1. Add your bot to the group")
            print("2. Send any message in the group (like 'Hello bot')")
            print("3. Run this script again")
            return
        
        print("📱 Found recent chats:")
        print("-" * 30)
        
        group_chats = []
        
        for update in updates:
            if update.message:
                chat = update.message.chat
                chat_type = chat.type
                chat_id = chat.id
                chat_title = getattr(chat, 'title', 'N/A')
                
                if chat_type in ['group', 'supergroup']:
                    group_chats.append({
                        'id': chat_id,
                        'title': chat_title,
                        'type': chat_type
                    })
                    print(f"🏢 Group: {chat_title}")
                    print(f"   Chat ID: {chat_id}")
                    print(f"   Type: {chat_type}")
                    print()
                
                elif chat_type == 'private':
                    user_name = f"{chat.first_name} {chat.last_name or ''}".strip()
                    print(f"👤 Private: {user_name}")
                    print(f"   Chat ID: {chat_id}")
                    print()
        
        if group_chats:
            print("✅ Group chat(s) found!")
            print("\n🎯 To use a group for trade alerts:")
            print("1. Copy the Chat ID of your desired group")
            print("2. Update config.json with that Chat ID")
            print("3. Run your trade logger")
            
            # Show config update example
            if len(group_chats) == 1:
                suggested_id = group_chats[0]['id']
                print(f"\n📝 Suggested config.json update:")
                print(f'   "chat_id": "{suggested_id}"')
        else:
            print("ℹ️  No groups found in recent messages.")
            print("Make sure your bot is added to the group and send a test message.")
            
    except FileNotFoundError:
        print("❌ config.json not found. Please run install.py first.")
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main function"""
    print("🔍 Telegram Group Chat ID Finder")
    print("=" * 40)
    
    try:
        asyncio.run(get_group_chat_id())
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
