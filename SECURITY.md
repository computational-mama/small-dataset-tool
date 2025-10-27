# Security Guide

## API Key Storage

### Current Setup

The tool stores your Anthropic API key in `config.yaml` as plain text. This is:
- ✅ Excluded from git (in `.gitignore`)
- ⚠️ Readable by anyone with filesystem access
- ⚠️ Included in system backups

### Security Model

This tool is designed for:
- **Trust-based collaboration** (2-3 known people)
- **Local or VPN access** (not public internet)
- **Physically secure device** (your Raspberry Pi)

If this matches your setup, the current approach is **acceptable**.

## Improving API Key Security

### Option 1: File Permissions (Recommended)

Restrict who can read the config file:

```bash
# After creating config.yaml, set restrictive permissions
chmod 600 config.yaml

# Verify only you can read it
ls -l config.yaml
# Should show: -rw------- (owner read/write only)
```

**On Raspberry Pi with systemd service:**

```bash
# Change ownership to the service user
sudo chown pi:pi config.yaml
sudo chmod 600 config.yaml
```

### Option 2: Environment Variables (More Secure)

Instead of `config.yaml`, use environment variables:

**Step 1**: Don't create `config.yaml`

**Step 2**: Set environment variable

```bash
# For current session
export ANTHROPIC_API_KEY="sk-ant-your-key-here"

# Run the app
python main.py
```

**Step 3**: For systemd service, edit `/etc/systemd/system/feminist-lm-tool.service`:

```ini
[Service]
Environment="ANTHROPIC_API_KEY=sk-ant-your-key-here"
# Or load from a file:
# EnvironmentFile=/home/pi/.env
```

**Step 4**: Update `main.py` to read from environment:

```python
# Around line 70, change:
config = load_config()
anthropic_client = None

if config.get("anthropic_api_key"):
    anthropic_client = anthropic.Anthropic(api_key=config["anthropic_api_key"])

# To:
import os
config = load_config()
anthropic_client = None

# Try environment variable first, then config file
api_key = os.getenv("ANTHROPIC_API_KEY") or config.get("anthropic_api_key")
if api_key:
    anthropic_client = anthropic.Anthropic(api_key=api_key)
```

### Option 3: Secret Management (Most Secure)

For production environments:

**Using systemd credentials:**

```bash
# Store API key securely
echo -n "sk-ant-your-key" | sudo systemd-creds encrypt --name=anthropic-key -p - -

# In service file:
[Service]
LoadCredential=anthropic-key:/path/to/encrypted/credential
```

**Using HashiCorp Vault, AWS Secrets Manager, etc.:**
- Overkill for a 2-3 person Pi setup
- Consider if scaling up or handling sensitive data

## What We Recommend

### For Development (Your Laptop)
```bash
chmod 600 config.yaml
```

### For Raspberry Pi (Production)
```bash
# Option A: Restrictive file permissions
sudo chown pi:pi config.yaml
sudo chmod 600 config.yaml

# Option B: Environment variables in systemd
# (See Option 2 above)
```

## Other Security Considerations

### 1. Network Security

✅ **Currently**: Tool binds to `0.0.0.0:8000` (all interfaces)

**For local-only access:**
```python
# In main.py, change:
uvicorn.run(app, host="0.0.0.0", port=8000)

# To:
uvicorn.run(app, host="127.0.0.1", port=8000)  # Local only
```

**For Tailscale/VPN only:**
- Use firewall rules to block port 8000 from public internet
- Tailscale handles this automatically if configured correctly

### 2. Database Security

The SQLite database contains your annotation work:

```bash
# Restrict permissions
chmod 600 data/dataset.db

# Regular backups to encrypted storage
# (See DEPLOY.md for backup strategies)
```

### 3. HTTPS/TLS

**Currently**: HTTP only (no encryption in transit)

**If needed** (e.g., accessing over internet):
- Use Tailscale (encrypts all traffic automatically)
- Or add reverse proxy with Let's Encrypt:

```bash
sudo apt install nginx certbot
# Configure nginx as reverse proxy with TLS
# (Beyond scope of this simple tool)
```

### 4. Authentication

**Currently**: None (trust-based collaboration)

**If needed**:
- Add HTTP Basic Auth via nginx reverse proxy
- Or use FastAPI security dependencies
- But this changes the trust-based philosophy

## Monitoring API Usage

Even with secure storage, monitor your API usage:

1. **Anthropic Console**: https://console.anthropic.com/
2. **Set usage limits** on your API key
3. **Rotate keys** if you suspect compromise
4. **Use separate keys** for dev vs. production

## If Your API Key is Compromised

1. **Immediately** rotate it at https://console.anthropic.com/
2. Update `config.yaml` with new key
3. Restart the service: `sudo systemctl restart feminist-lm-tool`
4. Review API usage logs for unauthorized use

## Quick Security Checklist

- [ ] `config.yaml` has restrictive permissions (600)
- [ ] `config.yaml` is in `.gitignore` (already done)
- [ ] Database files have restrictive permissions (600)
- [ ] Pi is on secure network (local/Tailscale)
- [ ] Pi has strong password or key-based SSH
- [ ] Regular backups to secure location
- [ ] API usage monitoring enabled
- [ ] Consider environment variables for production

## Bottom Line

**For your use case** (trust-based, local/VPN, 2-3 collaborators):

✅ Current setup is **acceptable** with file permissions:
```bash
chmod 600 config.yaml
```

⚠️ For public or untrusted environments, use **environment variables** instead.

🔒 For highly sensitive production use, implement **secret management**.

---

**The tool prioritizes simplicity and trust-based collaboration. Perfect security isn't the goal—appropriate security for the context is.** 🌱
