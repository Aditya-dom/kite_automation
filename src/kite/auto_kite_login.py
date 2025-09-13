#!/usr/bin/env python3
"""
Automated Kite Connect Login and Token Generator
Automates the entire login process using Selenium and TOTP
"""

import time
import json
import pyotp
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from kiteconnect import KiteConnect
import logging
from urllib.parse import urlparse, parse_qs

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AutoKiteLogin:
    def __init__(self, config_path="../../config/config.json"):
        """Initialize automated Kite login"""
        self.config = self.load_config(config_path)
        self.credentials = {
            'USER_ID': self.config['kite']['user_id'],
            'PASSWORD': self.config['kite']['password'],
            'API_KEY': self.config['kite']['api_key'],
            'API_SECRET': self.config['kite']['api_secret'],
            'AUTH_SECRET': self.config['kite']['auth_secret']
        }
        self.driver = None
        self.kite = None
        self.setup_kite()
    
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
    
    def setup_kite(self):
        """Setup KiteConnect instance"""
        self.kite = KiteConnect(api_key=self.credentials['API_KEY'])
        logger.info("✅ KiteConnect initialized")
    
    def setup_webdriver(self, headless=False):
        """Setup Chrome WebDriver with optimal settings"""
        try:
            chrome_options = Options()
            
            if headless:
                chrome_options.add_argument("--headless")
            
            # Optimize Chrome for automation
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--disable-images")
            chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Disable automation indicators
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Setup service with webdriver manager
            service = Service(ChromeDriverManager().install())
            
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("✅ Chrome WebDriver initialized")
            return True
            
        except Exception as e:
            logger.error(f"❌ WebDriver setup failed: {e}")
            return False
    
    def generate_totp(self):
        """Generate TOTP code using the secret"""
        try:
            totp = pyotp.TOTP(self.credentials['AUTH_SECRET'])
            current_totp = totp.now()
            logger.info(f"🔐 Generated TOTP: {current_totp}")
            return current_totp
        except Exception as e:
            logger.error(f"❌ TOTP generation failed: {e}")
            return None
    
    def perform_login(self, max_attempts=3):
        """Perform automated login to Kite"""
        for attempt in range(max_attempts):
            try:
                logger.info(f"🔄 Login attempt {attempt + 1}/{max_attempts}")
                
                # Get login URL and navigate
                login_url = self.kite.login_url()
                logger.info("🌐 Navigating to Kite login page...")
                self.driver.get(login_url)
                
                # Wait for page to load
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, "user_id"))
                )
                
                # Enter User ID
                logger.info("📝 Entering User ID...")
                user_id_field = self.driver.find_element(By.NAME, "user_id")
                user_id_field.clear()
                user_id_field.send_keys(self.credentials['USER_ID'])
                
                # Enter Password
                logger.info("🔒 Entering Password...")
                password_field = self.driver.find_element(By.NAME, "password")
                password_field.clear()
                password_field.send_keys(self.credentials['PASSWORD'])
                
                # Click Login Button
                login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
                login_button.click()
                
                # Wait for TOTP page
                logger.info("⏳ Waiting for TOTP page...")
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, "totp"))
                )
                
                # Generate and enter TOTP
                logger.info("🔐 Generating and entering TOTP...")
                totp_code = self.generate_totp()
                if not totp_code:
                    continue
                
                totp_field = self.driver.find_element(By.NAME, "totp")
                totp_field.clear()
                totp_field.send_keys(totp_code)
                
                # Click Continue Button
                continue_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
                continue_button.click()
                
                # Wait for redirect and capture request token
                logger.info("⏳ Waiting for redirect...")
                WebDriverWait(self.driver, 15).until(
                    lambda driver: "request_token" in driver.current_url or "error" in driver.current_url.lower()
                )
                
                current_url = self.driver.current_url
                logger.info(f"📍 Current URL: {current_url}")
                
                # Check for errors
                if "error" in current_url.lower() or "invalid" in current_url.lower():
                    logger.warning(f"⚠️ Login error detected in URL: {current_url}")
                    if attempt < max_attempts - 1:
                        logger.info("🔄 Retrying login...")
                        time.sleep(3)
                        continue
                    else:
                        return None
                
                # Extract request token
                parsed_url = urlparse(current_url)
                query_params = parse_qs(parsed_url.query)
                
                if 'request_token' in query_params:
                    request_token = query_params['request_token'][0]
                    logger.info(f"✅ Request token captured: {request_token[:20]}...")
                    return request_token
                else:
                    logger.warning("⚠️ Request token not found in URL")
                    if attempt < max_attempts - 1:
                        time.sleep(3)
                        continue
                
            except Exception as e:
                logger.error(f"❌ Login attempt {attempt + 1} failed: {e}")
                if attempt < max_attempts - 1:
                    logger.info("🔄 Retrying...")
                    time.sleep(5)
                else:
                    logger.error("❌ All login attempts failed")
                    return None
        
        return None
    
    def generate_access_token(self, request_token):
        """Generate access token using request token"""
        try:
            logger.info("🔑 Generating access token...")
            data = self.kite.generate_session(
                request_token, 
                api_secret=self.credentials['API_SECRET']
            )
            
            access_token = data["access_token"]
            logger.info(f"✅ Access token generated: {access_token[:20]}...")
            return access_token
            
        except Exception as e:
            logger.error(f"❌ Access token generation failed: {e}")
            return None
    
    def update_config_file(self, access_token):
        """Update config.json with new access token"""
        try:
            # Load existing config
            try:
                with open('config.json', 'r') as f:
                    config = json.load(f)
            except FileNotFoundError:
                config = {
                    "kite": {},
                    "telegram": {
                        "bot_token": self.config['telegram']['bot_token'],
                        "chat_id": "your_telegram_chat_id_here"
                    }
                }
            
            # Update Kite credentials
            config["kite"]["api_key"] = self.credentials['API_KEY']
            config["kite"]["access_token"] = access_token
            
            # Save updated config
            with open('config.json', 'w') as f:
                json.dump(config, f, indent=4)
            
            logger.info("✅ Config file updated successfully!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Config file update failed: {e}")
            return False
    
    def test_access_token(self, access_token):
        """Test the generated access token"""
        try:
            logger.info("🧪 Testing access token...")
            self.kite.set_access_token(access_token)
            
            # Test API call
            profile = self.kite.profile()
            logger.info(f"✅ Access token valid! User: {profile.get('user_name', 'N/A')}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Access token test failed: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("✅ WebDriver closed")
            except:
                pass
    
    def run_automated_login(self, headless=True):
        """Run the complete automated login process"""
        try:
            logger.info("🚀 Starting automated Kite login process...")
            
            # Setup WebDriver
            if not self.setup_webdriver(headless=headless):
                return False
            
            # Perform login and get request token
            request_token = self.perform_login()
            if not request_token:
                logger.error("❌ Failed to get request token")
                return False
            
            # Generate access token
            access_token = self.generate_access_token(request_token)
            if not access_token:
                logger.error("❌ Failed to generate access token")
                return False
            
            # Test access token
            if not self.test_access_token(access_token):
                logger.error("❌ Generated access token is invalid")
                return False
            
            # Update config file
            if not self.update_config_file(access_token):
                logger.error("❌ Failed to update config file")
                return False
            
            logger.info("🎉 Automated login completed successfully!")
            logger.info("✅ Your trade logger is now ready to use!")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Automated login process failed: {e}")
            return False
        
        finally:
            self.cleanup()

def main():
    """Main function"""
    print("🤖 Automated Kite Connect Login")
    print("=" * 40)
    
    # Ask user preference for browser visibility
    show_browser = input("Show browser during login? (y/n, default=n): ").lower().strip()
    headless = show_browser != 'y'
    
    if headless:
        print("🔄 Running in headless mode (browser hidden)")
    else:
        print("👁️ Running with visible browser")
    
    # Create and run automated login
    auto_login = AutoKiteLogin()
    success = auto_login.run_automated_login(headless=headless)
    
    if success:
        print("\n🎉 SUCCESS! Your Kite access token has been automatically generated!")
        print("\n📋 Next steps:")
        print("1. Update your Telegram chat_id in config.json")
        print("2. Run: python lightweight_trade_logger.py")
        print("3. Start trading and get notifications!")
    else:
        print("\n❌ FAILED! Please check the logs above and try again.")
        print("\n💡 Tips:")
        print("- Ensure your credentials are correct")
        print("- Check your internet connection")
        print("- Try running with visible browser (y) to debug")

if __name__ == "__main__":
    main()
