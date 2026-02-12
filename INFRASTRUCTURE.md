# VPS Infrastructure Report (31.97.157.146)

## System Overview
- **IP**: 31.97.157.146
- **OS**: Ubuntu 24.04 LTS
- **Disk Usage**: 40/96 GB (42%)
- **Primary Control Panel**: SkyGuard Panel (`/panel`)

## Active Projects & Ports

| Project Name | Location (VPS) | Ports | Proxy Path | Description |
|--------------|----------------|-------|------------|-------------|
| **SkyGuard Panel** | `/root/skyguard_panel` | 8050 (API), static (Frontend) | `/panel`, `/api/` | Main management interface |
| **El Trinche (QPOS)** | `/root/qpos-clone-docker` | 8888 | `/eltrinche` | POS System |
| **n8n** | `/home/n8n` | 5678 | Direct/Internal | Automation Workflows |
| **CS 1.6 Server** | `/root/NafibraClubCS1.6` | 27015 (TCP/UDP) | N/A | Counter-Strike Server |
| **AutoSpecs** | `/root/autospecs` | 8005 | `/autospecs/` | Vehicle Specs API |
| **OCR Consultivo** | `/root/ocr_consultivo` | 8010 | `/ocr/` | OCR Processing Service |
| **Cobalt** | `/root/cobalt` | 9000 | `/cobalt/` | Media Downloader |
| **Trading Bot** | `/root/ai-trading-bot` | 5432 (Postgres) | N/A | Crypto Trading Architecture |
| **SaaS Matrix** | Internal Docker | 3100-3121 | `/ai-chat/`, `/inventory/`, etc. | 22 mini-SaaS applications |

## Nginx Routing
Current configuration is defined in `/etc/nginx/conf.d/panel.conf`.
- **Main Server Name**: 31.97.157.146
- **SSL**: Not detected in `panel.conf` (likely handled upstream or not yet implemented via Certbot).

## Databases
1. **Postgres 16**: Container `trading-db` (Port 5432).
2. **Redis**: Container `ocr_redis`.
3. **SQLite/Other**:
    - n8n (Check `/home/n8n/`)
    - QPOS (Check `/root/qpos-clone-docker/`)

## GitHub Repositories
- `skyguard-panel`: `git@github.com:leofechio/skyguard-panel.git`
- `vps-infra-master`: `git@github.com:leofechio/vps-infra-master.git`
- `SimLink`: `git@github.com:leofechio/SimLink.git`
# Backup Manifest & Instructions

To ensure a smooth migration to the new region, follow these steps to backup all critical data from the VPS to your local machine at `/run/media/leonardof/Elements/Backups/Backup VPS/`.

## 1. Critical Directories (Source Code & Config)
Run these commands locally to download the project folders:

```bash
# Define local backup path
BACKUP_PATH="/run/media/leonardof/Elements/Backups/Backup VPS"

# Main Project Directories
rsync -avz --progress root@31.97.157.146:/root/skyguard_panel "$BACKUP_PATH/"
rsync -avz --progress root@31.97.157.146:/root/qpos-clone-docker "$BACKUP_PATH/"
rsync -avz --progress root@31.97.157.146:/root/NafibraClubCS1.6 "$BACKUP_PATH/"
rsync -avz --progress root@31.97.157.146:/root/autospecs "$BACKUP_PATH/"
rsync -avz --progress root@31.97.157.146:/root/ocr_consultivo "$BACKUP_PATH/"
rsync -avz --progress root@31.97.157.146:/root/cobalt "$BACKUP_PATH/"
rsync -avz --progress root@31.97.157.146:/root/ai-trading-bot "$BACKUP_PATH/"
rsync -avz --progress root@31.97.157.146:/root/vps-infra-master "$BACKUP_PATH/"

# Home Directories
rsync -avz --progress root@31.97.157.146:/home/n8n "$BACKUP_PATH/"
rsync -avz --progress root@31.97.157.146:/home/trader "$BACKUP_PATH/"

# Nginx Configuration
rsync -avz --progress root@31.97.157.146:/etc/nginx/conf.d/panel.conf "$BACKUP_PATH/nginx_panel.conf"
```

## 2. Databases (Dumps)
Run these commands to generate database dumps before downloading:

```bash
# Postgres (Trading DB)
ssh root@31.97.157.146 "docker exec trading-db pg_dumpall -U postgres > /root/trading_db_backup.sql"
scp root@31.97.157.146:/root/trading_db_backup.sql "$BACKUP_PATH/"

# n8n Data (Volume backup)
ssh root@31.97.157.146 "tar -cvzf /root/n8n_data_backup.tar.gz /var/lib/docker/volumes/n8n_data/_data"
scp root@31.97.157.146:/root/n8n_data_backup.tar.gz "$BACKUP_PATH/"
```

## 3. Environment Files
Check for any hidden `.env` files that might not be included in standard git backups:
```bash
find /root -name ".env" -exec cp --parents {} /root/env_backups/ \;
tar -cvzf /root/all_envs.tar.gz /root/env_backups/
scp root@31.97.157.146:/root/all_envs.tar.gz "$BACKUP_PATH/"
```
# Infrastructure Improvement Proposal (EUS Region)

Since you are migrating to a new region, this is the perfect opportunity to modernize the infrastructure for better performance, maintenance, and scalability.

## 1. Unified Project Management (Docker Compose)
Currently, multiple projects are running in a mix of standalone containers and manual scripts.
- **Improvement**: Migrate every project to its own `docker-compose.yml` file.
- **Benefit**: Easier backups, simpler migrations, and isolated environments.

## 2. Reverse Proxy & SSL Automation
Current Nginx setup is manual and potentially lacks automated SSL.
- **Improvement**: Implement **Traefik** or **Nginx Proxy Manager** in a Docker container.
- **Benefit**: Automated Let's Encrypt certificates (SSL), a GUI for management, and automatic discovery of new services.

## 3. Centralized Monitoring
- **Improvement**: Deploy **Uptime Kuma** for service monitoring and **Portainer** for container management.
- **Benefit**: Get instant alerts if a service goes down and manage containers without needing SSH every time.

## 4. GitHub-Centric Deployment (CI/CD)
Currently, deployment seems manual (git pull + scripts).
- **Improvement**: Use **GitHub Actions** to automate deployments on Push.
- **Benefit**: "Refazer a VPS de forma rápida e eficiente" becomes a matter of running one script or pushing code.

## 5. Security Hardening
- **Improvement**: Use a non-root user with `sudo` for SSH, change the default SSH port, and implement **Fail2Ban**.
- **Benefit**: Significantly reduces the risk of brute-force attacks.

## 6. Database Backups
- **Improvement**: Implement a simple cron job or a specialized container (like `offen/docker-volume-backup`) to push encrypted backups to a cloud bucket (S3/R2) or your local machine automatically.
