@echo off
chcp 65001 >nul
title 通用Git工具 - 快速开始

echo ========================================
echo        通用自动Git工具 - 快速开始
echo ========================================
echo.
echo 当前目录: %CD%
echo.
echo 选择操作:
echo 1. 复制工具到上级目录（点名软件项目）
echo 2. 复制工具到指定目录
echo 3. 查看使用说明
echo 4. 退出
echo.

set /p choice="请选择 (1-4): "

if "%choice%"=="1" goto copy_to_parent
if "%choice%"=="2" goto copy_to_custom
if "%choice%"=="3" goto view_docs
if "%choice%"=="4" goto exit
goto invalid

:copy_to_parent
echo.
echo 📦 正在复制工具到上级目录...
copy universal_auto_git.py ..\auto_git.py >nul
copy ag.bat ..\auto_git.bat >nul
echo ✅ 复制完成！
echo.
echo 🚀 现在可以在上级目录使用:
echo    python auto_git.py
echo    auto_git.bat
echo.
pause
goto exit

:copy_to_custom
echo.
set /p target_dir="请输入目标目录路径: "
if not exist "%target_dir%" (
    echo ❌ 目录不存在！
    pause
    goto exit
)
echo.
echo 📦 正在复制工具到: %target_dir%
copy universal_auto_git.py "%target_dir%\auto_git.py" >nul
copy ag.bat "%target_dir%\auto_git.bat" >nul
echo ✅ 复制完成！
echo.
echo 🚀 现在可以在目标目录使用:
echo    python auto_git.py
echo    auto_git.bat
echo.
pause
goto exit

:view_docs
echo.
echo 📖 正在打开使用说明...
start "" "通用自动Git工具说明.md"
goto exit

:invalid
echo.
echo ❌ 无效选择！
pause

:exit
echo.
echo 👋 操作完成
timeout /t 2 >nul