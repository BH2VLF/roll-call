@echo off
echo 编译业余无线电点名软件 (Go版本)

echo 下载依赖...
go mod tidy

echo 编译主程序...
go build -o roll_call_app.exe roll_call_app.go pi_star_client.go

if exist roll_call_app.exe (
    echo 编译成功！生成文件: roll_call_app.exe
    echo 文件大小: 
    for %%F in (roll_call_app.exe) do echo %%~zF bytes
) else (
    echo 编译失败！
    pause
    exit /b 1
)

echo.
echo 可选：使用UPX压缩可执行文件
echo 如果已安装UPX，可以运行: upx --best roll_call_app.exe
echo.

pause