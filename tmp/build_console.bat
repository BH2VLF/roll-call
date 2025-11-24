@echo off
chcp 65001 >nul
echo 正在生成带终端的exe文件...

pyinstaller --onefile ^
    --name="roll_call_app_console" ^
    --icon="CRAC.ico" ^
    --console ^
    --add-data="tools;tools" ^
    --add-data="app_config.ini;." ^
    --add-data="city_data.pkl;." ^
    --add-data="master_call_sign_library.db;." ^
    --add-data="call_sign_history.db;." ^
    --hidden-import="PIL" ^
    --hidden-import="PIL._imagingtk" ^
    --hidden-import="PIL._tkinter_finder" ^
    --hidden-import="reportlab" ^
    --hidden-import="reportlab.lib" ^
    --hidden-import="reportlab.pdfbase" ^
    --hidden-import="reportlab.pdfbase.ttfonts" ^
    --hidden-import="docx" ^
    --hidden-import="sqlite3" ^
    --hidden-import="requests" ^
    --hidden-import="configparser" ^
    --hidden-import="pickle" ^
    --hidden-import="hashlib" ^
    --hidden-import="threading" ^
    --hidden-import="time" ^
    --hidden-import="csv" ^
    --hidden-import="re" ^
    --hidden-import="io" ^
    roll_call_app.py

echo.
echo 带终端的exe文件生成完成！
echo 文件位置: dist\roll_call_app_console.exe
pause