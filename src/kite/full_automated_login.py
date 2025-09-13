#!/usr/bin/env python3
"""
Full Automated Kite Login Process
Complete automation: TOTP → Login → OTP → Capture → Extract Token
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
import re

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FullAutomatedKiteLogin:
    def __init__(self, config_path="../../config/config.json"):
        """Initialize full automated Kite login"""
        self.config = self.load_config(config_path)
        # Your credentials
        self.USER_ID = self.config['kite']['user_id']
        self.PASSWORD = self.config['kite']['password']
        self.API_KEY = self.config['kite']['api_key']
        self.API_SECRET = self.config['kite']['api_secret']
        self.AUTH_SECRET = self.config['kite']['auth_secret']
        
        self.driver = None
        self.kite = None
        self.totp_obj = None
        
        # Initialize components
        self.setup_kite()
        self.setup_totp()
    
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
        try:
            self.kite = KiteConnect(api_key=self.API_KEY)
            logger.info("✅ Step 0: KiteConnect initialized")
        except Exception as e:
            logger.error(f"❌ KiteConnect setup failed: {e}")
    
    def setup_totp(self):
        """Step 1: Create TOTP object"""
        try:
            logger.info("🔐 Step 1: Creating TOTP object...")
            self.totp_obj = pyotp.TOTP(self.AUTH_SECRET)
            logger.info(f"✅ Step 1: TOTP object created with secret: {self.AUTH_SECRET}")
            return True
        except Exception as e:
            logger.error(f"❌ Step 1 Failed: TOTP object creation error: {e}")
            return False
    
    def get_current_otp(self):
        """Step 2: Get current OTP from Google Authenticator"""
        try:
            logger.info("🔑 Step 2: Getting current OTP from Google Authenticator...")
            current_otp = self.totp_obj.now()
            logger.info(f"✅ Step 2: Current OTP generated: {current_otp}")
            
            # Show remaining validity time
            remaining_time = 30 - (int(time.time()) % 30)
            logger.info(f"⏰ OTP expires in: {remaining_time} seconds")
            
            return current_otp
        except Exception as e:
            logger.error(f"❌ Step 2 Failed: OTP generation error: {e}")
            return None
    
    def setup_webdriver(self, show_browser=False):
        """Setup Chrome WebDriver"""
        try:
            logger.info("🌐 Setting up Chrome WebDriver...")
            
            chrome_options = Options()
            if not show_browser:
                chrome_options.add_argument("--headless")
            
            # Optimize for automation
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            
            # Setup service
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Remove automation indicators
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("✅ Chrome WebDriver setup completed")
            return True
            
        except Exception as e:
            logger.error(f"❌ WebDriver setup failed: {e}")
            return False
    
    def open_login_page(self):
        """Step 3: Open Kite login page"""
        try:
            logger.info("🌐 Step 3: Opening Kite login page...")
            
            # Get login URL from KiteConnect
            login_url = self.kite.login_url()
            logger.info(f"🔗 Login URL: {login_url}")
            
            # Navigate to login page
            self.driver.get(login_url)
            
            # Wait for page to load completely
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.NAME, "user_id"))
            )
            
            logger.info("✅ Step 3: Login page opened successfully")
            logger.info(f"📍 Current URL: {self.driver.current_url}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Step 3 Failed: Error opening login page: {e}")
            return False
    
    def enter_user_id(self):
        """Step 4: Enter User ID"""
        try:
            logger.info("👤 Step 4: Entering User ID...")
            
            # Find user ID field
            user_id_field = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.NAME, "user_id"))
            )
            
            # Clear and enter user ID
            user_id_field.clear()
            user_id_field.send_keys(self.USER_ID)
            
            logger.info(f"✅ Step 4: User ID entered: {self.USER_ID}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Step 4 Failed: Error entering user ID: {e}")
            return False
    
    def enter_password(self):
        """Step 5: Enter Password"""
        try:
            logger.info("🔒 Step 5: Entering Password...")
            
            # Find password field
            password_field = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.NAME, "password"))
            )
            
            # Clear and enter password
            password_field.clear()
            password_field.send_keys(self.PASSWORD)
            
            logger.info("✅ Step 5: Password entered successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Step 5 Failed: Error entering password: {e}")
            return False
    
    def submit_login_form(self):
        """Submit login form and wait for OTP page"""
        try:
            logger.info("📝 Submitting login form...")
            
            # Find and click login button
            login_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
            )
            login_button.click()
            
            # Wait for OTP page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.NAME, "totp"))
            )
            
            logger.info("✅ Login form submitted, OTP page loaded")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error submitting login form: {e}")
            return False
    
    def enter_otp_from_google_auth(self):
        """Step 6: Enter OTP from Google Authenticator"""
        try:
            logger.info("🔐 Step 6: Entering OTP from Google Authenticator...")
            
            # Generate fresh OTP (in case previous one expired during login)
            current_otp = self.get_current_otp()
            if not current_otp:
                logger.error("❌ Step 6 Failed: Could not generate OTP")
                return False
            
            # Find OTP field
            otp_field = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.NAME, "totp"))
            )
            
            # Clear and enter OTP
            otp_field.clear()
            otp_field.send_keys(current_otp)
            
            logger.info(f"✅ Step 6: OTP from Google Auth entered: {current_otp}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Step 6 Failed: Error entering OTP: {e}")
            return False
    
    def submit_otp_and_wait_redirect(self):
        """Submit OTP and wait for redirect"""
        try:
            logger.info("🚀 Submitting OTP form...")
            
            # Find and click continue button
            continue_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
            )
            continue_button.click()
            
            logger.info("✅ OTP form submitted, waiting for redirect...")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error submitting OTP form: {e}")
            return False
    
    def capture_redirect_url(self):
        """Step 7: Capture redirect URL"""
        try:
            logger.info("📍 Step 7: Capturing redirect URL...")
            
            # Wait for redirect with request_token or error
            WebDriverWait(self.driver, 20).until(
                lambda driver: "request_token" in driver.current_url or 
                               "error" in driver.current_url.lower() or
                               "invalid" in driver.current_url.lower()
            )
            
            # Get current URL after redirect
            redirect_url = self.driver.current_url
            logger.info(f"✅ Step 7: Redirect URL captured: {redirect_url}")
            
            # Check for errors in URL
            if "error" in redirect_url.lower() or "invalid" in redirect_url.lower():
                logger.error(f"❌ Step 7: Error detected in redirect URL: {redirect_url}")
                return None
            
            return redirect_url
            
        except Exception as e:
            logger.error(f"❌ Step 7 Failed: Error capturing redirect URL: {e}")
            return None
    
    def extract_request_token(self, redirect_url):
        """Step 8: Extract request_token from URL"""
        try:
            logger.info("🔍 Step 8: Extracting request_token from URL...")
            
            # Parse URL and extract query parameters
            parsed_url = urlparse(redirect_url)
            query_params = parse_qs(parsed_url.query)
            
            logger.info(f"🔍 URL components:")
            logger.info(f"   - Scheme: {parsed_url.scheme}")
            logger.info(f"   - Domain: {parsed_url.netloc}")
            logger.info(f"   - Path: {parsed_url.path}")
            logger.info(f"   - Query: {parsed_url.query}")
            
            # Extract request_token
            if 'request_token' in query_params:
                request_token = query_params['request_token'][0]
                logger.info(f"✅ Step 8: Request token extracted successfully!")
                logger.info(f"🔑 Request Token: {request_token}")
                return request_token
            else:
                # Try alternative extraction methods
                logger.warning("⚠️ request_token not found in query params, trying alternative methods...")
                
                # Method 2: Regex extraction
                token_match = re.search(r'request_token=([^&]+)', redirect_url)
                if token_match:
                    request_token = token_match.group(1)
                    logger.info(f"✅ Step 8: Request token extracted via regex!")
                    logger.info(f"🔑 Request Token: {request_token}")
                    return request_token
                
                # Method 3: Manual parsing
                if "request_token=" in redirect_url:
                    start_idx = redirect_url.find("request_token=") + len("request_token=")
                    end_idx = redirect_url.find("&", start_idx)
                    if end_idx == -1:
                        end_idx = len(redirect_url)
                    request_token = redirect_url[start_idx:end_idx]
                    logger.info(f"✅ Step 8: Request token extracted via manual parsing!")
                    logger.info(f"🔑 Request Token: {request_token}")
                    return request_token
                
                logger.error(f"❌ Step 8 Failed: Could not extract request_token from URL")
                logger.error(f"Available parameters: {list(query_params.keys())}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Step 8 Failed: Error extracting request_token: {e}")
            return None
    
    def generate_access_token(self, request_token):
        """Generate access token from request token"""
        try:
            logger.info("🔐 Generating access token...")
            
            data = self.kite.generate_session(request_token, api_secret=self.API_SECRET)
            access_token = data["access_token"]
            
            logger.info(f"✅ Access token generated successfully!")
            logger.info(f"🔑 Access Token: {access_token[:30]}...")
            return access_token
            
        except Exception as e:
            logger.error(f"❌ Access token generation failed: {e}")
            return None
    
    def update_config_file(self, access_token):
        """Update config.json with new credentials"""
        try:
            logger.info("📝 Updating config.json...")
            
            config = {
                "kite": {
                    "api_key": self.API_KEY,
                    "access_token": access_token
                },
                "telegram": {
                    "bot_token": self.config['telegram']['bot_token'],
                    "chat_id": "your_telegram_chat_id_here"
                }
            }
            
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
            profile = self.kite.profile()
            
            logger.info(f"✅ Access token is valid!")
            logger.info(f"👤 User: {profile.get('user_name', 'N/A')}")
            logger.info(f"🏢 Broker: {profile.get('broker', 'N/A')}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Access token test failed: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.driver:
                self.driver.quit()
                logger.info("✅ WebDriver cleaned up")
        except Exception as e:
            logger.warning(f"⚠️ Cleanup warning: {e}")
    
    def run_full_automation(self, show_browser=False, max_attempts=3):
        """Run the complete 8-step automation process"""
        
        print("🤖 FULL AUTOMATED KITE LOGIN PROCESS")
        print("=" * 50)
        print("📋 Process Steps:")
        print("1. Create TOTP object")
        print("2. Get current OTP")
        print("3. Open login page")
        print("4. Enter user ID")
        print("5. Enter password")
        print("6. Enter OTP from Google Auth")
        print("7. Capture redirect URL")
        print("8. Extract request_token")
        print("=" * 50)
        print()
        
        for attempt in range(max_attempts):
            try:
                logger.info(f"🚀 Starting automation attempt {attempt + 1}/{max_attempts}")
                
                # Step 1: Create TOTP object (already done in __init__)
                if not self.totp_obj:
                    logger.error("❌ TOTP object not initialized")
                    continue
                
                # Step 2: Get current OTP
                current_otp = self.get_current_otp()
                if not current_otp:
                    logger.error("❌ Failed to get OTP")
                    continue
                
                # Setup WebDriver
                if not self.setup_webdriver(show_browser=show_browser):
                    logger.error("❌ WebDriver setup failed")
                    continue
                
                # Step 3: Open login page
                if not self.open_login_page():
                    logger.error("❌ Failed to open login page")
                    continue
                
                # Step 4: Enter user ID
                if not self.enter_user_id():
                    logger.error("❌ Failed to enter user ID")
                    continue
                
                # Step 5: Enter password
                if not self.enter_password():
                    logger.error("❌ Failed to enter password")
                    continue
                
                # Submit login form
                if not self.submit_login_form():
                    logger.error("❌ Failed to submit login form")
                    continue
                
                # Step 6: Enter OTP from Google Auth
                if not self.enter_otp_from_google_auth():
                    logger.error("❌ Failed to enter OTP")
                    continue
                
                # Submit OTP form
                if not self.submit_otp_and_wait_redirect():
                    logger.error("❌ Failed to submit OTP")
                    continue
                
                # Step 7: Capture redirect URL
                redirect_url = self.capture_redirect_url()
                if not redirect_url:
                    logger.error("❌ Failed to capture redirect URL")
                    continue
                
                # Step 8: Extract request_token
                request_token = self.extract_request_token(redirect_url)
                if not request_token:
                    logger.error("❌ Failed to extract request_token")
                    continue
                
                # Generate access token
                access_token = self.generate_access_token(request_token)
                if not access_token:
                    logger.error("❌ Failed to generate access token")
                    continue
                
                # Test access token
                if not self.test_access_token(access_token):
                    logger.error("❌ Access token test failed")
                    continue
                
                # Update config file
                if not self.update_config_file(access_token):
                    logger.error("❌ Failed to update config file")
                    continue
                
                # Success!
                print("\n" + "=" * 50)
                print("🎉 FULL AUTOMATION COMPLETED SUCCESSFULLY!")
                print("=" * 50)
                print("✅ All 8 steps executed successfully")
                print(f"✅ Request Token: {request_token}")
                print(f"✅ Access Token: {access_token[:30]}...")
                print("✅ Config file updated")
                print("✅ Token tested and validated")
                print()
                print("🎯 Your trade logger is now ready to use!")
                print("▶️  Run: python lightweight_trade_logger.py")
                print("=" * 50)
                
                return True
                
            except Exception as e:
                logger.error(f"❌ Attempt {attempt + 1} failed: {e}")
                if attempt < max_attempts - 1:
                    logger.info("🔄 Retrying...")
                    time.sleep(5)
                
            finally:
                self.cleanup()
        
        print("\n" + "=" * 50)
        print("❌ AUTOMATION FAILED AFTER ALL ATTEMPTS")
        print("=" * 50)
        print("💡 Troubleshooting tips:")
        print("- Check internet connection")
        print("- Verify TOTP is working: python test_totp.py")
        print("- Try with visible browser: show_browser=True")
        print("- Check Chrome browser installation")
        print("=" * 50)
        
        return False

def main():
    """Main function"""
    # Ask user preference
    show_browser = input("Show browser during automation? (y/n, default=n): ").lower().strip()
    show_browser = (show_browser == 'y')
    
    if show_browser:
        print("👁️  Running with visible browser for debugging")
    else:
        print("🔄 Running in headless mode (browser hidden)")
    
    print("\n🤖 Starting Full Automated Kite Login Process...")
    
    # Create and run automation
    automation = FullAutomatedKiteLogin()
    success = automation.run_full_automation(show_browser=show_browser)
    
    if success:
        print("\n🎉 AUTOMATION SUCCESSFUL!")
        print("🎯 Next steps:")
        print("1. Add your Telegram chat_id to config.json")
        print("2. Run: python lightweight_trade_logger.py")
        print("3. Start trading and get notifications!")
    else:
        print("\n❌ AUTOMATION FAILED!")
        print("💡 Try running with visible browser to debug issues")

if __name__ == "__main__":
    main()
