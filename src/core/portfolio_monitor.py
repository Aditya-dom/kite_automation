#!/usr/bin/env python3
"""
Portfolio Monitor for Kite Zerodha
Monitors portfolio changes and sends periodic updates
"""

import time
import asyncio
from datetime import datetime, timedelta
from kiteconnect import KiteConnect
import json
import logging
from telegram import Bot
from telegram.error import TelegramError

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PortfolioMonitor:
    def __init__(self, config_file='config.json'):
        """Initialize portfolio monitor"""
        self.config = self.load_config(config_file)
        self.kite = None
        self.bot = None
        self.last_portfolio_value = 0.0
        self.setup_kite()
        self.setup_telegram()
    
    def load_config(self, config_file):
        """Load configuration"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {}
    
    def setup_kite(self):
        """Setup Kite Connect"""
        try:
            self.kite = KiteConnect(api_key=self.config['kite']['api_key'])
            self.kite.set_access_token(self.config['kite']['access_token'])
        except Exception as e:
            logger.error(f"Error setting up Kite: {e}")
    
    def setup_telegram(self):
        """Setup Telegram Bot"""
        try:
            self.bot = Bot(token=self.config['telegram']['bot_token'])
        except Exception as e:
            logger.error(f"Error setting up Telegram: {e}")
    
    async def send_message(self, message):
        """Send message to Telegram"""
        try:
            await self.bot.send_message(
                chat_id=self.config['telegram']['chat_id'],
                text=message,
                parse_mode='HTML'
            )
            return True
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return False
    
    def send_message_sync(self, message):
        """Sync wrapper for sending messages"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self.send_message(message))
            loop.close()
            return result
        except Exception as e:
            logger.error(f"Error in sync send: {e}")
            return False
    
    def get_portfolio_data(self):
        """Get current portfolio data"""
        try:
            holdings = self.kite.holdings()
            positions = self.kite.positions()
            
            return {
                'holdings': holdings,
                'positions': positions['net']
            }
        except Exception as e:
            logger.error(f"Error fetching portfolio: {e}")
            return None
    
    def calculate_portfolio_summary(self, portfolio_data):
        """Calculate portfolio summary"""
        try:
            if not portfolio_data:
                return None
            
            total_investment = 0.0
            current_value = 0.0
            total_pnl = 0.0
            holdings_count = 0
            positions_pnl = 0.0
            
            # Process holdings
            for holding in portfolio_data['holdings']:
                quantity = holding.get('quantity', 0)
                if quantity > 0:
                    holdings_count += 1
                    avg_price = holding.get('average_price', 0)
                    ltp = holding.get('last_price', 0)
                    
                    investment = quantity * avg_price
                    value = quantity * ltp
                    pnl = value - investment
                    
                    total_investment += investment
                    current_value += value
                    total_pnl += pnl
            
            # Process positions
            for position in portfolio_data['positions']:
                positions_pnl += position.get('pnl', 0)
            
            return {
                'total_investment': total_investment,
                'current_value': current_value,
                'total_pnl': total_pnl,
                'positions_pnl': positions_pnl,
                'holdings_count': holdings_count,
                'total_pnl_including_positions': total_pnl + positions_pnl
            }
            
        except Exception as e:
            logger.error(f"Error calculating summary: {e}")
            return None
    
    def format_portfolio_message(self, summary):
        """Format portfolio summary message"""
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Calculate percentages
            pnl_percent = (summary['total_pnl'] / max(summary['total_investment'], 1)) * 100
            
            # Choose colors based on P&L
            pnl_emoji = "🟢" if summary['total_pnl'] >= 0 else "🔴"
            trend_emoji = "📈" if summary['total_pnl'] >= 0 else "📉"
            
            message = f"""
📊 <b>Portfolio Update - Kite Zerodha</b>

💰 <b>Investment Summary:</b>
• Total Investment: ₹{summary['total_investment']:,.2f}
• Current Value: ₹{summary['current_value']:,.2f}
• Holdings: {summary['holdings_count']} stocks

{pnl_emoji} <b>P&L Summary:</b>
• Holdings P&L: ₹{summary['total_pnl']:,.2f} ({pnl_percent:+.2f}%)
• Positions P&L: ₹{summary['positions_pnl']:,.2f}
• <b>Total P&L: ₹{summary['total_pnl_including_positions']:,.2f}</b>

{trend_emoji} <b>Portfolio Status:</b> {'Profitable' if summary['total_pnl_including_positions'] >= 0 else 'In Loss'}

⏰ <b>Updated:</b> {current_time}

{'═' * 35}
<i>Keep investing wisely!</i> 💎📊
            """
            
            return message.strip()
            
        except Exception as e:
            logger.error(f"Error formatting message: {e}")
            return "Portfolio update unavailable"
    
    def check_significant_change(self, current_value, threshold_percent=5.0):
        """Check if portfolio value changed significantly"""
        if self.last_portfolio_value == 0:
            self.last_portfolio_value = current_value
            return False
        
        change_percent = abs((current_value - self.last_portfolio_value) / self.last_portfolio_value) * 100
        
        if change_percent >= threshold_percent:
            self.last_portfolio_value = current_value
            return True
        
        return False
    
    def send_portfolio_alert(self, summary, alert_type="update"):
        """Send portfolio alert"""
        try:
            if alert_type == "significant_change":
                change = summary['current_value'] - self.last_portfolio_value
                change_percent = (change / self.last_portfolio_value) * 100
                
                alert_msg = f"""
🚨 <b>Significant Portfolio Change!</b>

💰 <b>Value Change:</b> ₹{change:+,.2f} ({change_percent:+.2f}%)
📊 <b>Current Value:</b> ₹{summary['current_value']:,.2f}
⏰ <b>Time:</b> {datetime.now().strftime('%H:%M:%S')}

{self.format_portfolio_message(summary)}
                """
                self.send_message_sync(alert_msg.strip())
            else:
                message = self.format_portfolio_message(summary)
                self.send_message_sync(message)
                
        except Exception as e:
            logger.error(f"Error sending portfolio alert: {e}")
    
    def run_monitoring(self, update_interval=1800, significant_change_threshold=5.0):  # 30 minutes default
        """Run portfolio monitoring"""
        logger.info(f"Starting Portfolio Monitor (Updates every {update_interval/60:.0f} minutes)")
        
        # Send startup message
        startup_msg = f"""
📊 <b>Portfolio Monitor Started</b>

⏰ <b>Started:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🔄 <b>Update Interval:</b> {update_interval/60:.0f} minutes
📈 <b>Alert Threshold:</b> {significant_change_threshold}% change

<i>Monitoring your portfolio...</i> 💼
        """
        self.send_message_sync(startup_msg.strip())
        
        while True:
            try:
                # Get portfolio data
                portfolio_data = self.get_portfolio_data()
                if not portfolio_data:
                    logger.warning("No portfolio data received")
                    time.sleep(60)  # Wait 1 minute before retry
                    continue
                
                # Calculate summary
                summary = self.calculate_portfolio_summary(portfolio_data)
                if not summary:
                    logger.warning("Could not calculate portfolio summary")
                    time.sleep(60)
                    continue
                
                # Check for significant changes
                if self.check_significant_change(summary['current_value'], significant_change_threshold):
                    self.send_portfolio_alert(summary, "significant_change")
                else:
                    # Send regular update
                    self.send_portfolio_alert(summary, "update")
                
                # Wait for next update
                logger.info(f"Portfolio checked. Next update in {update_interval/60:.0f} minutes")
                time.sleep(update_interval)
                
            except KeyboardInterrupt:
                logger.info("Portfolio monitor stopped by user")
                stop_msg = """
🛑 <b>Portfolio Monitor Stopped</b>

<i>Portfolio monitoring has been stopped.</i>
Thanks for using the portfolio monitor! 👋
                """
                self.send_message_sync(stop_msg.strip())
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(60)  # Wait before retry

def main():
    """Main function"""
    try:
        monitor = PortfolioMonitor()
        
        print("Portfolio Monitor Options:")
        print("1. Quick update (send current portfolio status)")
        print("2. Start monitoring (periodic updates)")
        
        choice = input("Choose option (1 or 2): ").strip()
        
        if choice == "1":
            # Quick update
            portfolio_data = monitor.get_portfolio_data()
            if portfolio_data:
                summary = monitor.calculate_portfolio_summary(portfolio_data)
                if summary:
                    monitor.send_portfolio_alert(summary)
                    print("Portfolio update sent!")
                else:
                    print("Could not calculate portfolio summary")
            else:
                print("Could not fetch portfolio data")
        
        elif choice == "2":
            # Start monitoring
            try:
                interval_minutes = int(input("Update interval in minutes (default 30): ") or "30")
                threshold = float(input("Significant change threshold % (default 5): ") or "5")
                
                monitor.run_monitoring(
                    update_interval=interval_minutes * 60,
                    significant_change_threshold=threshold
                )
            except ValueError:
                print("Invalid input. Using default values.")
                monitor.run_monitoring()
        
        else:
            print("Invalid choice")
    
    except Exception as e:
        logger.error(f"Application error: {e}")

if __name__ == "__main__":
    main()
