"""
Tests for utility functions and modules
"""

import pytest
import json
import tempfile
import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from utils.config_helper import ConfigHelper

class TestConfigHelper:
    """Test ConfigHelper utility class"""
    
    def test_config_helper_initialization(self):
        """Test ConfigHelper initializes correctly"""
        helper = ConfigHelper()
        assert helper.config is None
    
    def test_load_config_success(self, temp_config_file):
        """Test successful config loading"""
        helper = ConfigHelper()
        result = helper.load_config(temp_config_file)
        
        assert result is True
        assert helper.config is not None
        assert helper.config['kite']['user_id'] == "TEST_USER"
        assert helper.config['telegram']['bot_token'] == "123456789:TEST_BOT_TOKEN"
    
    def test_load_config_file_not_found(self):
        """Test config loading with non-existent file"""
        helper = ConfigHelper()
        result = helper.load_config("nonexistent.json")
        
        assert result is False
    
    def test_load_config_invalid_json(self):
        """Test config loading with invalid JSON"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("invalid json content")
            temp_path = f.name
        
        try:
            helper = ConfigHelper()
            result = helper.load_config(temp_path)
            assert result is False
        finally:
            os.unlink(temp_path)
    
    def test_validate_kite_config(self, temp_config_file):
        """Test Kite configuration validation"""
        helper = ConfigHelper()
        helper.load_config(temp_config_file)
        
        result = helper.validate_kite_config()
        assert result is True
    
    def test_validate_telegram_config(self, temp_config_file):
        """Test Telegram configuration validation"""
        helper = ConfigHelper()
        helper.load_config(temp_config_file)
        
        result = helper.validate_telegram_config()
        assert result is True
    
    def test_validate_missing_kite_config(self):
        """Test validation with missing Kite config"""
        incomplete_config = {
            "telegram": {
                "bot_token": "test_token",
                "chat_id": "test_chat"
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(incomplete_config, f)
            temp_path = f.name
        
        try:
            helper = ConfigHelper()
            helper.load_config(temp_path)
            result = helper.validate_kite_config()
            assert result is False
        finally:
            os.unlink(temp_path)
    
    def test_validate_missing_telegram_config(self):
        """Test validation with missing Telegram config"""
        incomplete_config = {
            "kite": {
                "user_id": "test_user",
                "password": "test_pass",
                "api_key": "test_key",
                "api_secret": "test_secret",
                "auth_secret": "test_auth",
                "access_token": "test_token"
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(incomplete_config, f)
            temp_path = f.name
        
        try:
            helper = ConfigHelper()
            helper.load_config(temp_path)
            result = helper.validate_telegram_config()
            assert result is False
        finally:
            os.unlink(temp_path)
