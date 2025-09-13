"""
Pytest configuration and fixtures
"""

import pytest
import json
import tempfile
import os
from pathlib import Path

@pytest.fixture
def sample_config():
    """Sample configuration for testing"""
    return {
        "kite": {
            "user_id": "TEST_USER",
            "password": "test_password",
            "api_key": "test_api_key",
            "api_secret": "test_api_secret",
            "auth_secret": "TESTAUTH123456789",
            "access_token": "test_access_token"
        },
        "telegram": {
            "bot_token": "123456789:TEST_BOT_TOKEN",
            "chat_id": "-1001234567890"
        }
    }

@pytest.fixture
def temp_config_file(sample_config):
    """Create a temporary config file for testing"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(sample_config, f)
        temp_path = f.name
    
    yield temp_path
    
    # Cleanup
    os.unlink(temp_path)

@pytest.fixture
def temp_config_dir(sample_config):
    """Create a temporary config directory for testing"""
    with tempfile.TemporaryDirectory() as temp_dir:
        config_path = os.path.join(temp_dir, 'config.json')
        with open(config_path, 'w') as f:
            json.dump(sample_config, f)
        yield temp_dir
