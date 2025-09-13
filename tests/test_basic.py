"""
Basic tests that don't require complex imports
"""

import pytest
import json
import os
import re
from pathlib import Path

class TestBasicFunctionality:
    """Basic functionality tests"""
    
    def test_project_structure(self):
        """Test that project has correct structure"""
        project_root = Path(__file__).parent.parent
        
        # Check main directories exist
        assert (project_root / 'src').exists()
        assert (project_root / 'config').exists()
        assert (project_root / 'docs').exists()
        assert (project_root / 'scripts').exists()
        assert (project_root / 'tests').exists()
        
        # Check main files exist
        assert (project_root / 'requirements.txt').exists()
        assert (project_root / '.gitignore').exists()
        assert (project_root / 'pytest.ini').exists()
    
    def test_config_example_exists(self):
        """Test that example config exists and is valid"""
        example_config_path = Path(__file__).parent.parent / 'config' / 'config.example.json'
        
        assert example_config_path.exists()
        
        with open(example_config_path, 'r') as f:
            config = json.load(f)
        
        # Check structure
        assert 'kite' in config
        assert 'telegram' in config
        
        # Check kite keys
        kite_keys = ['user_id', 'password', 'api_key', 'api_secret', 'auth_secret', 'access_token']
        for key in kite_keys:
            assert key in config['kite']
        
        # Check telegram keys
        telegram_keys = ['bot_token', 'chat_id']
        for key in telegram_keys:
            assert key in config['telegram']
    
    def test_gitignore_protects_credentials(self):
        """Test that .gitignore protects credential files"""
        gitignore_path = Path(__file__).parent.parent / '.gitignore'
        
        with open(gitignore_path, 'r') as f:
            gitignore_content = f.read()
        
        # Check important patterns are in .gitignore
        patterns = [
            'config.json',
            'config/config.json',
            '*credentials*',
            '*secrets*',
            '*keys*',
            '*tokens*',
            '*session*'
        ]
        
        for pattern in patterns:
            assert pattern in gitignore_content, f"Pattern '{pattern}' not found in .gitignore"
    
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
    
    def test_security_script_clean(self):
        """Test that security check script is clean"""
        security_script_path = Path(__file__).parent.parent / 'scripts' / 'security_check.py'
        
        with open(security_script_path, 'r') as f:
            content = f.read()
        
        # Check that KNOWN_CREDENTIALS is empty
        assert 'KNOWN_CREDENTIALS = []' in content
        assert '' not in content
        assert '' not in content
    
    def test_requirements_file(self):
        """Test that requirements.txt has necessary dependencies"""
        requirements_path = Path(__file__).parent.parent / 'requirements.txt'
        
        with open(requirements_path, 'r') as f:
            content = f.read()
        
        # Check for main dependencies
        dependencies = [
            'kiteconnect',
            'python-telegram-bot',
            'selenium',
            'pyotp',
            'requests',
            'pytest'
        ]
        
        for dep in dependencies:
            assert dep in content, f"Dependency '{dep}' not found in requirements.txt"
    
    def test_documentation_exists(self):
        """Test that important documentation exists"""
        docs_dir = Path(__file__).parent.parent / 'docs'
        
        assert (docs_dir / 'README.md').exists()
        assert (docs_dir / 'SECURITY.md').exists()
        assert (docs_dir / 'PROJECT_STRUCTURE.md').exists()
    
    def test_scripts_are_executable(self):
        """Test that important scripts are executable"""
        scripts_dir = Path(__file__).parent.parent / 'scripts'
        
        script_files = [
            'setup.sh',
            'start.sh',
            'run_tests.sh',
            'security_check.py'
        ]
        
        for script in script_files:
            script_path = scripts_dir / script
            assert script_path.exists(), f"Script '{script}' does not exist"
            if script.endswith('.sh'):
                assert os.access(script_path, os.X_OK), f"Script '{script}' is not executable"
