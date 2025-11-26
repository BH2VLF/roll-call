@echo off
chcp 65001 >nul

REM 查找auto_git.py脚本
set SCRIPT_FOUND=0

REM 当前目录
if exist "auto_git.py" (
    python auto_git.py %*
    set SCRIPT_FOUND=1
    goto :end
)

REM universal_auto_git.py
if exist "universal_auto_git.py" (
    python universal_auto_git.py %*
    set SCRIPT_FOUND=1
    goto :end
)

REM 脚本所在目录
if exist "%~dp0universal_auto_git.py" (
    python "%~dp0universal_auto_git.py" %*
    set SCRIPT_FOUND=1
    goto :end
)

REM 用户主目录
if exist "%USERPROFILE%\auto_git.py" (
    python "%USERPROFILE%\auto_git.py" %*
    set SCRIPT_FOUND=1
    goto :end
)

if %SCRIPT_FOUND%==0 (
    echo ❌ 找不到auto_git脚本
    echo 💡 请确保auto_git.py在当前目录或PATH中
    exit /b 1
)

:end