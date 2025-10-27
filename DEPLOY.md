# Deployment Guide for Raspberry Pi 5

This guide covers deploying the Feminist LM Dataset Tool on a Raspberry Pi 5, optimized for solar-powered infrastructure and resilient operation.

## Prerequisites

- Raspberry Pi 5 (4GB+ RAM recommended)
- Raspberry Pi OS (64-bit, Bookworm or later)
- Python 3.11+
- Internet connection for initial setup

## Initial Setup

### 1. Update System

```bash
sudo apt update && sudo apt upgrade -y
```

### 2. Install Python Dependencies

```bash
sudo apt install python3-pip python3-venv -y
```

### 3. Clone or Copy Project

Copy your project files to the Pi:

```bash
cd ~
mkdir -p feminist-lm-tool
cd feminist-lm-tool
# Copy main.py, static/, config.yaml.example here
```

### 4. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 5. Install Python Packages

```bash
pip install fastapi uvicorn anthropic pyyaml python-multipart
```

### 6. Configure API Key

```bash
cp config.yaml.example config.yaml
nano config.yaml
# Add your Anthropic API key
```

### 7. Test Run

```bash
python main.py
```

Visit `http://[raspberry-pi-ip]:8000` in your browser to verify it works.

## Production Deployment with Systemd

### Create Systemd Service

Create `/etc/systemd/system/feminist-lm-tool.service`:

```bash
sudo nano /etc/systemd/system/feminist-lm-tool.service
```

Add the following content (adjust paths as needed):

```ini
[Unit]
Description=Feminist LM Dataset Tool
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/feminist-lm-tool
Environment="PATH=/home/pi/feminist-lm-tool/venv/bin"
ExecStart=/home/pi/feminist-lm-tool/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=append:/home/pi/feminist-lm-tool/logs/output.log
StandardError=append:/home/pi/feminist-lm-tool/logs/error.log

# Graceful shutdown
KillSignal=SIGTERM
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
```

### Create Logs Directory

```bash
mkdir -p ~/feminist-lm-tool/logs
```

### Enable and Start Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable feminist-lm-tool
sudo systemctl start feminist-lm-tool
```

### Check Service Status

```bash
sudo systemctl status feminist-lm-tool
```

### View Logs

```bash
# Live logs
sudo journalctl -u feminist-lm-tool -f

# Application logs
tail -f ~/feminist-lm-tool/logs/output.log
tail -f ~/feminist-lm-tool/logs/error.log
```

## Remote Access with Tailscale

For secure remote access without port forwarding:

### 1. Install Tailscale

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

### 2. Access from Any Device

Once connected to your Tailscale network, access the tool at:
```
http://[raspberry-pi-tailscale-ip]:8000
```

Find your Pi's Tailscale IP:
```bash
tailscale ip -4
```

## Backup Strategy

### Manual Backup

```bash
# Backup database
cp data/dataset.db data/dataset.db.backup-$(date +%Y%m%d)

# Or use the web interface: "Download Backup" button
```

### Automated Daily Backup (Cron)

```bash
crontab -e
```

Add this line to backup daily at 2 AM:

```cron
0 2 * * * cp ~/feminist-lm-tool/data/dataset.db ~/feminist-lm-tool/data/backup-$(date +\%Y\%m\%d).db
```

### Backup to External Storage

```bash
# Mount USB drive
sudo mkdir -p /mnt/usb
sudo mount /dev/sda1 /mnt/usb

# Backup
cp ~/feminist-lm-tool/data/dataset.db /mnt/usb/dataset-backup-$(date +%Y%m%d).db
```

## Power Management (Solar Setup)

### Enable Low-Power Mode

Edit `/boot/firmware/config.txt`:

```bash
sudo nano /boot/firmware/config.txt
```

Add:
```ini
# Reduce power consumption
arm_freq=1500
over_voltage=0
```

### Graceful Shutdown on Low Battery

If using a UPS HAT with low-battery signal, create a shutdown script:

```bash
sudo nano /usr/local/bin/low-battery-shutdown.sh
```

```bash
#!/bin/bash
# Graceful shutdown when battery is low

echo "Low battery detected, shutting down gracefully..."
sudo systemctl stop feminist-lm-tool
sleep 5
sudo shutdown -h now
```

```bash
sudo chmod +x /usr/local/bin/low-battery-shutdown.sh
```

## Troubleshooting

### Service Won't Start

```bash
# Check logs
sudo journalctl -u feminist-lm-tool -n 50

# Check if port 8000 is in use
sudo lsof -i :8000

# Test manually
cd ~/feminist-lm-tool
source venv/bin/activate
python main.py
```

### Database Locked Errors

SQLite uses WAL mode, but if you still see locks:

```bash
# Check WAL files
ls -lh data/dataset.db*

# If needed, checkpoint WAL
sqlite3 data/dataset.db "PRAGMA wal_checkpoint(TRUNCATE);"
```

### High CPU Usage

```bash
# Check process
top
# Press 'Shift+P' to sort by CPU

# Reduce Uvicorn workers (default is 1, good for Pi)
# In main.py, ensure: uvicorn.run(app, host="0.0.0.0", port=8000, workers=1)
```

### Connection Issues

```bash
# Check if service is running
sudo systemctl status feminist-lm-tool

# Check if port is open
sudo netstat -tulpn | grep 8000

# Test locally
curl http://localhost:8000/health

# Check firewall (Pi OS usually has none by default)
sudo ufw status
```

### Out of Memory

```bash
# Check memory usage
free -h

# Add swap if needed (2GB recommended)
sudo dfallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Make permanent
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### Database Corruption (Rare)

```bash
# Backup first!
cp data/dataset.db data/dataset.db.backup

# Check integrity
sqlite3 data/dataset.db "PRAGMA integrity_check;"

# If corrupted, restore from backup
cp data/dataset.db.backup data/dataset.db
```

## Updating the Application

```bash
cd ~/feminist-lm-tool
source venv/bin/activate

# Pull/copy new code
# Update dependencies if needed
pip install --upgrade fastapi uvicorn anthropic

# Restart service
sudo systemctl restart feminist-lm-tool

# Check status
sudo systemctl status feminist-lm-tool
```

## Security Considerations

### Trust-Based Access

This tool uses trust-based collaboration with no authentication. Secure it by:

1. **Network isolation**: Only accessible on local network or Tailscale
2. **Physical security**: Pi should be in a secure location
3. **Backups**: Regular backups in case of data issues
4. **API keys**: Keep config.yaml secure (never commit to git)

### Optional: Add Basic Auth with Nginx

If you need authentication, set up Nginx as reverse proxy:

```bash
sudo apt install nginx apache2-utils -y

# Create password
sudo htpasswd -c /etc/nginx/.htpasswd feminist-user

# Configure Nginx (see Nginx docs for reverse proxy setup)
```

## Monitoring

### Health Check Script

Create a simple monitoring script:

```bash
nano ~/check-health.sh
```

```bash
#!/bin/bash
HEALTH=$(curl -s http://localhost:8000/health | jq -r '.status')

if [ "$HEALTH" != "healthy" ]; then
    echo "Service unhealthy, restarting..."
    sudo systemctl restart feminist-lm-tool
fi
```

```bash
chmod +x ~/check-health.sh

# Add to cron (every 5 minutes)
crontab -e
*/5 * * * * /home/pi/check-health.sh >> /home/pi/feminist-lm-tool/logs/monitor.log 2>&1
```

## Performance Optimization

### For 50k+ Entries

The tool is optimized for 50k entries, but if you need more:

1. **Indexing**: Already enabled on `status` field
2. **Pagination**: Currently loads one entry at a time (efficient)
3. **Database tuning**: WAL mode is enabled by default

### Monitor Performance

```bash
# Check database size
du -h data/dataset.db

# Check query performance (if needed)
sqlite3 data/dataset.db "EXPLAIN QUERY PLAN SELECT * FROM entries WHERE status = 'needs-work';"
```

## Energy Usage

Typical power consumption:
- Idle: ~3-5W
- Active annotation: ~5-8W
- AI suggestion (API call): Same as active

Total daily energy (8 hours active): ~40-64Wh
- Easily powered by 100W solar panel + battery

## Questions or Issues?

This tool is designed for resilience and simplicity. Most issues can be resolved by:

1. Checking logs: `sudo journalctl -u feminist-lm-tool -f`
2. Restarting service: `sudo systemctl restart feminist-lm-tool`
3. Verifying database: `sqlite3 data/dataset.db "PRAGMA integrity_check;"`
4. Backing up and restoring if needed

Remember: The tool auto-saves all edits, so data loss is minimal even with power interruptions (thanks to SQLite WAL mode).
