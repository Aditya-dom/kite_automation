#!/usr/bin/env python3
"""
Kite Trade Logger Launcher
Interactive menu to launch all components including full automation
"""

import os
import subprocess
import sys

def print_header():
    """Print application header"""
    print("=" * 60)
    print("🚀 KITE TRADE LOGGER - FULL AUTOMATION")
    print("=" * 60)
    print()

def print_menu():
    """Print main menu"""
    print("📋 Available Options:")
    print()
    print("🔔 TRADE LOGGERS:")
    print("1️⃣  Lightweight Trade Logger (RECOMMENDED)")
    print("    └── Ultra-reliable, no duplicates, simple HTTP")
    print("2️⃣  Optimized Trade Logger")
    print("    └── Advanced features with connection optimization")
    print()
    print("🤖 AUTOMATION OPTIONS:")
    print("3️⃣  Safari Automation (macOS - RECOMMENDED)")
    print("    └── Uses Safari WebDriver for better macOS compatibility")
    print("4️⃣  Firefox Automation")
    print("    └── Cross-platform Firefox WebDriver automation")
    print("5️⃣  Hybrid Manual Approach")
    print("    └── Manual login + automated token processing")
    print("6️⃣  Zero Intervention (Original)")
    print("    └── Chrome automation (may have issues)")
    print("    └── Refresh expired token manually")
    print("7️⃣  Step-by-Step Verification")
    print("    └── Test each automation step with detailed feedback")
    print("8️⃣  Quick Token Refresh")
    print("    └── Refresh expired token manually")
    print("9️⃣  Daily Automation (24/7)")
    print("    └── Auto-refresh token + keep logger running")
    print()
    print("🔧 UTILITIES:")
    print("🔟  Test TOTP Generation")
    print("    └── Verify your Google Authenticator setup")
    print("1️⃣1️⃣  Advanced Trade Logger")
    print("    └── Full features + Statistics")
    print("1️⃣2️⃣  Portfolio Monitor")
    print("    └── Portfolio value tracking")
    print()
    print("⚙️ SETUP:")
    print("1️⃣3️⃣  Configuration Helper")
    print("    └── Test your setup")
    print()
    print("0️⃣  Exit")
    print()

def run_script(script_name):
    """Run a Python script"""
    try:
        print(f"\n🚀 Starting {script_name}...")
        print("💡 TIP: Use Ctrl+C to stop gracefully\n")
        
        subprocess.run([sys.executable, script_name])
        
    except KeyboardInterrupt:
        print(f"\n✋ {script_name} stopped gracefully")
    except FileNotFoundError:
        print(f"❌ Script not found: {script_name}")
        print("💡 Make sure you're in the correct directory")
    except Exception as e:
        print(f"❌ Error running {script_name}: {e}")
    
    print("\n💡 RECOMMENDATION: Use Full Automated Login (Option 3) for complete automation!")
    input("\nPress Enter to continue...")

def check_config():
    """Check if config file exists"""
    if not os.path.exists('config.json'):
        print("⚠️  Configuration file not found!")
        print("💡 Use Option 3 (Full Automated Login) to generate everything automatically")
        return False
    return True

def main():
    """Main launcher function"""
    while True:
        print_header()
        print_menu()
        
        try:
            choice = input("Select an option (0-13): ").strip()
            
            if choice == "0":
                print("\n👋 Goodbye! Happy Trading!")
                break
            
            elif choice == "1":
                if check_config():
                    run_script("lightweight_trade_logger.py")
            
            elif choice == "2":
                if check_config():
                    run_script("optimized_trade_logger.py")
            
            elif choice == "3":
                print("\n🍏 Starting Safari Automation (macOS)...")
                print("This uses Safari WebDriver for better macOS compatibility.")
                print("Make sure Safari Developer mode is enabled!")
                print()
                run_script("safari_automation.py")
            
            elif choice == "4":
                print("\n🦊 Starting Firefox Automation...")
                print("This uses Firefox WebDriver for cross-platform support.")
                print("Firefox will be installed automatically if needed.")
                print()
                run_script("firefox_automation.py")
            
            elif choice == "5":
                print("\n🔄 Starting Hybrid Manual Approach...")
                print("Perfect when browser automation fails!")
                print("You do the login, script handles the rest.")
                print()
                run_script("hybrid_manual_login.py")
            
            elif choice == "6":
                print("\n🤖 Starting Zero Intervention (Original)...")
                print("This may have Chrome compatibility issues.")
                print("Try Safari or Firefox options if this fails.")
                print()
                run_script("zero_intervention_login.py")
            
            elif choice == "7":
                print("\n🔍 Starting Step-by-Step Verification...")
                print("This will show each automation step in detail")
                print()
                run_script("step_by_step_verification.py")
            
            elif choice == "8":
                run_script("refresh_token.py")
            
            elif choice == "9":
                print("\n⏰ Starting 24/7 Daily Automation...")
                print("This will:")
                print("✅ Auto-refresh token at 8:00 AM daily")
                print("✅ Keep trade logger running continuously")
                print("✅ Handle all errors automatically")
                print()
                run_script("daily_automation.py")
            
            elif choice == "10":
                print("\n🔐 Testing TOTP Generation...")
                print("This will verify your Google Authenticator setup")
                print()
                run_script("test_totp.py")
            
            elif choice == "11":
                if check_config():
                    run_script("advanced_trade_logger.py")
            
            elif choice == "12":
                if check_config():
                    run_script("portfolio_monitor.py")
            
            elif choice == "13":
                run_script("config_helper.py")
            
            else:
                print("❌ Invalid choice. Please select 0-13.")
                input("Press Enter to continue...")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye! Happy Trading!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            input("Press Enter to continue...")

if __name__ == "__main__":
    main()
