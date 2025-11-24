# Linux 服务器部署指南

## 系统要求
- Linux 系统 (Ubuntu 20.04+/CentOS 7+)
- Python 3.6+
- SQLite3
- Nginx (生产环境推荐)

## 1. 环境准备

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装基础依赖
sudo apt install -y python3 python3-pip python3-venv git

# 安装SQLite
sudo apt install -y sqlite3
```

## 2. 部署应用

```bash
# 克隆或上传代码
git clone [您的仓库地址] || scp -r linuxserver/ user@server:/opt/rollcall

# 创建虚拟环境
cd /opt/rollcall/linuxserver
python3 -m venv venv
source venv/bin/activate

# 安装Python依赖
pip install -r requirements.txt
```

## 3. 数据库配置

```bash
# 初始化数据库 (如果不存在会自动创建)
touch master_call_sign_library.db mobile.db

# 设置数据库权限
chmod 666 *.db
```

## 4. 配置文件

编辑 `app_config.ini`:

```ini
[Server]
Host = 0.0.0.0
Port = 4567
Debug = False

[Upload]
Folder = uploads
AllowedExtensions = db,zip
MaxSizeMB = 50

[Security]
AdminPassword = 设置您的管理员密码
UploadPassword = 设置您的上传密码
```

## 5. 运行服务

### 开发模式
```bash
python3 upload_server.py
```

### 生产模式 (使用Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:4567 upload_server:app
```

## 6. Nginx配置 (可选)

```nginx
server {
    listen 80;
    server_name your_domain.com;

    location / {
        proxy_pass http://127.0.0.1:4567;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 7. 系统服务配置

创建 `/etc/systemd/system/rollcall.service`:

```ini
[Unit]
Description=Roll Call Server
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/rollcall/linuxserver
Environment="PATH=/opt/rollcall/linuxserver/venv/bin"
ExecStart=/opt/rollcall/linuxserver/venv/bin/gunicorn -w 4 -b 127.0.0.1:4567 upload_server:app

[Install]
WantedBy=multi-user.target
```

启动服务:
```bash
sudo systemctl daemon-reload
sudo systemctl start rollcall
sudo systemctl enable rollcall
```

## 维护命令

- 查看日志: `journalctl -u rollcall -f`
- 重启服务: `sudo systemctl restart rollcall`
- 停止服务: `sudo systemctl stop rollcall`

## 安全建议

1. 配置HTTPS证书
2. 定期备份数据库文件
3. 限制上传文件大小
4. 使用强密码保护管理员账户