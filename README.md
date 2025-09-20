# Public IP Change Notifier

A Python service that monitors your public IP address and sends email notifications when it changes. Perfect for maintaining VPN configurations and remote access setups.

## Features

- 🔍 **Reliable IP Detection**: Uses multiple API endpoints with fallback support
- 📧 **Email Notifications**: Automatically sends emails when IP changes are detected
- 💾 **IP History**: Maintains a history of IP changes with timestamps
- ⚙️ **Configurable**: Easy configuration through environment variables
- 🚀 **Multiple Run Modes**: Single check, continuous monitoring, or test mode
- 📝 **Comprehensive Logging**: Detailed logs for monitoring and debugging

## Quick Start

### 1. Clone and Setup

```bash
git clone https://github.com/honeybadger2121-home/Publicip-change-notifier.git
cd Publicip-change-notifier
pip install -r requirements.txt
```

### 2. Configure Email Settings

Copy the example configuration file and edit it with your settings:

```bash
copy .env.example .env
```

Edit the `.env` file with your email configuration:

```env
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
NOTIFICATION_EMAIL=benjamin@badgertechnologies.us

# Monitoring Configuration
CHECK_INTERVAL_MINUTES=15
IP_STORAGE_FILE=last_ip.txt
LOG_FILE=ip_monitor.log
```

### 3. Test Your Configuration

```bash
python ip_monitor.py --test-email
```

### 4. Start Monitoring

```bash
# Continuous monitoring (default 15-minute intervals)
python ip_monitor.py

# Custom interval
python ip_monitor.py --interval 30

# Single check
python ip_monitor.py --check-once
```

## Email Configuration

### Gmail Setup

1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account Settings → Security → App passwords
   - Generate a new app password for "Mail"
   - Use this password in the `EMAIL_PASSWORD` field

### Other Email Providers

The service supports any SMTP-compatible email provider. Common configurations:

**Outlook/Hotmail:**
```env
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
```

**Yahoo:**
```env
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
```

## Usage Examples

### Check Current IP Once
```bash
python ip_monitor.py --check-once
```

### Start Continuous Monitoring
```bash
# Default 15-minute intervals
python ip_monitor.py

# Custom 5-minute intervals
python ip_monitor.py --interval 5
```

### View Status and History
```bash
python ip_monitor.py --status
```

### Test Email Configuration
```bash
python ip_monitor.py --test-email
```

## VPN Project Integration

When your IP changes, you'll receive an email notification with:
- Previous IP address
- New IP address  
- Timestamp of the change
- Direct link to your VPN project: https://github.com/honeybadger2121-home/VPN-project.git

Use the new IP address to update your VPN configuration files as needed.

## Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `SMTP_SERVER` | - | SMTP server hostname |
| `SMTP_PORT` | 587 | SMTP server port |
| `EMAIL_USERNAME` | - | Your email username |
| `EMAIL_PASSWORD` | - | Your email password/app password |
| `NOTIFICATION_EMAIL` | - | Email address to receive notifications |
| `CHECK_INTERVAL_MINUTES` | 15 | How often to check IP (minutes) |
| `IP_STORAGE_FILE` | last_ip.txt | File to store IP history |
| `LOG_FILE` | ip_monitor.log | Log file location |
| `LOG_LEVEL` | INFO | Logging level (DEBUG, INFO, WARNING, ERROR) |

## Running as a Service

### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to "When the computer starts" 
4. Set action to start your Python script:
   - Program: `python`
   - Arguments: `C:\path\to\ip_monitor.py`
   - Start in: `C:\path\to\Publicip-change-notifier`

### Linux (systemd)

Create `/etc/systemd/system/ip-monitor.service`:

```ini
[Unit]
Description=Public IP Monitor Service
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/Publicip-change-notifier
ExecStart=/usr/bin/python3 /path/to/Publicip-change-notifier/ip_monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable ip-monitor.service
sudo systemctl start ip-monitor.service
```

## Troubleshooting

### Email Not Sending

1. **Check credentials**: Verify username/password in `.env`
2. **App passwords**: For Gmail, use app password not regular password
3. **Test email**: Run `python ip_monitor.py --test-email`
4. **Check logs**: Review the log file for error details

### IP Detection Issues

The service uses multiple API endpoints for reliability:
- Primary: https://api.ipify.org
- Secondary: https://checkip.amazonaws.com  
- Tertiary: https://icanhazip.com

If all fail, check your internet connection and firewall settings.

### Permission Issues

Ensure the script has write permissions for:
- Log file location
- IP storage file location

## Files Created

- `last_ip.txt` - Stores IP history (up to 10 entries)
- `ip_monitor.log` - Application logs
- `.env` - Your configuration (create from `.env.example`)

## Support

For issues related to this IP monitoring service:
1. Check the log file for error messages
2. Verify your `.env` configuration
3. Test email settings with `--test-email`
4. Run a single check with `--check-once` to debug

For VPN configuration help, refer to your VPN project:
https://github.com/honeybadger2121-home/VPN-project.git

---

**Repository**: https://github.com/honeybadger2121-home/Publicip-change-notifier  
**Related**: [VPN Project](https://github.com/honeybadger2121-home/VPN-project.git)
**Contact**: benjamin@badgertechnologies.us