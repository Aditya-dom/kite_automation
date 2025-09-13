#!/usr/bin/env python3
"""
Security Check Script
Scans the codebase for potential hardcoded credentials
"""

import os
import re
import json
from pathlib import Path

# Patterns that might indicate hardcoded credentials
CREDENTIAL_PATTERNS = [
    r'api_key\s*=\s*["\'][^"\']+["\']',
    r'api_secret\s*=\s*["\'][^"\']+["\']',
    r'bot_token\s*=\s*["\'][^"\']+["\']',
    r'access_token\s*=\s*["\'][^"\']+["\']',
    r'password\s*=\s*["\'][^"\']+["\']',
    r'user_id\s*=\s*["\'][^"\']+["\']',
    r'auth_secret\s*=\s*["\'][^"\']+["\']',
]

# Known credential values to check for (removed for security)
# This list should be empty or contain only example patterns
KNOWN_CREDENTIALS = []

def scan_file(file_path):
    """Scan a single file for potential credentials"""
    issues = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
            
            for line_num, line in enumerate(lines, 1):
                # Check for credential patterns
                for pattern in CREDENTIAL_PATTERNS:
                    if re.search(pattern, line, re.IGNORECASE):
                        issues.append({
                            'type': 'pattern_match',
                            'line': line_num,
                            'content': line.strip(),
                            'pattern': pattern
                        })
                
                # Check for known credential values (if any are defined)
                for cred in KNOWN_CREDENTIALS:
                    if cred and cred in line and not line.strip().startswith('#'):
                        issues.append({
                            'type': 'known_credential',
                            'line': line_num,
                            'content': line.strip(),
                            'credential': cred
                        })
    
    except Exception as e:
        issues.append({
            'type': 'error',
            'line': 0,
            'content': f"Error reading file: {e}",
            'pattern': None
        })
    
    return issues

def scan_directory(directory):
    """Scan a directory for Python files"""
    all_issues = {}
    
    for root, dirs, files in os.walk(directory):
        # Skip certain directories
        dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git', 'node_modules']]
        
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                issues = scan_file(file_path)
                if issues:
                    all_issues[file_path] = issues
    
    return all_issues

def main():
    """Main security check function"""
    print("🔍 Security Check - Scanning for hardcoded credentials...")
    print("=" * 60)
    
    # Scan src directory
    src_issues = scan_directory('src')
    
    # Scan config directory (excluding config.json)
    config_issues = {}
    config_dir = Path('config')
    if config_dir.exists():
        for file in config_dir.glob('*.py'):
            issues = scan_file(str(file))
            if issues:
                config_issues[str(file)] = issues
    
    # Combine all issues
    all_issues = {**src_issues, **config_issues}
    
    if not all_issues:
        print("✅ No hardcoded credentials found!")
        print("✅ All files are using configuration loading properly.")
        return True
    
    print("❌ Potential security issues found:")
    print()
    
    for file_path, issues in all_issues.items():
        print(f"📁 {file_path}")
        for issue in issues:
            if issue['type'] == 'pattern_match':
                print(f"   Line {issue['line']}: Potential hardcoded credential")
                print(f"   Content: {issue['content']}")
                print(f"   Pattern: {issue['pattern']}")
            elif issue['type'] == 'known_credential':
                print(f"   Line {issue['line']}: Known credential found")
                print(f"   Content: {issue['content']}")
                print(f"   Credential: {issue['credential']}")
            elif issue['type'] == 'error':
                print(f"   Error: {issue['content']}")
            print()
    
    return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
