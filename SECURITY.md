# 🔒 Security Checklist for GitHub

## ✅ Before Pushing to GitHub

### 1. Environment Variables
- [ ] `.env` file is in `.gitignore`
- [ ] `.env.example` created with placeholder values
- [ ] No API keys in any committed files
- [ ] All secrets use environment variables

### 2. API Keys to Protect
- [ ] `ANTHROPIC_API_KEY` - Claude AI key
- [ ] `GOOGLE_PLACES_API_KEY` - Google Places key
- [ ] `DB_PASSWORD` - Database password
- [ ] Any other sensitive credentials

### 3. Files to Review
- [ ] Check all `.py` files for hardcoded keys
- [ ] Review configuration files
- [ ] Ensure no temporary files with secrets
- [ ] Check comments for accidentally included keys

### 4. Git Safety
- [ ] Run `git status` to see what will be committed
- [ ] Use `git diff --cached` to review staged changes
- [ ] Never use `git add .` blindly
- [ ] Review each file before committing

### 5. Additional Security
- [ ] Add LICENSE file
- [ ] Add proper README with setup instructions
- [ ] Remove any personal information
- [ ] Check for any hardcoded URLs or endpoints

## 🚨 Emergency: If You Accidentally Commit Secrets

1. **Immediately revoke/regenerate the API keys**
2. **Remove from git history**:
   ```bash
   git filter-branch --force --index-filter 'git rm --cached --ignore-unmatch .env' --prune-empty --tag-name-filter cat -- --all
   ```
3. **Force push** (⚠️ dangerous if others have cloned):
   ```bash
   git push origin --force --all
   ```

## 📝 Safe Commit Commands

```bash
# Review what will be committed
git status
git diff --cached

# Add files individually (never use git add .)
git add README.md
git add requirements.txt
git add *.py

# Commit with descriptive message
git commit -m "feat: add Claude-powered culinary agent"

# Push to GitHub
git push origin main
```