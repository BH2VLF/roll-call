@echo off
cd /d "d:/编程/源码包/点名软件"
echo 开始完整打包主程序及辅助程序...
echo.

REM 清理之前的构建
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

REM 为roll_call_app.py添加main函数（如果不存在）
echo 检查main函数...
findstr /C:"def main():" roll_call_app.py
if %errorlevel% neq 0 (
    echo 添加main函数到roll_call_app.py
    echo. >> roll_call_app.py
    echo def main(): >> roll_call_app.py
    echo     """程序入口点，用于打包后的exe文件""" >> roll_call_app.py
    echo     root = tk.Tk() >> roll_call_app.py
    echo     app = RollCallApp(root) >> roll_call_app.py
    echo     root.mainloop() >> roll_call_app.py
    echo. >> roll_call_app.py
    echo if __name__ == "__main__": >> roll_call_app.py
    echo     main() >> roll_call_app.py
)

REM 使用PyInstaller打包，包含所有必要的文件和模块
echo 开始PyInstaller打包...
python -m PyInstaller ^
--onefile ^
--windowed ^
--name "点名软件" ^
--icon "CRAC.ico" ^
--add-data "app_config.ini;." ^
--add-data "tools;tools" ^
--add-data "city_data.pkl;." ^
--add-data "*.db;." ^
--hidden-import="PIL._tkinter_finder" ^
--hidden-import="tkinter.ttk" ^
--hidden-import="sqlite3" ^
--hidden-import="requests" ^
--hidden-import="reportlab" ^
--hidden-import="docx" ^
--hidden-import="pickle" ^
--hidden-import="configparser" ^
--hidden-import="threading" ^
--hidden-import="hashlib" ^
--hidden-import="datetime" ^
--hidden-import="time" ^
--hidden-import="csv" ^
--hidden-import="io" ^
roll_call_app.py

echo.
echo 打包完成！
echo exe 文件位置: dist/点名软件.exe
echo 文件大小:
dir "dist/点名软件.exe" | findstr "点名软件.exe"
echo.
echo 所有辅助程序已打包在exe中，无需额外安装！
pause