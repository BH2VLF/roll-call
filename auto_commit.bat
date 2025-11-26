@echo off
chcp 65001 >nul
title 自动Git提交工具

echo ================================
echo      点名软件 - 自动Git提交工具
echo ================================
echo.
echo 选择操作:
echo 1. 立即提交当前更改
echo 2. 启动文件监控（每30秒检查一次）
echo 3. 启动文件监控（每60秒检查一次）
echo 4. 退出
echo.

set /p choice="请输入选项 (1-4): "

if "%choice%"=="1" goto commit_once
if "%choice%"=="2" goto watch_30
if "%choice%"=="3" goto watch_60
if "%choice%"=="4" goto exit
goto invalid

:commit_once
echo.
echo 🔄 正在提交当前更改...
python watch_and_commit.py --commit-once
pause
goto exit

:watch_30
echo.
echo 🔍 启动文件监控（30秒间隔）...
python watch_and_commit.py --interval 30
goto exit

:watch_60
echo.
echo 🔍 启动文件监控（60秒间隔）...
python watch_and_commit.py --interval 60
goto exit

:invalid
echo.
echo ❌ 无效选项，请重新运行脚本
pause
goto exit

:exit
echo.
echo 👋 操作完成
timeout /t 2 >nul