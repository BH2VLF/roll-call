@echo off
cd /d "d:/编程/源码包/点名软件"
echo 开始生成 exe 文件...
echo.

C:/Users/Administrator/AppData/Local/Programs/Python/Python313/Scripts/pyinstaller.exe --onefile --windowed --name "点名软件" --icon "CRAC.ico" --add-data "app_config.ini;." --add-data "tools;tools" --add-data "CRAC.ico;." --hidden-import="PIL._tkinter_finder" roll_call_app.py

echo.
echo exe 文件生成完成！
pause