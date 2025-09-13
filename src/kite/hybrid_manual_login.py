#!/usr/bin/env python3
"""
Manual Zero Intervention - Hybrid Approach
Shows login URL and TOTP, you complete login, script extracts token automatically
"""

import time
import json
import pyotp
import logging
from kiteconnect import KiteConnect
import webbrowser
from urllib.parse import urlparse, parse_qs

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HybridManualLogin:
    def __init__(self, config_path="../../config/config.json"):
        """Initialize hybrid approach"""
        self.config = self.load_config(config_path)
        self.USER_ID = self.config['kite']['user_id']
        self.PASSWORD = self.config['kite']['password']
        self.API_KEY = self.config['kite']['api_key']
        self.API_SECRET = self.config['kite']['api_secret']
        self.AUTH_SECRET = self.config['kite']['auth_secret']
        
        self.kite = KiteConnect(api_key=self.API_KEY)
        self.totp = pyotp.TOTP(self.AUTH_SECRET)
        
        logger.info("🔄 Hybrid Manual Login Initialized")
    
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
    
    def run_hybrid_approach(self):
        """Hybrid approach: Manual login, automated token processing"""
        print("🔄 HYBRID MANUAL APPROACH")
        print("="*50)
        print("🎯 You do the login, script handles the rest!")
        print("📋 Process:")
        print("   1. Script shows login URL")
        print("   2. Script generates TOTP for you")
        print("   3. You login manually in browser")
        print("   4. You paste the redirect URL")
        print("   5. Script extracts token automatically")
        print("="*50)
        print()
        
        try:
            # Step 1: Get and display login URL
            login_url = self.kite.login_url()
            print("🌐 STEP 1: LOGIN URL")
            print("-" * 30)
            print(f"URL: {login_url}")
            print()
            
            # Try to open in browser
            try:
                webbrowser.open(login_url)
                print("✅ Login page opened in your default browser")
            except:
                print("⚠️  Could not open browser automatically")
                print("💡 Please copy the URL above and open it manually")
            
            print()
            
            # Step 2: Generate TOTP
            print("🔐 STEP 2: YOUR CREDENTIALS")
            print("-" * 30)
            print(f"User ID: {self.USER_ID}")
            print(f"Password: {self.PASSWORD}")
            print()
            
            # Generate and display current TOTP
            print("🔑 STEP 3: GOOGLE AUTHENTICATOR OTP")
            print("-" * 35)
            
            # Show live TOTP with countdown
            for i in range(3):  # Show 3 OTP cycles
                current_otp = self.totp.now()
                remaining = 30 - (int(time.time()) % 30)
                
                print(f"🔢 Current OTP: {current_otp} (expires in {remaining}s)")
                
                if i < 2:  # Don't wait after last iteration
                    print("⏳ Waiting for next OTP cycle...")
                    time.sleep(remaining + 1)
                    print()
            
            print()
            print("📋 STEP 4: MANUAL LOGIN PROCESS")
            print("-" * 35)
            print("1. Enter User ID:", self.USER_ID)
            print("2. Enter Password:", self.PASSWORD)
            print("3. Enter OTP from above")
            print("4. Complete login process")
            print("5. Copy the final redirect URL")
            print()
            
            # Step 3: Get redirect URL from user
            print("📍 STEP 5: PASTE REDIRECT URL")
            print("-" * 30)
            print("After successful login, you'll be redirected to a URL containing 'request_token'")
            print("Copy that ENTIRE URL and paste it below:")
            print()
            
            while True:
                redirect_url = input("🔗 Paste redirect URL here: ").strip()
                
                if not redirect_url:
                    print("❌ Please enter a URL")
                    continue
                
                if "request_token" not in redirect_url:
                    print("❌ URL doesn't contain 'request_token'. Please check the URL.")
                    print("💡 The URL should look like: https://...?request_token=abc123...")
                    continue
                
                break
            
            print()
            print("🔍 STEP 6: AUTOMATED TOKEN PROCESSING")
            print("-" * 40)
            
            # Step 4: Extract request token automatically
            request_token = self.extract_token_from_url(redirect_url)
            if not request_token:
                print("❌ Could not extract request token from URL")
                return False
            
            print(f"✅ Request Token extracted: {request_token}")
            
            # Step 5: Generate access token automatically
            access_token = self.generate_access_token(request_token)
            if not access_token:
                print("❌ Could not generate access token")
                return False
            
            print(f"✅ Access Token generated: {access_token[:30]}...")
            
            # Step 6: Test and save automatically
            if not self.save_and_test_token(access_token):
                print("❌ Could not save/test token")
                return False
            
            # Success!
            print("\n" + "="*50)
            print("🎉 HYBRID APPROACH COMPLETED!")
            print("="*50)
            print("✅ Manual login: Completed by you")
            print("✅ Token extraction: Automated")
            print("✅ Token generation: Automated") 
            print("✅ Config saved: Automated")
            print("✅ Token tested: Automated")
            print()
            print("🎯 READY TO USE!")
            print("▶️  Add Telegram Chat ID to config.json")
            print("▶️  Then: python lightweight_trade_logger.py")
            print("="*50)
            
            return True
            
        except KeyboardInterrupt:
            print("\n🛑 Process cancelled by user")
            return False
        except Exception as e:
            print(f"\n❌ Error in hybrid approach: {e}")
            return False
    
    def extract_token_from_url(self, url):
        """Extract request token from URL"""
        try:
            logger.info("🔍 Extracting request token...")
            
            # Method 1: URL parsing
            parsed_url = urlparse(url)
            query_params = parse_qs(parsed_url.query)
            
            if 'request_token' in query_params:
                token = query_params['request_token'][0]
                logger.info(f"✅ Token extracted: {token}")
                return token
            
            # Method 2: String search
            if "request_token=" in url:
                start = url.find("request_token=") + len("request_token=")
                end = url.find("&", start)
                if end == -1:
                    end = len(url)
                token = url[start:end]
                logger.info(f"✅ Token extracted (string method): {token}")
                return token
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Token extraction error: {e}")
            return None
    
    def generate_access_token(self, request_token):
        """Generate access token"""
        try:
            logger.info("🔐 Generating access token...")
            data = self.kite.generate_session(request_token, api_secret=self.API_SECRET)
            access_token = data["access_token"]
            logger.info(f"✅ Access token generated")
            return access_token
        except Exception as e:
            logger.error(f"❌ Access token generation failed: {e}")
            return None
    
    def save_and_test_token(self, access_token):
        """Save config and test token"""
        try:
            # Test token first
            logger.info("🧪 Testing access token...")
            self.kite.set_access_token(access_token)
            profile = self.kite.profile()
            print(f"✅ Token valid! User: {profile.get('user_name', 'N/A')}")
            
            # Save config
            logger.info("💾 Saving configuration...")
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
            
            print("✅ Config saved to config.json")
            return True
            
        except Exception as e:
            logger.error(f"❌ Save/test failed: {e}")
            return False

def main():
    """Main function"""
    print("🔄 Starting Hybrid Manual Approach...")
    print("💡 Perfect when browser automation fails!")
    print()
    
    hybrid = HybridManualLogin()
    success = hybrid.run_hybrid_approach()
    
    if success:
        print("\n🎉 SUCCESS! Hybrid approach completed!")
        print("\n📋 Next steps:")
        print("1. Add your Telegram Chat ID to config.json")
        print("2. Run: python lightweight_trade_logger.py")
        print("3. Start trading and get notifications!")
    else:
        print("\n❌ HYBRID APPROACH FAILED!")
        print("💡 Please check the error messages above")

if __name__ == "__main__":
    main()
