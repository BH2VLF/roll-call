@echo off
echo 点名系统客户端构建脚本
echo ================================

REM 清理旧构建
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.
echo 1. 构建带日志版本（控制台窗口）
python -m PyInstaller roll_call_app_with_logs.spec --clean
if %errorlevel% neq 0 (
    echo 带日志版本构建失败
    pause
    exit /b 1
)

echo.
echo 2. 构建不带日志版本（无控制台窗口）
python -m PyInstaller roll_call_app_no_logs.spec --clean
if %errorlevel% neq 0 (
    echo 不带日志版本构建失败
    pause
    exit /b 1
)

echo.
echo 构建完成！
echo 生成的EXE文件在dist目录中：
echo   - roll_call_app_with_logs.exe (带日志)
echo   - roll_call_app_no_logs.exe (不带日志)
pause