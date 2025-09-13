#!/usr/bin/env python3
"""
Complete Integrated Solution
Your working automation + Trade logging in one script
"""

import time
import urllib.parse
import requests
import pyotp
import json
import logging
import hashlib
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from kiteconnect import KiteConnect

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IntegratedKiteSystem:
    def __init__(self, config_path="../config/config.json"):
        """Initialize complete integrated system"""
        # Load credentials from config file
        self.config = self.load_config(config_path)
        
        # Kite credentials
        self.USER_ID = self.config['kite']['user_id']
        self.PASSWORD = self.config['kite']['password']
        self.API_KEY = self.config['kite']['api_key']
        self.API_SECRET = self.config['kite']['api_secret']
        self.AUTH_SECRET = self.config['kite']['auth_secret']
        
        # Telegram credentials
        self.TELEGRAM_TOKEN = self.config['telegram']['bot_token']
        self.TELEGRAM_CHAT_ID = self.config['telegram']['chat_id']
        
        self.driver = None
        self.kite = None
        self.processed_orders = set()
        self.trade_count = 0
        
        logger.info("🎯 Integrated Kite System Initialized")
    
    def load_config(self, config_path):
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                logger.info("✅ Configuration loaded successfully")
                return config
        except FileNotFoundError:
            logger.error(f"❌ Config file not found: {config_path}")
            raise
        except json.JSONDecodeError:
            logger.error("❌ Invalid JSON in config file")
            raise
        except KeyError as e:
            logger.error(f"❌ Missing required config key: {e}")
            raise
    
    def automated_token_generation(self):
        """Generate access token using your working method"""
        try:
            print("🤖 STEP 1: AUTOMATED TOKEN GENERATION")
            print("-" * 40)
            
            # Create TOTP
            totp = pyotp.TOTP(self.AUTH_SECRET)
            otp = totp.now()
            remaining = 30 - (int(time.time()) % 30)
            
            print(f"🔑 Generated OTP: {otp} (expires in {remaining}s)")
            
            # Setup Chrome
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=chrome_options
            )
            
            # Navigate and login
            login_url = f"https://kite.zerodha.com/connect/login?api_key={self.API_KEY}&v=3"
            print(f"🌐 Opening: {login_url}")
            
            self.driver.get(login_url)
            wait = WebDriverWait(self.driver, 15)
            
            # Enter credentials using your method
            print("📝 Entering User ID...")
            userid_box = wait.until(EC.presence_of_element_located((By.ID, "userid")))
            userid_box.send_keys(self.USER_ID)
            userid_box.send_keys(Keys.RETURN)
            
            print("🔒 Entering Password...")
            password_box = wait.until(EC.presence_of_element_located((By.ID, "password")))
            password_box.send_keys(self.PASSWORD)
            password_box.send_keys(Keys.RETURN)
            
            print("🔐 Entering OTP...")
            otp_box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "form.twofa-form input[type='number']")))
            otp_box.send_keys(otp)
            otp_box.send_keys(Keys.RETURN)
            
            time.sleep(5)
            
            # Extract token
            redirect_url = self.driver.current_url
            print(f"📍 Redirect URL: {redirect_url}")
            
            parsed = urllib.parse.urlparse(redirect_url)
            params = urllib.parse.parse_qs(parsed.query)
            request_token = params.get("request_token", [""])[0]
            
            if not request_token:
                print("❌ Failed to get request token")
                return None
            
            print(f"✅ Request Token: {request_token}")
            
            # Generate access token
            self.kite = KiteConnect(api_key=self.API_KEY)
            data_kite = self.kite.generate_session(request_token, api_secret=self.API_SECRET)
            access_token = data_kite["access_token"]
            
            print(f"✅ Access Token: {access_token[:30]}...")
            
            # Save config
            config = {
                "kite": {
                    "api_key": self.API_KEY,
                    "access_token": access_token
                },
                "telegram": {
                    "bot_token": self.TELEGRAM_TOKEN,
                    "chat_id": self.TELEGRAM_CHAT_ID
                }
            }
            
            with open('config.json', 'w') as f:
                json.dump(config, f, indent=4)
            
            print("✅ Config saved to config.json")
            
            return access_token
            
        except Exception as e:
            print(f"❌ Token generation failed: {e}")
            return None
            
        finally:
            if self.driver:
                self.driver.quit()
    
    def send_trade_notification(self, message):
        """Send trade notification to Telegram"""
        try:
            if self.TELEGRAM_CHAT_ID == "your_telegram_chat_id_here":
                print("⚠️ Update TELEGRAM_CHAT_ID to receive notifications")
                return False
            
            url = f"https://api.telegram.org/bot{self.TELEGRAM_TOKEN}/sendMessage"
            payload = {
                "chat_id": self.TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "HTML"
            }
            
            response = requests.post(url, data=payload, timeout=10)
            if response.status_code == 200:
                print("✅ Telegram notification sent")
                return True
            else:
                print(f"⚠️ Telegram error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Notification error: {e}")
            return False
    
    def format_trade_message(self, order):
        """Format trade message"""
        try:
            symbol = order.get('tradingsymbol', 'N/A')
            transaction_type = order.get('transaction_type', 'N/A')
            quantity = order.get('quantity', 0)
            price = order.get('price', 0) or order.get('average_price', 0)
            
            emoji = "🟢" if transaction_type == "BUY" else "🔴"
            total = float(quantity) * float(price) if price else 0
            current_time = datetime.now().strftime("%H:%M:%S")
            
            self.trade_count += 1
            
            message = f"""{emoji} <b>{transaction_type}</b> - <code>{symbol}</code>

📊 <b>Qty:</b> {quantity:,} | <b>Price:</b> ₹{price:,.2f}
💰 <b>Total:</b> ₹{total:,.2f}
🕐 <b>Time:</b> {current_time}

Today: {self.trade_count} trades | Happy Trading! 📈"""
            
            return message.strip()
            
        except Exception as e:
            print(f"❌ Message format error: {e}")
            return f"Trade Alert: {order.get('tradingsymbol', 'N/A')} - {order.get('transaction_type', 'N/A')}"
    
    def generate_order_id(self, order):
        """Generate unique ID for order"""
        data = f"{order.get('order_id')}-{order.get('status')}-{order.get('tradingsymbol')}"
        return hashlib.md5(data.encode()).hexdigest()[:12]
    
    def monitor_trades(self):
        """Monitor trades and send notifications"""
        try:
            orders = self.kite.orders()
            
            for order in orders:
                order_unique_id = self.generate_order_id(order)
                status = order.get('status', '').upper()
                
                if (status in ['COMPLETE', 'EXECUTED'] and 
                    order_unique_id not in self.processed_orders):
                    
                    message = self.format_trade_message(order)
                    success = self.send_trade_notification(message)
                    
                    if success:
                        self.processed_orders.add(order_unique_id)
                        print(f"✅ Logged: {order.get('tradingsymbol')} - {order.get('transaction_type')}")
                    else:
                        print(f"❌ Failed to notify: {order.get('order_id')}")
            
            # Keep memory clean
            if len(self.processed_orders) > 50:
                self.processed_orders = set(list(self.processed_orders)[-25:])
                
        except Exception as e:
            print(f"❌ Trade monitoring error: {e}")
    
    def run_integrated_system(self):
        """Run complete integrated system"""
        
        print("🎯 INTEGRATED KITE SYSTEM")
        print("="*50)
        print("🚀 Step 1: Auto-generate access token")
        print("📈 Step 2: Start trade monitoring")
        print("📱 Step 3: Send Telegram notifications")
        print("="*50)
        print()
        
        # Step 1: Generate access token
        access_token = self.automated_token_generation()
        if not access_token:
            print("❌ FAILED: Could not generate access token")
            return False
        
        print("\n" + "="*50)
        print("🎉 TOKEN GENERATION SUCCESSFUL!")
        print("="*50)
        print(f"✅ Access Token: {access_token[:30]}...")
        print("✅ Config saved")
        print()
        
        # Step 2: Start trade monitoring
        print("📈 STEP 2: STARTING TRADE MONITORING")
        print("-" * 40)
        
        if self.TELEGRAM_CHAT_ID == "your_telegram_chat_id_here":
            print("⚠️ IMPORTANT: Update TELEGRAM_CHAT_ID in the script to receive notifications")
            print("💡 Add your Telegram Chat ID and restart the script")
        
        # Send startup notification
        startup_msg = f"🚀 <b>Kite Trade Logger Started</b>\n\n⏰ Time: {datetime.now().strftime('%H:%M:%S')}\n📊 Ready to monitor trades!"
        self.send_trade_notification(startup_msg)
        
        print("✅ Trade monitoring active")
        print("💡 Press Ctrl+C to stop")
        print()
        
        try:
            while True:
                self.monitor_trades()
                time.sleep(15)  # Check every 15 seconds
                
        except KeyboardInterrupt:
            print("\n🛑 Trade monitoring stopped")
            
            # Send stop notification
            stop_msg = f"🛑 <b>Trade Logger Stopped</b>\n\nSession trades: {self.trade_count}\nThanks for using Integrated Kite System! 👋"
            self.send_trade_notification(stop_msg)
            
            return True

def main():
    """Main function"""
    print("🎯 Starting Integrated Kite System...")
    print("💡 Your working automation + Trade logging combined!")
    print()
    
    # Update instructions
    print("📋 BEFORE RUNNING:")
    print("1. Update TELEGRAM_CHAT_ID in the script")
    print("2. Make sure Chrome is installed")
    print("3. Ensure stable internet connection")
    print()
    
    proceed = input("Ready to start? (y/n): ").lower().strip()
    if proceed != 'y':
        print("👋 Setup cancelled")
        return
    
    system = IntegratedKiteSystem()
    success = system.run_integrated_system()
    
    if success:
        print("\n🎉 INTEGRATED SYSTEM COMPLETED!")
        print("\n📋 What happened:")
        print("✅ Access token generated automatically")
        print("✅ Trade monitoring was active")
        print("✅ Notifications sent to Telegram")
        print("\n💡 Run again anytime with: python integrated_kite_system.py")
    else:
        print("\n❌ SYSTEM FAILED!")
        print("💡 Check error messages above")

if __name__ == "__main__":
    main()
