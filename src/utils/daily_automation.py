#!/usr/bin/env python3
"""
Daily Automated Kite Token Refresh
Automatically refreshes Kite access token and starts trade logger
"""

import schedule
import time
import subprocess
import sys
import logging
from datetime import datetime
import json
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('kite_automation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DailyKiteAutomation:
    def __init__(self):
        self.trade_logger_process = None
        self.last_token_refresh = None
    
    def refresh_kite_token(self):
        """Refresh Kite access token"""
        try:
            logger.info("🔄 Starting daily token refresh...")
            
            # Stop existing trade logger if running
            self.stop_trade_logger()
            
            # Run automated login
            result = subprocess.run([
                sys.executable, 
                'auto_kite_login.py'
            ], capture_output=True, text=True, input='n\n')  # Headless mode
            
            if result.returncode == 0:
                logger.info("✅ Token refresh successful!")
                self.last_token_refresh = datetime.now()
                
                # Start trade logger after successful refresh
                self.start_trade_logger()
                return True
            else:
                logger.error(f"❌ Token refresh failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Token refresh error: {e}")
            return False
    
    def start_trade_logger(self):
        """Start the trade logger"""
        try:
            if self.trade_logger_process and self.trade_logger_process.poll() is None:
                logger.info("ℹ️ Trade logger already running")
                return
            
            logger.info("🚀 Starting trade logger...")
            self.trade_logger_process = subprocess.Popen([
                sys.executable, 
                'lightweight_trade_logger.py'
            ])
            
            logger.info("✅ Trade logger started!")
            
        except Exception as e:
            logger.error(f"❌ Failed to start trade logger: {e}")
    
    def stop_trade_logger(self):
        """Stop the trade logger"""
        try:
            if self.trade_logger_process and self.trade_logger_process.poll() is None:
                logger.info("🛑 Stopping trade logger...")
                self.trade_logger_process.terminate()
                self.trade_logger_process.wait(timeout=10)
                logger.info("✅ Trade logger stopped")
        except Exception as e:
            logger.warning(f"⚠️ Error stopping trade logger: {e}")
    
    def check_token_validity(self):
        """Check if current token is still valid"""
        try:
            from kiteconnect import KiteConnect
            
            with open('config.json', 'r') as f:
                config = json.load(f)
            
            kite = KiteConnect(api_key=config['kite']['api_key'])
            kite.set_access_token(config['kite']['access_token'])
            
            # Test API call
            kite.profile()
            logger.info("✅ Current token is valid")
            return True
            
        except Exception as e:
            logger.warning(f"⚠️ Token validation failed: {e}")
            return False
    
    def scheduled_refresh(self):
        """Scheduled token refresh job"""
        logger.info("⏰ Scheduled token refresh triggered")
        
        # Check if token is still valid
        if self.check_token_validity():
            logger.info("ℹ️ Token still valid, skipping refresh")
            
            # Ensure trade logger is running
            if not self.trade_logger_process or self.trade_logger_process.poll() is not None:
                logger.info("🔄 Restarting trade logger...")
                self.start_trade_logger()
            return
        
        # Refresh token
        success = self.refresh_kite_token()
        if not success:
            logger.error("❌ Scheduled token refresh failed!")
    
    def run_scheduler(self):
        """Run the daily scheduler"""
        logger.info("🤖 Daily Kite Automation started")
        
        # Schedule token refresh at 8:00 AM every day
        schedule.every().day.at("08:00").do(self.scheduled_refresh)
        
        # Schedule backup refresh at 2:00 PM (in case morning fails)
        schedule.every().day.at("14:00").do(self.scheduled_refresh)
        
        # Initial token refresh and start
        logger.info("🔄 Performing initial setup...")
        if not self.check_token_validity():
            self.refresh_kite_token()
        else:
            self.start_trade_logger()
        
        logger.info("⏰ Scheduler active. Token refresh scheduled for 8:00 AM and 2:00 PM daily")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
        except KeyboardInterrupt:
            logger.info("🛑 Scheduler stopped by user")
            self.stop_trade_logger()

def main():
    """Main function"""
    print("🤖 Daily Kite Automation Scheduler")
    print("=" * 40)
    print()
    print("This will:")
    print("• Refresh your Kite token automatically at 8:00 AM daily")
    print("• Keep your trade logger running 24/7")
    print("• Handle token expiry automatically")
    print("• Log all activities to 'kite_automation.log'")
    print()
    
    choice = input("Start daily automation? (y/n): ").lower().strip()
    
    if choice == 'y':
        automation = DailyKiteAutomation()
        automation.run_scheduler()
    else:
        print("👋 Automation cancelled")

if __name__ == "__main__":
    main()
