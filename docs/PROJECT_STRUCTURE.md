# Project Structure

This document outlines the organized folder structure of the Kite Telegram Logger project.

## 📁 Directory Structure

```
kite_telegram_logger/
├── 📁 src/                          # Source code
│   ├── 📁 core/                     # Core trading and logging modules
│   │   ├── integrated_kite_system.py    # Main integrated system
│   │   ├── advanced_trade_logger.py     # Advanced trade logging
│   │   ├── lightweight_trade_logger.py  # Lightweight trade logging
│   │   ├── optimized_trade_logger.py    # Optimized trade logging
│   │   └── portfolio_monitor.py         # Portfolio monitoring
│   ├── 📁 kite/                     # Kite Connect API modules
│   │   ├── auto_kite_login.py           # Automated Kite login
│   │   ├── full_automated_login.py      # Full automation
│   │   ├── hybrid_manual_login.py       # Hybrid login approach
│   │   └── working_kite_automation.py   # Working automation
│   ├── 📁 telegram/                 # Telegram bot modules
│   │   ├── get_group_id.py              # Get Telegram group ID
│   │   └── go.py                        # Telegram bot starter
│   └── 📁 utils/                    # Utility modules
│       ├── config_helper.py             # Configuration helper
│       ├── daily_automation.py          # Daily automation tasks
│       └── launcher.py                  # Application launcher
├── 📁 config/                       # Configuration files
│   ├── config.json                      # Main configuration (sensitive)
│   ├── config.example.json              # Example configuration
│   ├── install.py                       # Installation script
│   └── setup.py                         # Setup script
├── 📁 scripts/                      # Executable scripts
│   ├── start.sh                         # Start application
│   └── setup.sh                         # Setup environment
├── 📁 docs/                         # Documentation
│   ├── README.md                        # Main documentation
│   └── PROJECT_STRUCTURE.md             # This file
├── 📁 data/                         # Data storage
│   ├── 📁 trades/                       # Trade data
│   ├── 📁 portfolio/                    # Portfolio data
│   └── 📁 screenshots/                  # Screenshots
├── 📁 logs/                         # Log files
├── 📁 tests/                        # Test files
├── requirements.txt                 # Python dependencies
├── .gitignore                      # Git ignore rules
└── __pycache__/                    # Python cache (ignored)
```

## 🎯 Module Organization

### Core Modules (`src/core/`)
Contains the main trading and logging functionality:
- **integrated_kite_system.py**: Main integrated solution combining all features
- **advanced_trade_logger.py**: Advanced trade logging with enhanced features
- **lightweight_trade_logger.py**: Minimal trade logging for performance
- **optimized_trade_logger.py**: Optimized version for better performance
- **portfolio_monitor.py**: Portfolio monitoring and analysis

### Kite Modules (`src/kite/`)
Handles Kite Connect API interactions:
- **auto_kite_login.py**: Automated login to Kite
- **full_automated_login.py**: Complete automation workflow
- **hybrid_manual_login.py**: Hybrid approach with manual intervention
- **working_kite_automation.py**: Proven working automation

### Telegram Modules (`src/telegram/`)
Manages Telegram bot functionality:
- **get_group_id.py**: Utility to get Telegram group/chat ID
- **go.py**: Simple Telegram bot starter

### Utility Modules (`src/utils/`)
Helper and utility functions:
- **config_helper.py**: Configuration validation and testing
- **daily_automation.py**: Daily automation tasks
- **launcher.py**: Application launcher and startup

## 🔧 Configuration

### Main Config (`config/config.json`)
Contains sensitive credentials (excluded from git):
```json
{
    "kite": {
        "api_key": "your_api_key",
        "access_token": "your_access_token"
    },
    "telegram": {
        "bot_token": "your_bot_token",
        "chat_id": "your_chat_id"
    }
}
```

### Example Config (`config/config.example.json`)
Template for configuration setup.

## 🚀 Scripts

### Setup Script (`scripts/setup.sh`)
- Creates virtual environment
- Installs dependencies
- Sets up directory structure
- Copies example configuration

### Start Script (`scripts/start.sh`)
- Activates virtual environment
- Starts the main application

## 📊 Data Storage

### Trades (`data/trades/`)
Stores trade-related data files.

### Portfolio (`data/portfolio/`)
Stores portfolio analysis and monitoring data.

### Screenshots (`data/screenshots/`)
Stores screenshots from Selenium automation.

## 📝 Logs (`logs/`)
Application logs and debugging information.

## 🧪 Tests (`tests/`)
Unit tests and integration tests for the application.

## 🔒 Security

- All sensitive configuration files are in `.gitignore`
- Example configuration provided for setup
- Credentials should never be committed to version control
