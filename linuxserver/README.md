# Linux版点名服务器

## 系统要求
- Python 3.6+
- Flask
- SQLite3

## 安装步骤
1. 安装依赖: `pip install flask werkzeug`
2. 初始化数据库: `touch master_call_sign_library.db mobile.db`
3. 设置权限: 
   ```bash
   chmod +x upload_server.py
   chmod 666 *.db
   ```
4. 运行服务: `python3 upload_server.py`

## 配置说明
编辑`app_config.ini`文件配置服务器参数:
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
AdminPassword = your_admin_password
UploadPassword = your_upload_password
```

## 注意事项
- 确保上传目录有写入权限
- 生产环境建议使用Nginx反向代理
- 数据库文件会自动创建