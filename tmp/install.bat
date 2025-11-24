@echo off
chcp 65001 >nul
echo 点名软件安装程序
echo ==================

set "INSTALL_DIR=%USERPROFILE%\Desktop\点名软件"

echo 正在创建安装目录...
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo 正在复制文件...
xcopy "dist\*" "%INSTALL_DIR%\" /E /Y /I

echo 创建桌面快捷方式...
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\点名软件.lnk'); $Shortcut.TargetPath = '%INSTALL_DIR%\roll_call_app.exe'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.Save()"

echo.
echo 安装完成！
echo 软件已安装到: %INSTALL_DIR%
echo 桌面快捷方式已创建
echo.
pause