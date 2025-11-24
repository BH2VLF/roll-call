# 点名系统部署管理手册 (v1.0)

## 目录
1. [基础部署](#1-基础部署)
2. [Nginx配置](#2-nginx配置)
3. [数据库维护](#3-数据库维护)
4. [监控与日志](#4-监控与日志) 
5. [安全加固](#5-安全加固)
6. [性能优化](#6-性能优化)
7. [高可用方案](#7-高可用方案)
8. [附录](#8-附录)

---

## 1. 基础部署

### 1.1 系统要求
```bash
# Ubuntu/Debian
sudo apt update && sudo apt install -y \
    python3 python3-pip python3-venv \
    sqlite3 nginx git
```

### 1.2 部署流程
```bash
# 克隆代码
git clone https://your-repo.git /opt/rollcall

# 创建虚拟环境
python3 -m venv /opt/rollcall/venv
source /opt/rollcall/venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
touch /opt/rollcall/master_call_sign_library.db
chmod 666 /opt/rollcall/*.db
```

### 1.3 启动方式
```bash
# 开发模式
python3 upload_server.py

# 生产模式 (后台运行)
nohup gunicorn -w 4 -b 127.0.0.1:4567 upload_server:app > server.log 2>&1 &
```

---

## 2. Nginx配置

### 2.1 基本反向代理
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://127.0.0.1:4567;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 2.2 HTTPS配置 (Certbot)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

---

## 3. 数据库维护

### 3.1 自动备份脚本
```bash
#!/bin/bash
# backup_db.sh
BACKUP_DIR="/opt/rollcall/backups"
mkdir -p $BACKUP_DIR
sqlite3 /opt/rollcall/master_call_sign_library.db ".backup $BACKUP_DIR/db_$(date +%Y%m%d).db"
find $BACKUP_DIR -name "*.db" -mtime +7 -delete
```

### 3.2 定时任务 (Crontab)
```bash
0 3 * * * /opt/rollcall/backup_db.sh
```

---

## 4. 监控与日志

### 4.1 Systemd服务配置
```ini
[Unit]
Description=RollCall Service
After=network.target

[Service]
User=www-data
ExecStart=/opt/rollcall/venv/bin/gunicorn -w 4 -b 127.0.0.1:4567 upload_server:app
WorkingDirectory=/opt/rollcall
Restart=always

[Install]
WantedBy=multi-user.target
```

### 4.2 日志轮转
```ini
/opt/rollcall/server.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload rollcall
    endscript
}
```

---

## 5. 安全加固

### 5.1 防火墙规则
```bash
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 5.2 最小权限原则
```bash
sudo useradd -r -s /bin/false rollcall
sudo chown -R rollcall:rollcall /opt/rollcall
```

---

## 6. 性能优化

### 6.1 Gunicorn调优
```bash
# 根据CPU核心数调整worker数量
gunicorn -w $(nproc) -b 127.0.0.1:4567 upload_server:app
```

### 6.2 SQLite优化
```python
# 在app启动时执行
conn.execute("PRAGMA journal_mode=WAL")
```

---

## 7. 高可用方案

### 7.1 负载均衡配置
```nginx
upstream rollcall {
    server 192.168.1.10:4567;
    server 192.168.1.11:4567;
}

server {
    location / {
        proxy_pass http://rollcall;
    }
}
```

### 7.2 数据库主从同步
```bash
# 使用rsync定期同步数据库文件
rsync -avz user@primary:/opt/rollcall/master_call_sign_library.db /opt/rollcall/
```

---

## 8. 附录

### 常用命令速查
```bash
# 查看服务状态
systemctl status rollcall

# 查看日志
journalctl -u rollcall -f

# 数据库维护
sqlite3 master_call_sign_library.db ".schema"
```

### 紧急恢复流程
1. 停止服务 `systemctl stop rollcall`
2. 恢复数据库备份
3. 检查日志 `journalctl -u rollcall`
4. 启动服务 `systemctl start rollcall`