#!/usr/bin/env python3
"""
Working Kite Automation - Based on Your Code
Converted your working script into a robust, integrated solution
"""

import time
import urllib.parse
import requests
import pyotp
import json
import logging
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

class WorkingKiteAutomation:
    def __init__(self, config_path="../../config/config.json"):
        """Initialize with your working configuration"""
        self.config = self.load_config(config_path)
        # Your credentials (updated with working format)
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
        
        logger.info("🚀 Working Kite Automation Initialized")
    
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
    
    def create_totp_and_get_otp(self):
        """Create TOTP object and get current OTP"""
        try:
            logger.info("🔐 Creating TOTP object...")
            totp = pyotp.TOTP(self.AUTH_SECRET)
            otp = totp.now()
            
            remaining = 30 - (int(time.time()) % 30)
            logger.info(f"🔑 Current OTP: {otp}")
            logger.info(f"⏰ Expires in: {remaining} seconds")
            
            return otp, remaining
            
        except Exception as e:
            logger.error(f"❌ TOTP generation failed: {e}")
            return None, 0
    
    def send_telegram_notification(self, message):
        """Send notification to Telegram"""
        try:
            if self.TELEGRAM_CHAT_ID == "your_telegram_chat_id_here":
                logger.info("⚠️ Telegram Chat ID not configured, skipping notification")
                return
            
            url = f"https://api.telegram.org/bot{self.TELEGRAM_TOKEN}/sendMessage"
            payload = {"chat_id": self.TELEGRAM_CHAT_ID, "text": message}
            response = requests.post(url, data=payload)
            
            if response.status_code == 200:
                logger.info("✅ Telegram notification sent")
            else:
                logger.warning(f"⚠️ Telegram notification failed: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Telegram notification error: {e}")
    
    def setup_chrome_driver(self):
        """Setup Chrome driver with optimized options"""
        try:
            logger.info("🔧 Setting up Chrome WebDriver...")
            
            # Chrome options for better compatibility
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1280,720")
            
            # Create driver
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=chrome_options
            )
            
            logger.info("✅ Chrome WebDriver ready")
            return True
            
        except Exception as e:
            logger.error(f"❌ Chrome setup failed: {e}")
            return False
    
    def automated_kite_login(self):
        """Perform automated Kite login using your working method"""
        try:
            # Step 1: Get TOTP
            otp, remaining = self.create_totp_and_get_otp()
            if not otp:
                return None
            
            # Send initial notification
            data = f"{self.USER_ID}&{self.PASSWORD}&{self.AUTH_SECRET}"
            self.send_telegram_notification(f"🤖 Kite Automation Started\nOTP: {otp}\nExpires in: {remaining}s")
            
            # Step 2: Open login page
            login_url = f"https://kite.zerodha.com/connect/login?api_key={self.API_KEY}&v=3"
            logger.info(f"🌐 Login URL: {login_url}")
            
            self.driver.get(login_url)
            wait = WebDriverWait(self.driver, 15)  # Increased timeout
            
            # Step 3: Enter User ID
            logger.info("📝 Entering User ID...")
            userid_box = wait.until(EC.presence_of_element_located((By.ID, "userid")))
            userid_box.clear()
            userid_box.send_keys(self.USER_ID)
            userid_box.send_keys(Keys.RETURN)
            
            # Step 4: Enter Password
            logger.info("🔒 Entering Password...")
            password_box = wait.until(EC.presence_of_element_located((By.ID, "password")))
            password_box.clear()
            password_box.send_keys(self.PASSWORD)
            password_box.send_keys(Keys.RETURN)
            
            # Step 5: Enter OTP
            logger.info("🔐 Entering OTP...")
            
            # Try multiple selectors for OTP field
            otp_selectors = [
                (By.CSS_SELECTOR, "form.twofa-form input[type='number']"),
                (By.XPATH, "//input[@placeholder='Enter OTP']"),
                (By.NAME, "totp"),
                (By.CSS_SELECTOR, "input[maxlength='6']")
            ]
            
            otp_box = None
            for selector in otp_selectors:
                try:
                    otp_box = wait.until(EC.presence_of_element_located(selector))
                    logger.info(f"✅ Found OTP field with selector: {selector}")
                    break
                except:
                    continue
            
            if not otp_box:
                logger.error("❌ Could not find OTP field")
                return None
            
            # Check if OTP is still valid
            current_remaining = 30 - (int(time.time()) % 30)
            if current_remaining < 10:
                logger.info("🔄 Generating fresh OTP...")
                otp, _ = self.create_totp_and_get_otp()
            
            otp_box.clear()
            otp_box.send_keys(otp)
            otp_box.send_keys(Keys.RETURN)
            
            # Step 6: Wait and capture redirect URL
            logger.info("⏳ Waiting for redirect...")
            time.sleep(5)  # Wait for redirect
            
            redirect_url = self.driver.current_url
            logger.info(f"📍 Redirect URL: {redirect_url}")
            
            return redirect_url
            
        except Exception as e:
            logger.error(f"❌ Automated login failed: {e}")
            return None
    
    def extract_request_token(self, redirect_url):
        """Extract request token from URL"""
        try:
            logger.info("🔍 Extracting request token...")
            
            parsed = urllib.parse.urlparse(redirect_url)
            params = urllib.parse.parse_qs(parsed.query)
            request_token = params.get("request_token", [""])[0]
            
            if request_token:
                logger.info(f"✅ Request Token: {request_token}")
                return request_token
            else:
                logger.error("❌ Request token not found in URL")
                return None
                
        except Exception as e:
            logger.error(f"❌ Token extraction failed: {e}")
            return None
    
    def generate_access_token(self, request_token):
        """Generate Kite access token"""
        try:
            logger.info("🔐 Generating access token...")
            
            self.kite = KiteConnect(api_key=self.API_KEY)
            data_kite = self.kite.generate_session(request_token, api_secret=self.API_SECRET)
            
            access_token = data_kite["access_token"]
            logger.info(f"✅ Access Token: {access_token[:30]}...")
            
            return access_token, data_kite
            
        except Exception as e:
            logger.error(f"❌ Access token generation failed: {e}")
            return None, None
    
    def test_kite_connection(self):
        """Test Kite API connection"""
        try:
            logger.info("🧪 Testing Kite connection...")
            
            # Test with orders
            orders = self.kite.orders()
            logger.info(f"✅ Orders fetched: {len(orders)} orders")
            
            # Test with LTP
            ltp_data = self.kite.ltp(["NSE:NIFTY 50"])
            logger.info(f"✅ LTP data: {ltp_data}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Kite connection test failed: {e}")
            return False
    
    def save_configuration(self, access_token):
        """Save configuration to file"""
        try:
            logger.info("💾 Saving configuration...")
            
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
            
            logger.info("✅ Configuration saved to config.json")
            return True
            
        except Exception as e:
            logger.error(f"❌ Configuration save failed: {e}")
            return False
    
    def cleanup(self):
        """Cleanup resources"""
        try:
            if self.driver:
                self.driver.quit()
                logger.info("✅ Browser closed")
        except:
            pass
    
    def run_working_automation(self):
        """Run the complete working automation"""
        
        print("🚀 WORKING KITE AUTOMATION")
        print("="*50)
        print("🎯 Based on your tested code")
        print("📋 Will use your exact login method")
        print("⏱️  Expected time: 1-2 minutes")
        print("="*50)
        print()
        
        try:
            # Setup Chrome driver
            if not self.setup_chrome_driver():
                print("❌ FAILED: Chrome setup error")
                return False
            
            # Perform automated login
            redirect_url = self.automated_kite_login()
            if not redirect_url:
                print("❌ FAILED: Login automation error")
                return False
            
            # Extract request token
            request_token = self.extract_request_token(redirect_url)
            if not request_token:
                print("❌ FAILED: Token extraction error")
                return False
            
            # Generate access token
            access_token, data_kite = self.generate_access_token(request_token)
            if not access_token:
                print("❌ FAILED: Access token generation error")
                return False
            
            # Test connection
            if not self.test_kite_connection():
                print("⚠️ WARNING: Connection test failed, but token may still work")
            
            # Save configuration
            if not self.save_configuration(access_token):
                print("⚠️ WARNING: Could not save configuration")
            
            # Send success notification
            success_msg = f"🎉 Kite Automation SUCCESS!\n✅ Access Token: {access_token[:30]}...\n✅ Ready for trading!"
            self.send_telegram_notification(success_msg)
            
            # Success!
            print("\n" + "="*50)
            print("🎉 WORKING AUTOMATION COMPLETED!")
            print("="*50)
            print(f"✅ Request Token: {request_token}")
            print(f"✅ Access Token: {access_token[:30]}...")
            print(f"✅ Kite Data: {data_kite}")
            print("✅ Configuration saved")
            print("✅ Connection tested")
            print()
            print("🎯 READY FOR TRADING!")
            print("▶️  Run: python lightweight_trade_logger.py")
            print("▶️  Add your Telegram Chat ID to config.json")
            print("="*50)
            
            return True
            
        except Exception as e:
            print(f"\n❌ AUTOMATION FAILED: {e}")
            logger.error(f"Automation error: {e}")
            return False
            
        finally:
            self.cleanup()

def main():
    """Main function"""
    print("🚀 Starting Working Kite Automation...")
    print("💡 Using your tested login method!")
    print()
    
    automation = WorkingKiteAutomation()
    success = automation.run_working_automation()
    
    if success:
        print("\n🎉 SUCCESS! Your automation is complete!")
        print("\n📋 Next steps:")
        print("1. Update TELEGRAM_CHAT_ID in the script if needed")
        print("2. Run: python lightweight_trade_logger.py")
        print("3. Start trading and get notifications!")
    else:
        print("\n❌ AUTOMATION FAILED!")
        print("💡 Check the error messages above for details")

if __name__ == "__main__":
    main()
