#!/bin/bash
# 启动脚本
source venv/bin/activate
gunicorn -w 4 -b 0.0.0.0:4567 upload_server:app