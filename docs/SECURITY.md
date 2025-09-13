# Security Guidelines

This document outlines the security measures implemented in the Kite Telegram Logger project.

## 🔒 Credential Management

### Protected Files
The following files contain sensitive information and are **NEVER** committed to version control:

- `config/config.json` - Main configuration with actual credentials
- Any files matching patterns: `*credentials*`, `*secrets*`, `*keys*`, `*tokens*`, `*session*`
- Environment files: `.env`, `.env.local`, `.env.production`, etc.

### Safe Files
These files are safe to commit as they contain no sensitive data:

- `config/config.example.json` - Template configuration file
- All source code files in `src/` directory
- Documentation files in `docs/` directory
- Script files in `scripts/` directory

## 🛡️ Security Features

### 1. Configuration Loading
All modules load credentials from `config/config.json` at runtime:
```python
def load_config(self, config_path="../../config/config.json"):
    """Load configuration from JSON file"""
    with open(config_path, 'r') as f:
        return json.load(f)
```

### 2. Error Handling
Proper error handling for missing or invalid configuration:
- File not found errors
- JSON parsing errors
- Missing required keys

### 3. Git Ignore Protection
Comprehensive `.gitignore` patterns ensure no credentials are accidentally committed:
```
# Sensitive Configuration Files
config.json
config/config.json
*credentials*
*secrets*
*keys*
*tokens*
*session*
*config*.json
!config.example.json
```

## 📋 Setup Instructions

### 1. Initial Setup
```bash
# Copy example configuration
cp config/config.example.json config/config.json

# Edit with your actual credentials
nano config/config.json
```

### 2. Required Credentials
Update `config/config.json` with your actual values:

```json
{
    "kite": {
        "user_id": "your_user_id",
        "password": "your_password",
        "api_key": "your_api_key",
        "api_secret": "your_api_secret",
        "auth_secret": "your_auth_secret",
        "access_token": "your_access_token"
    },
    "telegram": {
        "bot_token": "your_bot_token",
        "chat_id": "your_chat_id"
    }
}
```

### 3. Verification
Test that credentials are loaded correctly:
```bash
python src/utils/config_helper.py
```

## ⚠️ Security Best Practices

### Do's ✅
- Always use `config.example.json` as a template
- Keep `config.json` in `.gitignore`
- Use environment variables for production deployments
- Regularly rotate API keys and tokens
- Monitor access logs for suspicious activity

### Don'ts ❌
- Never commit `config.json` to version control
- Don't hardcode credentials in source code
- Don't share credential files via email or chat
- Don't use the same credentials across environments
- Don't store credentials in plain text in production

## 🔍 Security Checklist

Before deploying or sharing code:

- [ ] Verify no hardcoded credentials in source code
- [ ] Ensure `config.json` is in `.gitignore`
- [ ] Test with `config.example.json` template
- [ ] Verify all modules load from configuration
- [ ] Check git status shows no credential files
- [ ] Update credentials if compromised

## 🚨 Incident Response

If credentials are accidentally committed:

1. **Immediately** revoke compromised credentials
2. Generate new API keys and tokens
3. Update `config.json` with new credentials
4. Remove sensitive files from git history:
   ```bash
   git filter-branch --force --index-filter \
   'git rm --cached --ignore-unmatch config/config.json' \
   --prune-empty --tag-name-filter cat -- --all
   ```
5. Force push to remote repository
6. Notify team members to update their local copies

## 📞 Support

For security concerns or questions:
- Review this documentation
- Check the main README.md
- Contact the development team

---

**Remember**: Security is everyone's responsibility. When in doubt, ask before committing sensitive information.
