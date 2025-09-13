"""
Security tests to ensure no hardcoded credentials
"""

import pytest
import os
import re
import json
from pathlib import Path

class TestSecurity:
    """Test security aspects of the codebase"""
    
    def test_no_hardcoded_credentials_in_src(self):
        """Test that no hardcoded credentials exist in src directory"""
        # Known credential patterns to check for
        credential_patterns = [
            r'api_key\s*=\s*["\'][^"\']+["\']',
            r'api_secret\s*=\s*["\'][^"\']+["\']',
            r'bot_token\s*=\s*["\'][^"\']+["\']',
            r'access_token\s*=\s*["\'][^"\']+["\']',
            r'password\s*=\s*["\'][^"\']+["\']',
            r'user_id\s*=\s*["\'][^"\']+["\']',
            r'auth_secret\s*=\s*["\'][^"\']+["\']',
        ]
        
        # Known credential values that should not be in code (removed for security)
        # This list should be empty to prevent credential exposure in tests
        known_credentials = []
        
        issues = []
        src_dir = Path(__file__).parent.parent / 'src'
        
        for py_file in src_dir.rglob('*.py'):
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                
                for line_num, line in enumerate(lines, 1):
                    # Check for credential patterns
                    for pattern in credential_patterns:
                        if re.search(pattern, line, re.IGNORECASE):
                            issues.append(f"{py_file}:{line_num} - Pattern match: {line.strip()}")
                    
                    # Check for known credential values
                    for cred in known_credentials:
                        if cred in line and not line.strip().startswith('#'):
                            issues.append(f"{py_file}:{line_num} - Known credential: {line.strip()}")
        
        assert not issues, f"Found hardcoded credentials:\n" + "\n".join(issues)
    
    def test_config_files_ignored_by_git(self):
        """Test that config files with credentials are properly ignored"""
        gitignore_path = Path(__file__).parent.parent / '.gitignore'
        
        with open(gitignore_path, 'r') as f:
            gitignore_content = f.read()
        
        # Check that important patterns are in .gitignore
        assert 'config.json' in gitignore_content
        assert 'config/config.json' in gitignore_content
        assert '*credentials*' in gitignore_content
        assert '*secrets*' in gitignore_content
        assert '*keys*' in gitignore_content
        assert '*tokens*' in gitignore_content
        assert '*session*' in gitignore_content
    
    def test_example_config_safe(self):
        """Test that example config file is safe to commit"""
        example_config_path = Path(__file__).parent.parent / 'config' / 'config.example.json'
        
        with open(example_config_path, 'r') as f:
            config = json.load(f)
        
        # Check that example config contains placeholder values
        assert config['kite']['user_id'] == "your_user_id_here"
        assert config['kite']['password'] == "your_password_here"
        assert config['kite']['api_key'] == "your_api_key_here"
        assert config['kite']['api_secret'] == "your_api_secret_here"
        assert config['kite']['auth_secret'] == "your_auth_secret_here"
        assert config['kite']['access_token'] == "your_access_token_here"
        assert config['telegram']['bot_token'] == "your_bot_token_here"
        assert config['telegram']['chat_id'] == "your_chat_id_here"
    
    def test_security_check_script_clean(self):
        """Test that security check script itself is clean"""
        security_script_path = Path(__file__).parent.parent / 'scripts' / 'security_check.py'
        
        with open(security_script_path, 'r') as f:
            content = f.read()
        
        # Check that KNOWN_CREDENTIALS is empty
        assert 'KNOWN_CREDENTIALS = []' in content
        assert '' not in content
        assert '' not in content
