#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复服务器端更新客户端配置
解决更新包目录不匹配和版本信息缺失问题
"""

import os
import shutil
import json
from datetime import datetime

def fix_server_update_config():
    """修复服务器更新配置"""
    
    # 检查更新包目录
    updates_dir = 'updates'
    server_updates_dir = 'server/update_packages'
    
    if not os.path.exists(updates_dir):
        print("错误：未找到updates目录")
        return False
    
    # 确保服务器更新包目录存在
    os.makedirs(server_updates_dir, exist_ok=True)
    
    # 查找最新的更新包
    update_files = []
    for file in os.listdir(updates_dir):
        if file.startswith('roll_call_app_update_') and file.endswith('.zip'):
            update_files.append(file)
    
    if not update_files:
        print("错误：未找到更新包文件")
        return False
    
    # 按文件名排序（版本号在文件名中）
    update_files.sort(reverse=True)
    latest_update = update_files[0]
    
    # 提取版本号
    version = latest_update.replace('roll_call_app_update_', '').replace('.zip', '')
    
    # 源文件路径
    source_zip = os.path.join(updates_dir, latest_update)
    
    # 目标文件路径
    target_zip = os.path.join(server_updates_dir, latest_update)
    
    # 复制更新包到服务器目录
    shutil.copy2(source_zip, target_zip)
    print(f"更新包已复制到: {target_zip}")
    
    # 创建版本信息文件
    version_info = {
        "version": version,
        "update_file": latest_update,
        "release_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "release_notes": "点名系统客户端更新",
        "file_size": os.path.getsize(target_zip),
        "supported_versions": ["all"],  # 支持所有旧版本
        "min_version": "1.0.0",
        "critical": False
    }
    
    # 写入版本信息文件
    version_info_file = os.path.join(server_updates_dir, f"update_info_{version}.json")
    with open(version_info_file, 'w', encoding='utf-8') as f:
        json.dump(version_info, f, indent=2, ensure_ascii=False)
    
    print(f"版本信息文件已创建: {version_info_file}")
    
    # 创建当前版本信息文件（用于服务器检查）
    current_version_file = os.path.join(server_updates_dir, "current_version.json")
    with open(current_version_file, 'w', encoding='utf-8') as f:
        json.dump(version_info, f, indent=2, ensure_ascii=False)
    
    print(f"当前版本信息文件已创建: {current_version_file}")
    
    # 创建服务器更新说明文档
    readme_content = f"""# 点名系统客户端更新配置

## 当前版本信息
- 版本号: {version}
- 更新文件: {latest_update}
- 发布日期: {version_info['release_date']}

## 更新包管理
更新包位于: `{server_updates_dir}/`

### 文件结构
```
{server_updates_dir}/
├── {latest_update}          # 客户端更新包
├── update_info_{version}.json  # 版本信息
└── current_version.json    # 当前版本信息
```

## API接口
客户端通过以下API检查更新：
- `GET /api/client/check_update` - 检查更新
- `GET /api/client/download_update` - 下载更新包

## 添加新版本
1. 将新的ZIP更新包放入 `{server_updates_dir}/` 目录
2. 创建对应的 `update_info_版本号.json` 文件
3. 更新 `current_version.json` 文件

## 注意事项
- 确保更新包文件名格式: `roll_call_app_update_YYYYMMDD_HHMMSS.zip`
- 版本信息文件必须与更新包对应
- 服务器重启后新版本生效
"""

    with open(os.path.join(server_updates_dir, "README.md"), 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("服务器更新配置修复完成!")
    print(f"最新版本: {version}")
    print(f"更新包: {latest_update}")
    
    return True

def verify_server_config():
    """验证服务器配置是否正确"""
    
    print("\n验证服务器配置...")
    
    # 检查必要的API端点
    server_file = 'server/upload_server.py'
    if not os.path.exists(server_file):
        print("错误：未找到服务器主文件")
        return False
    
    # 检查更新包目录
    server_updates_dir = 'server/update_packages'
    if not os.path.exists(server_updates_dir):
        print("错误：服务器更新包目录不存在")
        return False
    
    # 检查是否有更新包
    update_files = []
    for file in os.listdir(server_updates_dir):
        if file.startswith('roll_call_app_update_') and file.endswith('.zip'):
            update_files.append(file)
    
    if not update_files:
        print("警告：服务器更新包目录中没有更新包")
    else:
        print(f"找到 {len(update_files)} 个更新包")
    
    # 检查版本信息文件
    version_files = []
    for file in os.listdir(server_updates_dir):
        if file.startswith('update_info_') and file.endswith('.json'):
            version_files.append(file)
    
    if not version_files:
        print("警告：没有版本信息文件")
    else:
        print(f"找到 {len(version_files)} 个版本信息文件")
    
    # 检查当前版本文件
    current_version_file = os.path.join(server_updates_dir, "current_version.json")
    if os.path.exists(current_version_file):
        print("当前版本文件存在")
        try:
            with open(current_version_file, 'r', encoding='utf-8') as f:
                current_info = json.load(f)
            print(f"当前版本: {current_info.get('version', '未知')}")
        except:
            print("当前版本文件格式错误")
    else:
        print("警告：当前版本文件不存在")
    
    return True

if __name__ == "__main__":
    print("开始修复服务器更新配置...")
    
    if fix_server_update_config():
        print("\n修复完成!")
        verify_server_config()
        
        print("\n下一步操作:")
        print("1. 重启服务器以使配置生效")
        print("2. 客户端可以通过 /api/client/check_update 检查更新")
        print("3. 管理员可以通过 /admin/update 管理版本")
    else:
        print("修复失败，请检查错误信息")