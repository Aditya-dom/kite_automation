"""
Integration tests for the complete system
"""

import pytest
import json
import tempfile
import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

class TestSystemIntegration:
    """Test integration between different components"""
    
    def test_config_consistency_across_modules(self, temp_config_file):
        """Test that all modules load the same config consistently"""
        from core.integrated_kite_system import IntegratedKiteSystem
        from kite.auto_kite_login import AutoKiteLogin
        from telegram.go import load_config
        
        # Load config with different modules
        system = IntegratedKiteSystem(config_path=temp_config_file)
        login = AutoKiteLogin(config_path=temp_config_file)
        config = load_config(temp_config_file)
        
        # Verify consistency
        assert system.API_KEY == login.credentials['API_KEY'] == config['kite']['api_key']
        assert system.USER_ID == login.credentials['USER_ID'] == config['kite']['user_id']
        assert system.TELEGRAM_TOKEN == config['telegram']['bot_token']
    
    def test_error_handling_consistency(self):
        """Test that all modules handle missing config consistently"""
        from core.integrated_kite_system import IntegratedKiteSystem
        from kite.auto_kite_login import AutoKiteLogin
        from telegram.go import load_config
        
        # All should raise FileNotFoundError for missing config
        with pytest.raises(FileNotFoundError):
            IntegratedKiteSystem(config_path="nonexistent.json")
        
        with pytest.raises(FileNotFoundError):
            AutoKiteLogin(config_path="nonexistent.json")
        
        with pytest.raises(FileNotFoundError):
            load_config("nonexistent.json")
    
    def test_config_validation_workflow(self, temp_config_file):
        """Test the complete config validation workflow"""
        from utils.config_helper import ConfigHelper
        
        helper = ConfigHelper()
        
        # Load config
        assert helper.load_config(temp_config_file) is True
        
        # Validate all sections
        assert helper.validate_kite_config() is True
        assert helper.validate_telegram_config() is True
        
        # Test complete validation
        assert helper.validate_all() is True
    
    @patch('kiteconnect.KiteConnect')
    def test_kite_connection_initialization(self, mock_kite_connect, temp_config_file):
        """Test Kite connection initialization with config"""
        from core.integrated_kite_system import IntegratedKiteSystem
        
        # Mock the KiteConnect class
        mock_instance = Mock()
        mock_kite_connect.return_value = mock_instance
        
        system = IntegratedKiteSystem(config_path=temp_config_file)
        
        # Verify KiteConnect was called with correct API key
        # Note: This would be called when kite property is accessed
        assert system.API_KEY == "test_api_key"
    
    def test_telegram_bot_initialization(self, temp_config_file):
        """Test Telegram bot initialization with config"""
        from telegram.go import load_config
        
        config = load_config(temp_config_file)
        bot_token = config['telegram']['bot_token']
        chat_id = config['telegram']['chat_id']
        
        assert bot_token == "123456789:TEST_BOT_TOKEN"
        assert chat_id == "-1001234567890"
    
    def test_config_file_structure_validation(self, temp_config_file):
        """Test that config file has required structure"""
        with open(temp_config_file, 'r') as f:
            config = json.load(f)
        
        # Check required top-level keys
        assert 'kite' in config
        assert 'telegram' in config
        
        # Check required kite keys
        kite_keys = ['user_id', 'password', 'api_key', 'api_secret', 'auth_secret', 'access_token']
        for key in kite_keys:
            assert key in config['kite']
        
        # Check required telegram keys
        telegram_keys = ['bot_token', 'chat_id']
        for key in telegram_keys:
            assert key in config['telegram']
    
    def test_security_scan_integration(self):
        """Test that security scan works with the actual codebase"""
        import subprocess
        import sys
        
        # Run the security check script
        result = subprocess.run([
            sys.executable, 
            str(Path(__file__).parent.parent / 'scripts' / 'security_check.py')
        ], capture_output=True, text=True)
        
        # Should exit with code 0 (success)
        assert result.returncode == 0
        assert "No hardcoded credentials found!" in result.stdout
