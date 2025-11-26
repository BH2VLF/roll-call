@echo off
cd /d "d:/编程/源码包/点名软件"
echo 测试exe文件是否包含所有必要的资源...
echo.

dist\点名软件_完整版.exe --check-resources

echo.
echo 测试完成！
pause