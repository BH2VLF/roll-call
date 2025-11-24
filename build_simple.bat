@echo off
cd /d "d:/编程/源码包/点名软件"
echo 开始简化打包...
echo.

C:/Users/Administrator/AppData/Local/Programs/Python/Python313/Scripts/pyinstaller.exe --onefile --windowed --name "RollCallApp" roll_call_app.py

echo.
echo 简化打包完成！
pause