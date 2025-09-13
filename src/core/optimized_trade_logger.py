#!/usr/bin/env python3
"""
Optimized Kite Zerodha Trade Logger to Telegram
Fixed version with proper connection handling and duplicate prevention
"""

import time
import asyncio
from datetime import datetime, timedelta
from kiteconnect import KiteConnect
import json
import logging
from telegram import Bot
from telegram.error import TelegramError, NetworkError, TimedOut
import httpx
from collections import defaultdict
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OptimizedKiteTelegramLogger:
    def __init__(self, config_file='config.json'):
        """Initialize with configuration"""
        self.config = self.load_config(config_file)
        self.kite = None
        self.bot = None
        self.processed_orders = set()  # Track processed orders to prevent duplicates
        self.failed_orders = {}  # Track failed orders with timestamps
        self.daily_stats = {
            'trades_count': 0,
            'buy_trades': 0,
            'sell_trades': 0,
            'total_value': 0.0,
            'start_time': datetime.now()
        }
        self.setup_kite()
        self.setup_telegram()
    
    def load_config(self, config_file):
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"Config file {config_file} not found. Please create it first.")
            return {}
    
    def setup_kite(self):
        """Setup Kite Connect instance"""
        try:
            self.kite = KiteConnect(api_key=self.config['kite']['api_key'])
            
            if 'access_token' in self.config['kite']:
                self.kite.set_access_token(self.config['kite']['access_token'])
            else:
                logger.error("Access token not found in config.")
                
        except Exception as e:
            logger.error(f"Error setting up Kite: {e}")
    
    def setup_telegram(self):
        """Setup Telegram Bot with optimized connection settings"""
        try:
            # Create httpx client with optimized settings
            httpx_client = httpx.AsyncClient(
                timeout=httpx.Timeout(
                    connect=10.0,  # Connection timeout
                    read=30.0,     # Read timeout
                    write=10.0,    # Write timeout
                    pool=30.0      # Pool timeout
                ),
                limits=httpx.Limits(
                    max_connections=5,      # Reduced connections
                    max_keepalive_connections=2,  # Keep fewer alive
                    keepalive_expiry=30.0   # Expire connections after 30s
                )
            )
            
            self.bot = Bot(
                token=self.config['telegram']['bot_token'],
                request=httpx_client
            )
            logger.info("Telegram bot initialized with optimized settings")
        except Exception as e:
            logger.error(f"Error setting up Telegram bot: {e}")
    
    async def send_telegram_message_with_retry(self, message, max_retries=2):
        """Send message to Telegram with retry logic and proper error handling"""
        for attempt in range(max_retries):
            try:
                await self.bot.send_message(
                    chat_id=self.config['telegram']['chat_id'],
                    text=message,
                    parse_mode='HTML'
                )
                logger.info("Message sent to Telegram successfully")
                return True
                
            except (TimedOut, NetworkError) as e:
                logger.warning(f"Network error (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                continue
                
            except TelegramError as e:
                if "flood control" in str(e).lower():
                    logger.warning("Rate limited by Telegram. Waiting 60 seconds...")
                    await asyncio.sleep(60)
                    continue
                else:
                    logger.error(f"Telegram error: {e}")
                    return False
                    
            except Exception as e:
                logger.error(f"Unexpected error sending message: {e}")
                return False
        
        logger.error("Failed to send message after all retries")
        return False
    
    def send_message_sync(self, message):
        """Synchronous wrapper for sending Telegram messages with proper cleanup"""
        try:
            # Create new event loop for this operation
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                result = loop.run_until_complete(self.send_telegram_message_with_retry(message))
                return result
            finally:
                # Properly close the loop and cleanup
                try:
                    # Cancel all pending tasks
                    pending = asyncio.all_tasks(loop)
                    if pending:
                        loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
                    
                    # Close the loop
                    loop.close()
                except Exception as e:
                    logger.debug(f"Loop cleanup warning: {e}")
                    
        except Exception as e:
            logger.error(f"Error in sync message send: {e}")
            return False
    
    def generate_order_hash(self, order):
        """Generate unique hash for an order to prevent duplicates"""
        order_data = f"{order.get('order_id', '')}-{order.get('tradingsymbol', '')}-{order.get('transaction_type', '')}-{order.get('quantity', '')}-{order.get('status', '')}"
        return hashlib.md5(order_data.encode()).hexdigest()
    
    def should_process_order(self, order):
        """Check if order should be processed (not duplicate, not failed recently)"""
        order_hash = self.generate_order_hash(order)
        order_id = order.get('order_id')
        
        # Check if already processed
        if order_hash in self.processed_orders:
            return False
        
        # Check if recently failed (don't retry for 5 minutes)
        if order_id in self.failed_orders:
            failed_time = self.failed_orders[order_id]
            if datetime.now() - failed_time < timedelta(minutes=5):
                return False
            else:
                # Remove from failed orders after cooldown
                del self.failed_orders[order_id]
        
        return True
    
    def format_trade_message(self, order):
        """Format trade information for Telegram message"""
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Extract order details
            symbol = order.get('tradingsymbol', 'N/A')
            transaction_type = order.get('transaction_type', 'N/A')
            quantity = order.get('quantity', 0)
            price = order.get('price', 0) or order.get('average_price', 0)
            order_type = order.get('order_type', 'N/A')
            status = order.get('status', 'N/A')
            order_id = order.get('order_id', 'N/A')
            exchange = order.get('exchange', 'N/A')
            
            # Calculate values
            total_value = float(quantity) * float(price) if price else 0
            
            # Update daily stats
            self.update_daily_stats(transaction_type, total_value)
            
            # Choose emojis
            if transaction_type == "BUY":
                type_emoji = "🟢"
                action_emoji = "📈"
            else:
                type_emoji = "🔴" 
                action_emoji = "📉"
            
            # Create concise message to avoid rate limits
            message = f"""🔔 <b>Trade Alert</b>

{type_emoji} <b>{transaction_type}</b> {action_emoji} <code>{symbol}</code>
📊 <b>Qty:</b> {quantity:,} | <b>Price:</b> ₹{price:,.2f}
💵 <b>Value:</b> ₹{total_value:,.2f} | <b>{exchange}</b>
✅ <b>Status:</b> {status} | <b>Type:</b> {order_type}
⏰ <b>Time:</b> {current_time}

📈 <b>Today:</b> {self.daily_stats['trades_count']} trades | ₹{self.daily_stats['total_value']:,.0f}

<i>Happy Trading!</i> 💎</code>"""
            
            return message.strip()
            
        except Exception as e:
            logger.error(f"Error formatting trade message: {e}")
            return f"Trade: {order.get('tradingsymbol', 'N/A')} - {order.get('transaction_type', 'N/A')} at {datetime.now().strftime('%H:%M:%S')}"
    
    def update_daily_stats(self, transaction_type, total_value):
        """Update daily trading statistics"""
        try:
            self.daily_stats['trades_count'] += 1
            self.daily_stats['total_value'] += total_value
            
            if transaction_type == "BUY":
                self.daily_stats['buy_trades'] += 1
            else:
                self.daily_stats['sell_trades'] += 1
                
        except Exception as e:
            logger.error(f"Error updating daily stats: {e}")
    
    def get_orders(self):
        """Get current orders from Kite"""
        try:
            orders = self.kite.orders()
            return orders
        except Exception as e:
            logger.error(f"Error fetching orders: {e}")
            return []
    
    def check_new_trades(self):
        """Check for new trades and send notifications"""
        try:
            current_orders = self.get_orders()
            
            for order in current_orders:
                order_id = order.get('order_id')
                status = order.get('status', '').upper()
                
                # Only process completed orders that we haven't processed before
                if (status in ['COMPLETE', 'EXECUTED'] and 
                    self.should_process_order(order)):
                    
                    # Format and send message
                    message = self.format_trade_message(order)
                    success = self.send_message_sync(message)
                    
                    if success:
                        # Mark as processed
                        order_hash = self.generate_order_hash(order)
                        self.processed_orders.add(order_hash)
                        logger.info(f"✅ Trade logged: {order.get('tradingsymbol')} - {order.get('transaction_type')}")
                        
                        # Remove from failed orders if it was there
                        if order_id in self.failed_orders:
                            del self.failed_orders[order_id]
                    else:
                        # Mark as failed with timestamp
                        self.failed_orders[order_id] = datetime.now()
                        logger.warning(f"❌ Failed to log trade: {order_id}")
            
            # Cleanup old processed orders (keep last 200)
            if len(self.processed_orders) > 200:
                # Convert to list, keep last 100
                processed_list = list(self.processed_orders)
                self.processed_orders = set(processed_list[-100:])
                logger.debug("Cleaned up old processed orders")
            
            # Cleanup old failed orders (older than 1 hour)
            current_time = datetime.now()
            expired_failed = [
                order_id for order_id, failed_time in self.failed_orders.items()
                if current_time - failed_time > timedelta(hours=1)
            ]
            for order_id in expired_failed:
                del self.failed_orders[order_id]
                
        except Exception as e:
            logger.error(f"Error checking for new trades: {e}")
    
    async def test_telegram_connection(self):
        """Test Telegram bot connection"""
        try:
            bot_info = await self.bot.get_me()
            logger.info(f"Telegram bot connected: @{bot_info.username}")
            
            test_msg = f"""🧪 <b>Connection Test</b>

🤖 <b>Bot:</b> @{bot_info.username}
✅ <b>Status:</b> Ready & Optimized
⚡ <b>Features:</b> Duplicate prevention, retry logic"""
            
            success = await self.send_telegram_message_with_retry(test_msg.strip())
            return success
            
        except Exception as e:
            logger.error(f"Telegram connection test failed: {e}")
            return False
    
    def cleanup_resources(self):
        """Cleanup resources properly"""
        try:
            if hasattr(self.bot, '_request') and hasattr(self.bot._request, '_client'):
                # Close the httpx client if it exists
                try:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    loop.run_until_complete(self.bot._request._client.aclose())
                    loop.close()
                except:
                    pass
        except Exception as e:
            logger.debug(f"Cleanup warning: {e}")
    
    def run(self, check_interval=10):  # Increased interval to reduce load
        """Run the optimized trade monitoring loop"""
        logger.info("Starting Optimized Kite Trade Logger...")
        
        if not self.bot:
            logger.error("Telegram bot not initialized. Check your config.")
            return
        
        # Test connections
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            connection_test = loop.run_until_complete(self.test_telegram_connection())
            loop.close()
            
            if not connection_test:
                logger.error("Telegram connection failed.")
                return
        except Exception as e:
            logger.error(f"Error testing connections: {e}")
            return
        
        logger.info(f"✅ Optimized monitoring active. Check interval: {check_interval}s")
        
        # Send startup message
        startup_msg = f"""🚀 <b>Optimized Kite Logger - ONLINE</b>

⏰ <b>Started:</b> {datetime.now().strftime('%H:%M:%S')}
🔄 <b>Interval:</b> {check_interval}s
🛡️ <b>Features:</b> Anti-duplicate, retry logic

<b>Ready to track trades!</b> 💫"""
        
        self.send_message_sync(startup_msg.strip())
        
        try:
            while True:
                try:
                    self.check_new_trades()
                    time.sleep(check_interval)
                except KeyboardInterrupt:
                    raise
                except Exception as e:
                    logger.error(f"Error in monitoring loop: {e}")
                    time.sleep(check_interval)
        
        except KeyboardInterrupt:
            logger.info("Optimized trade logger stopped by user")
            
            # Send final summary
            summary_msg = f"""🛑 <b>Logger Stopped</b>

📊 <b>Session Summary:</b>
• Total Trades: {self.daily_stats['trades_count']}
• Buy: {self.daily_stats['buy_trades']} | Sell: {self.daily_stats['sell_trades']}
• Volume: ₹{self.daily_stats['total_value']:,.0f}

<b>Thanks for using Optimized Kite Logger!</b> 👋"""
            
            self.send_message_sync(summary_msg.strip())
            
        finally:
            # Cleanup resources
            self.cleanup_resources()

def main():
    """Main function"""
    try:
        trade_logger = OptimizedKiteTelegramLogger()
        trade_logger.run()
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
    except Exception as e:
        logger.error(f"Application error: {e}")

if __name__ == "__main__":
    main()
