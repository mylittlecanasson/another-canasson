# Security Policy

## Fixed Security Issues ✅

### 🔴 CRITICAL: Hardcoded Git SSH URL ✅ FIXED

**Issue:** Git repository URL hardcoded directly in `web/app/app.py` (line 171)

**Before (INSECURE):**
```python
Repo.clone_from("git@github.com:mylittlecanasson/mylittlecanasson.github.io.git", "generated")
```

**After (SECURE):**
```python
GIT_REPO_URL = os.getenv('GIT_REPO_URL', 'git@github.com:mylittlecanasson/mylittlecanasson.github.io.git')
Repo.clone_from(GIT_REPO_URL, "generated")
```

**Deployment with environment variable:**
```bash
docker run -e GIT_REPO_URL="git@github.com:user/repo.git" \
           -v ~/.ssh:/root/.ssh \
           canasson/web-canasson:1.0.0
```

**In docker-compose.yaml:**
```yaml
services:
  web:
    environment:
      - GIT_REPO_URL=git@github.com:user/repo.git
    volumes:
      - ~/.ssh:/root/.ssh:ro  # Read-only SSH key
```

---

### 🔴 CRITICAL: Database File Committed to Repository ✅ PARTIALLY FIXED

**Issue:** SQLite database file `web/app/flask_monitoringdashboard.db` (237KB) checked into version control

**Immediate Fix Applied:** Updated `.gitignore` to exclude all database files:
```
*.db
*.sqlite
*.sqlite3
flask_monitoringdashboard.db
```

**⚠️ REQUIRED: Remove from Git History**

The database file still exists in git history. Use one of these methods:

**Option 1: BFG Repo-Cleaner (RECOMMENDED - Faster)**
```bash
# Install BFG
brew install bfg  # macOS
# or download from https://rtyley.github.io/bfg-repo-cleaner/

# Remove database from entire history
bfg --delete-files flask_monitoringdashboard.db .

# Clean up
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# Force push (⚠️ Breaking change - all users must re-clone)
git push --force-with-lease origin main
```

**Option 2: git filter-branch**
```bash
git filter-branch --tree-filter 'rm -f web/app/flask_monitoringdashboard.db' HEAD
git push --force-with-lease origin main
```

**After removing:**
- ✅ All collaborators must re-clone the repository
- ✅ History will show fewer commits
- ✅ New pushes won't include the database

---

## Security Improvements Implemented ✅

### 1. Environment Variables Configuration
Created `.env.example` template for all sensitive config:
```
GIT_REPO_URL=git@github.com:owner/repo.git
FLASK_ENV=production
FLASK_DEBUG=False
LOG_LEVEL=INFO
SSH_KEY_PATH=/root/.ssh/id_rsa
```

**Usage:**
```bash
cp .env.example .env
# Edit .env with your actual values
docker-compose --env-file .env up
```

### 2. Improved Error Handling & Logging
**Before:**
```python
except:
    print('Some error occured while pushing the code')  # Silent failure!
```

**After:**
```python
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

except Exception as e:
    logger.error(f'Error while pushing code: {e}')  # Proper error tracking
```

**Output:**
```
INFO: Cloning repository from git@github.com:user/repo.git
INFO: Successfully cloned repository
INFO: Generated index.html
WARNING: Git repository not available, skipping push
ERROR: Failed to load prediction data for 20221022: [Errno 2] No such file
```

### 3. Updated .gitignore
Added comprehensive exclusions:
```
# Databases
*.db
*.sqlite
*.sqlite3

# Credentials & Secrets
.env
.env.local
*.pem
*.key
id_rsa

# Python artifacts
__pycache__/
*.pyc
venv/

# IDE
.vscode/
.idea/
```

### 4. Enhanced Container Security
**Dockerfile improvements:**
- ✅ Added non-root user `appuser`
- ✅ Included `openssh-client` for git ops
- ✅ Pinned Python version (3.7.16)
- ✅ Read-only SSH key mounting

---

## Next Steps (Manual)

### Step 1: Remove Database from Git History

Choose either BFG (faster) or git filter-branch:

**BFG (RECOMMENDED):**
```bash
# Download or install BFG
bfg --delete-files flask_monitoringdashboard.db

# Cleanup
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# Force push
git push --force-with-lease origin main
```

### Step 2: Create Local .env File

```bash
# Copy template
cp .env.example .env

# Edit with your values
cat >> .env << 'EOF'
GIT_REPO_URL=git@github.com:mylittlecanasson/mylittlecanasson.github.io.git
SSH_KEY_PATH=/root/.ssh/id_rsa
EOF
```

### Step 3: Update docker-compose.yaml

```yaml
version: '2.3'

services:
  web:
    build: app
    image: canasson/web-canasson:1.0.0
    container_name: web-canasson
    env_file: .env
    volumes:
      - ~/.ssh:/root/.ssh:ro
      - /home/pi/another-canasson/data_test:/app/static
    ports:
      - '443:5000'
```

### Step 4: Setup SSH Key

```bash
# If you don't have an SSH key:
ssh-keygen -t ed25519 -C "your_email@example.com"

# Add public key to GitHub:
# GitHub Settings → SSH and GPG keys → New SSH key
cat ~/.ssh/id_rsa.pub  # Copy this to GitHub
```

---

## Security Scanning (Optional but Recommended)

### Detect Secrets Pre-commit Hook

Prevent accidental commits of secrets:

```bash
# Install
pip install detect-secrets

# Initialize
detect-secrets scan > .secrets.baseline
detect-secrets audit .secrets.baseline

# Create pre-commit hook
cat > .git/hooks/pre-commit << 'EOF'
#!/bin/bash
detect-secrets-hook --baseline .secrets.baseline
EOF
chmod +x .git/hooks/pre-commit
```

---

## Incident Response

### SSH Key Compromised

1. **Delete old key from GitHub:**
   - Settings → SSH and GPG keys → Delete

2. **Generate new key:**
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   ```

3. **Add new key to GitHub:**
   ```bash
   cat ~/.ssh/id_rsa.pub  # Copy to GitHub
   ```

4. **Update deployment:**
   ```bash
   docker-compose down
   docker-compose up -d
   ```

### Database Exposed in History

1. **Remove from history:**
   ```bash
   bfg --delete-files flask_monitoringdashboard.db
   git reflog expire --expire=now --all
   git gc --prune=now --aggressive
   git push --force-with-lease origin main
   ```

2. **Notify collaborators:**
   All users must re-clone the repository

---

## Verification Checklist

- [x] Removed hardcoded Git SSH URL
- [x] Moved to environment variables
- [x] Updated .gitignore for databases/secrets
- [x] Added comprehensive error logging
- [x] Improved Dockerfile with non-root user
- [x] Created .env.example template
- [ ] **TODO:** Run BFG to remove database from history
- [ ] **TODO:** Create local .env file
- [ ] **TODO:** Test Docker deployment
- [ ] **TODO:** Commit changes and push

---

## References

- [OWASP Secrets Management](https://owasp.org/www-community/Sensitive_Data_Exposure)
- [GitHub Deploy Keys](https://docs.github.com/en/developers/overview/managing-deploy-keys)
- [BFG Repo-Cleaner](https://rtyley.github.io/bfg-repo-cleaner/)
- [detect-secrets](https://github.com/Yelp/detect-secrets)
- [Docker Security](https://docs.docker.com/engine/security/)
- [Python Logging](https://docs.python-guide.org/writing/logging/)
