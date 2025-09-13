"""
Tests for configuration loading functionality
"""

import pytest
import json
import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.integrated_kite_system import IntegratedKiteSystem
from kite.auto_kite_login import AutoKiteLogin
# Import the load_config function directly
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src' / 'telegram'))
from go import load_config

class TestConfigLoading:
    """Test configuration loading across all modules"""
    
    def test_integrated_kite_system_config_loading(self, temp_config_file):
        """Test IntegratedKiteSystem loads config correctly"""
        system = IntegratedKiteSystem(config_path=temp_config_file)
        
        assert system.USER_ID == "TEST_USER"
        assert system.PASSWORD == "test_password"
        assert system.API_KEY == "test_api_key"
        assert system.API_SECRET == "test_api_secret"
        assert system.AUTH_SECRET == "TESTAUTH123456789"
        assert system.TELEGRAM_TOKEN == "123456789:TEST_BOT_TOKEN"
        assert system.TELEGRAM_CHAT_ID == "-1001234567890"
    
    def test_auto_kite_login_config_loading(self, temp_config_file):
        """Test AutoKiteLogin loads config correctly"""
        login = AutoKiteLogin(config_path=temp_config_file)
        
        assert login.credentials['USER_ID'] == "TEST_USER"
        assert login.credentials['PASSWORD'] == "test_password"
        assert login.credentials['API_KEY'] == "test_api_key"
        assert login.credentials['API_SECRET'] == "test_api_secret"
        assert login.credentials['AUTH_SECRET'] == "TESTAUTH123456789"
    
    def test_telegram_go_config_loading(self, temp_config_file):
        """Test telegram go.py loads config correctly"""
        config = load_config(temp_config_file)
        
        assert config['kite']['user_id'] == "TEST_USER"
        assert config['telegram']['bot_token'] == "123456789:TEST_BOT_TOKEN"
        assert config['telegram']['chat_id'] == "-1001234567890"
    
    def test_config_file_not_found(self):
        """Test error handling for missing config file"""
        with pytest.raises(FileNotFoundError):
            IntegratedKiteSystem(config_path="nonexistent_config.json")
    
    def test_invalid_json_config(self):
        """Test error handling for invalid JSON"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("invalid json content")
            temp_path = f.name
        
        try:
            with pytest.raises(json.JSONDecodeError):
                IntegratedKiteSystem(config_path=temp_path)
        finally:
            os.unlink(temp_path)
    
    def test_missing_required_keys(self):
        """Test error handling for missing required config keys"""
        incomplete_config = {
            "kite": {
                "user_id": "TEST_USER"
                # Missing other required keys
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(incomplete_config, f)
            temp_path = f.name
        
        try:
            with pytest.raises(KeyError):
                IntegratedKiteSystem(config_path=temp_path)
        finally:
            os.unlink(temp_path)
