@echo off
REM PI-STAR HTTP测试工具启动脚本

REM 检查Python是否已安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python。请先安装Python 3.6或更高版本。
    echo 您可以从 https://www.python.org/downloads/ 下载并安装Python。
    pause
    exit /b 1
)

REM 检查requests库是否已安装
python -c "import requests" >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装所需的Python库...
    pip install requests
    if %errorlevel% neq 0 (
        echo 错误: 安装requests库失败。
        echo 请尝试手动安装: pip install requests
        pause
        exit /b 1
    )
)

REM 启动图形界面模式
cls
echo ===================================================
echo           PI-STAR HTTP连接测试工具
 echo ===================================================
echo.
echo 正在启动图形界面模式...
echo. 
echo 如果需要使用命令行模式，请在命令行中输入：
echo python pi_star_http_test.py [IP地址] [选项]
echo. 
echo 按任意键继续启动图形界面...
pause >nul

REM 运行测试程序（图形界面模式）
python pi_star_http_test.py

REM 程序结束后显示提示
if %errorlevel% neq 0 (
    echo 程序执行出错，请查看日志文件了解详情。
    pause
)