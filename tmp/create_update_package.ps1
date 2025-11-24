# 确保update_packages目录存在
if(!(Test-Path '.\server\update_packages')) {
    New-Item -ItemType Directory -Path '.\server\update_packages' -Force
}

# 创建更新包
Compress-Archive -Path '.\roll_call_app.py', '.\app_config.ini', '.\CRAC.ico', '.\BH2VLF.db', '.\call_sign_history.db' -DestinationPath '.\server\update_packages\roll_call_app_v1_0_3.zip' -Force

Write-Host "更新包创建成功: roll_call_app_v1_0_3.zip"