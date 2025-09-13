#!/usr/bin/env python3
"""
Advanced Kite Zerodha Trade Logger to Telegram
Enhanced version with trade statistics, portfolio tracking, and more features
"""

import time
import asyncio
from datetime import datetime, timedelta
from kiteconnect import KiteConnect
import json
import logging
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AdvancedKiteTelegramLogger:
    def __init__(self, config_file='config.json'):
        """Initialize with configuration"""
        self.config = self.load_config(config_file)
        self.kite = None
        self.bot = None
        self.last_orders = set()
        self.daily_stats = {
            'trades_count': 0,
            'buy_trades': 0,
            'sell_trades': 0,
            'total_value': 0.0,
            'profit_loss': 0.0,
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
        """Setup Telegram Bot instance"""
        try:
            self.bot = Bot(token=self.config['telegram']['bot_token'])
            logger.info("Telegram bot initialized successfully")
        except Exception as e:
            logger.error(f"Error setting up Telegram bot: {e}")
    
    async def send_telegram_message(self, message, reply_markup=None):
        """Send message to Telegram with optional inline keyboard"""
        try:
            await self.bot.send_message(
                chat_id=self.config['telegram']['chat_id'],
                text=message,
                parse_mode='HTML',
                reply_markup=reply_markup
            )
            logger.info("Message sent to Telegram successfully")
            return True
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False
    
    def send_message_sync(self, message, reply_markup=None):
        """Synchronous wrapper for sending Telegram messages"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self.send_telegram_message(message, reply_markup))
            loop.close()
            return result
        except Exception as e:
            logger.error(f"Error in sync message send: {e}")
            return False
    
    def format_trade_message(self, order):
        """Format trade information for Telegram message with enhanced details"""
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
            
            # Create enhanced message
            message = f"""
🔔 <b>Trade Alert - Kite Zerodha</b>

{type_emoji} <b>{transaction_type}</b> {action_emoji} <code>{symbol}</code>
🏢 <b>Exchange:</b> {exchange}
📊 <b>Quantity:</b> {quantity:,} shares
💰 <b>Price:</b> ₹{price:,.2f}
💵 <b>Total Value:</b> ₹{total_value:,.2f}
📋 <b>Order Type:</b> {order_type}
✅ <b>Status:</b> {status}
🔢 <b>Order ID:</b> <code>{order_id}</code>
⏰ <b>Executed:</b> {current_time}

📈 <b>Today's Stats:</b>
• Total Trades: {self.daily_stats['trades_count']}
• Buy Orders: {self.daily_stats['buy_trades']} | Sell Orders: {self.daily_stats['sell_trades']}
• Total Volume: ₹{self.daily_stats['total_value']:,.2f}

{'═' * 35}
<i>Keep Trading Smart!</i> 💎🚀
            """
            
            return message.strip()
            
        except Exception as e:
            logger.error(f"Error formatting trade message: {e}")
            return f"Trade executed at {datetime.now().strftime('%H:%M:%S')} - Details unavailable"
    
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
    
    def get_daily_summary(self):
        """Generate daily trading summary"""
        try:
            runtime = datetime.now() - self.daily_stats['start_time']
            hours = runtime.total_seconds() / 3600
            
            summary = f"""
📊 <b>Daily Trading Summary</b>

🗓️ <b>Date:</b> {datetime.now().strftime('%Y-%m-%d')}
⏰ <b>Session Time:</b> {int(hours):02d}h {int((hours % 1) * 60):02d}m

📈 <b>Trading Activity:</b>
• Total Trades: <b>{self.daily_stats['trades_count']}</b>
• Buy Orders: <b>{self.daily_stats['buy_trades']}</b> 🟢
• Sell Orders: <b>{self.daily_stats['sell_trades']}</b> 🔴
• Total Volume: <b>₹{self.daily_stats['total_value']:,.2f}</b>

💎 <b>Performance:</b>
• Avg Trade Value: ₹{(self.daily_stats['total_value'] / max(1, self.daily_stats['trades_count'])):,.2f}
• Trades/Hour: {(self.daily_stats['trades_count'] / max(0.1, hours)):.1f}

{'═' * 30}
<i>Great job today!</i> 🎯✨
            """
            return summary.strip()
        except Exception as e:
            logger.error(f"Error generating daily summary: {e}")
            return "Daily summary unavailable"
    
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
                
                if (order_id not in self.last_orders and 
                    status in ['COMPLETE', 'EXECUTED']):
                    
                    # Create inline keyboard for quick actions
                    keyboard = [
                        [InlineKeyboardButton("📊 Daily Stats", callback_data='daily_stats')],
                        [InlineKeyboardButton("💼 Portfolio", callback_data='portfolio')]
                    ]
                    reply_markup = InlineKeyboardMarkup(keyboard)
                    
                    # Format and send message
                    message = self.format_trade_message(order)
                    success = self.send_message_sync(message, reply_markup)
                    
                    if success:
                        self.last_orders.add(order_id)
                        logger.info(f"New trade logged: {order.get('tradingsymbol')} - {order.get('transaction_type')}")
                    else:
                        logger.warning(f"Failed to send notification for order {order_id}")
            
            # Keep memory clean
            if len(self.last_orders) > 100:
                self.last_orders = set(list(self.last_orders)[-50:])
                
        except Exception as e:
            logger.error(f"Error checking for new trades: {e}")
    
    async def test_telegram_connection(self):
        """Test Telegram bot connection"""
        try:
            bot_info = await self.bot.get_me()
            logger.info(f"Telegram bot connected: @{bot_info.username}")
            
            test_msg = f"""
🧪 <b>Connection Test - SUCCESS</b>

🤖 <b>Bot:</b> @{bot_info.username}
✅ <b>Status:</b> Connected & Ready
⚡ <b>Features:</b> Enhanced logging with stats
            """
            await self.send_telegram_message(test_msg.strip())
            return True
            
        except Exception as e:
            logger.error(f"Telegram connection test failed: {e}")
            return False
    
    def reset_daily_stats(self):
        """Reset daily statistics (call this at market close or daily)"""
        self.daily_stats = {
            'trades_count': 0,
            'buy_trades': 0,
            'sell_trades': 0,
            'total_value': 0.0,
            'profit_loss': 0.0,
            'start_time': datetime.now()
        }
        logger.info("Daily stats reset")
    
    def run(self, check_interval=5):
        """Run the enhanced trade monitoring loop"""
        logger.info("Starting Advanced Kite Trade Logger...")
        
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
        
        logger.info(f"✅ Enhanced monitoring active. Check interval: {check_interval}s")
        
        # Enhanced startup message
        startup_msg = f"""
🚀 <b>Advanced Kite Logger - ONLINE</b>

⏰ <b>Started:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📊 <b>Mode:</b> Enhanced Monitoring
🔄 <b>Interval:</b> {check_interval}s
📈 <b>Features:</b> Stats, Summaries & More

<b>Ready to track your trades!</b> 💫
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 View Stats", callback_data='daily_stats')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        self.send_message_sync(startup_msg.strip(), reply_markup)
        
        while True:
            try:
                self.check_new_trades()
                time.sleep(check_interval)
            except KeyboardInterrupt:
                logger.info("Advanced trade logger stopped by user")
                
                # Send final summary
                summary_msg = self.get_daily_summary()
                self.send_message_sync(summary_msg)
                
                stop_msg = """
🛑 <b>Advanced Logger Stopped</b>

<i>Thanks for using Advanced Kite Trade Logger!</i>
Your trading session summary has been sent above. 📈

<b>See you next time!</b> 👋💎
                """
                self.send_message_sync(stop_msg.strip())
                break
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                time.sleep(check_interval)

def main():
    """Main function"""
    try:
        trade_logger = AdvancedKiteTelegramLogger()
        trade_logger.run()
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
    except Exception as e:
        logger.error(f"Application error: {e}")

if __name__ == "__main__":
    main()
