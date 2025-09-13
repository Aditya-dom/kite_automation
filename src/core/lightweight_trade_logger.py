#!/usr/bin/env python3
"""
Lightweight Kite Trade Logger - Minimal and Reliable
Ultra-simple version with maximum reliability and no duplicates
"""

import time
import requests
from datetime import datetime, timedelta
from kiteconnect import KiteConnect
import json
import logging
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LightweightKiteLogger:
    def __init__(self, config_file='config.json'):
        """Initialize lightweight logger"""
        self.config = self.load_config(config_file)
        self.kite = None
        self.processed_orders = set()  # Track processed orders
        self.session_start = datetime.now()
        self.trade_count = 0
        self.setup_kite()
    
    def load_config(self, config_file):
        """Load configuration"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Config error: {e}")
            return {}
    
    def setup_kite(self):
        """Setup Kite Connect"""
        try:
            self.kite = KiteConnect(api_key=self.config['kite']['api_key'])
            self.kite.set_access_token(self.config['kite']['access_token'])
            logger.info("✅ Kite API connected")
        except Exception as e:
            logger.error(f"Kite setup error: {e}")
    
    def send_telegram_message(self, message, max_retries=3):
        """Send message using simple requests with retry"""
        url = f"https://api.telegram.org/bot{self.config['telegram']['bot_token']}/sendMessage"
        
        for attempt in range(max_retries):
            try:
                response = requests.post(
                    url,
                    data={
                        'chat_id': self.config['telegram']['chat_id'],
                        'text': message,
                        'parse_mode': 'HTML'
                    },
                    timeout=15  # 15 second timeout
                )
                
                if response.status_code == 200:
                    logger.info("✅ Message sent successfully")
                    return True
                elif response.status_code == 429:  # Rate limited
                    retry_after = int(response.headers.get('Retry-After', 60))
                    logger.warning(f"Rate limited. Waiting {retry_after}s...")
                    time.sleep(retry_after)
                    continue
                else:
                    logger.warning(f"HTTP {response.status_code}: {response.text}")
                    
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout (attempt {attempt + 1}/{max_retries})")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    
            except Exception as e:
                logger.error(f"Send error: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
        
        logger.error("❌ Failed to send after all retries")
        return False
    
    def generate_order_id(self, order):
        """Generate unique ID for order"""
        data = f"{order.get('order_id')}-{order.get('status')}-{order.get('tradingsymbol')}"
        return hashlib.md5(data.encode()).hexdigest()[:12]
    
    def format_simple_message(self, order):
        """Format simple, clean message"""
        try:
            symbol = order.get('tradingsymbol', 'N/A')
            transaction_type = order.get('transaction_type', 'N/A')
            quantity = order.get('quantity', 0)
            price = order.get('price', 0) or order.get('average_price', 0)
            
            # Simple emoji
            emoji = "🟢" if transaction_type == "BUY" else "🔴"
            
            # Calculate total
            total = float(quantity) * float(price) if price else 0
            
            # Increment trade count
            self.trade_count += 1
            
            message = f"""{emoji} <b>{transaction_type}</b> - <code>{symbol}</code>

📊 <b>Qty:</b> {quantity:,} | <b>Price:</b> ₹{price:,.2f}
💰 <b>Total:</b> ₹{total:,.2f}
🕐 <b>Time:</b> {datetime.now().strftime('%H:%M:%S')}

Today: {self.trade_count} trades | Happy Trading! 📈"""
            
            return message.strip()
            
        except Exception as e:
            logger.error(f"Format error: {e}")
            return f"Trade Alert: {order.get('tradingsymbol', 'N/A')} - {order.get('transaction_type', 'N/A')}"
    
    def check_trades(self):
        """Check for new completed trades"""
        try:
            orders = self.kite.orders()
            
            for order in orders:
                order_unique_id = self.generate_order_id(order)
                status = order.get('status', '').upper()
                
                # Only process completed orders we haven't seen
                if (status in ['COMPLETE', 'EXECUTED'] and 
                    order_unique_id not in self.processed_orders):
                    
                    # Format and send message
                    message = self.format_simple_message(order)
                    success = self.send_telegram_message(message)
                    
                    if success:
                        self.processed_orders.add(order_unique_id)
                        logger.info(f"✅ Logged: {order.get('tradingsymbol')} - {order.get('transaction_type')}")
                    else:
                        logger.warning(f"❌ Failed: {order.get('order_id')}")
            
            # Keep memory clean (last 50 orders only)
            if len(self.processed_orders) > 50:
                self.processed_orders = set(list(self.processed_orders)[-25:])
                
        except Exception as e:
            logger.error(f"Check trades error: {e}")
    
    def run(self, check_interval=15):  # Slower check to reduce load
        """Run lightweight monitoring"""
        logger.info("🚀 Starting Lightweight Kite Logger...")
        
        # Test message
        test_msg = f"""🧪 <b>Lightweight Logger Started</b>

⏰ <b>Time:</b> {datetime.now().strftime('%H:%M:%S')}
🔄 <b>Check every:</b> {check_interval}s
🎯 <b>Mode:</b> Lightweight & Reliable

Ready to monitor trades! 📈"""
        
        if self.send_telegram_message(test_msg):
            logger.info(f"✅ Monitoring active. Check interval: {check_interval}s")
        else:
            logger.error("❌ Failed to send test message. Check config.")
            return
        
        try:
            while True:
                self.check_trades()
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("Logger stopped by user")
            
            # Send final message
            runtime = datetime.now() - self.session_start
            final_msg = f"""🛑 <b>Logger Stopped</b>

📊 <b>Session:</b> {int(runtime.total_seconds()/60)}m
📈 <b>Trades:</b> {self.trade_count}
👋 <b>Thanks for using Lightweight Logger!</b>"""
            
            self.send_telegram_message(final_msg)

def main():
    """Main function"""
    try:
        logger_instance = LightweightKiteLogger()
        logger_instance.run()
    except KeyboardInterrupt:
        logger.info("Application stopped")
    except Exception as e:
        logger.error(f"Application error: {e}")

if __name__ == "__main__":
    main()
