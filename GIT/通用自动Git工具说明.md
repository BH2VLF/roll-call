# 通用自动Git工具 - 适用于任何项目

## 🌟 概述

这是一套完全通用的自动Git提交工具，可以轻松部署到**任何项目**中，无需修改代码即可使用。

## 📦 工具组件

### 1. universal_auto_git.py
核心通用工具，支持：
- ✅ 智能文件过滤（忽略临时文件、构建产物）
- ✅ 自动生成提交消息
- ✅ 文件监控模式
- ✅ 可配置参数
- ✅ 跨平台支持
- ✅ 自动推送（可选）

### 2. install_auto_git.py
一键安装脚本，快速部署到任何项目

### 3. ag / ag.bat
跨平台启动器，可以从任何位置调用工具

## 🚀 快速开始

### 方法一：直接复制（推荐）
```bash
# 复制到你的项目
cp universal_auto_git.py /path/to/your/project/auto_git.py

# 进入项目目录
cd /path/to/your/project

# 立即使用
python auto_git.py
```

### 方法二：使用安装脚本
```bash
# 安装到当前目录
python install_auto_git.py

# 安装到指定项目
python install_auto_git.py /path/to/your/project

# 安装到多个项目
python install_auto_git.py "/path/project1 /path/project2 /path/project3"
```

### 方法三：全局安装
```bash
# 复制到系统路径
sudo cp universal_auto_git.py /usr/local/bin/auto_git
sudo cp ag /usr/local/bin/ag

# 现在可以在任何地方使用
cd /path/to/any/git/project
ag
```

## 📖 使用方法

### 基本命令
```bash
# 立即提交当前更改
python auto_git.py

# 自定义提交消息
python auto_git.py -m "修复了登录bug"

# 检查状态（不提交）
python auto_git.py --check

# 查看配置
python auto_git.py --config
```

### 文件监控
```bash
# 启动文件监控（默认30秒检查一次）
python auto_git.py --watch

# 自定义检查间隔
python auto_git.py --watch --interval 60

# 设置最小提交间隔
python auto_git.py --min-interval 120
```

### 自动推送
```bash
# 启用自动推送
python auto_git.py --push

# 提交并推送
python auto_git.py -m "重要更新" --push
```

## ⚙️ 配置说明

首次运行后会创建 `.auto_git_config.json` 配置文件：

```json
{
  "min_commit_interval": 60,
  "watch_interval": 30,
  "auto_push": false,
  "ignore_patterns": [
    ".git/",
    "__pycache__/",
    "*.pyc",
    "build/",
    "dist/",
    "node_modules/"
  ],
  "important_extensions": [
    ".py", ".js", ".java", ".cpp", ".md", ".txt"
  ]
}
```

### 配置项说明
- `min_commit_interval`: 最小提交间隔（秒）
- `watch_interval`: 监控检查间隔（秒）
- `auto_push`: 是否自动推送到远程仓库
- `ignore_patterns`: 忽略的文件/目录模式
- `important_extensions`: 重要文件扩展名

## 🎯 适用项目类型

### 编程语言
- ✅ Python项目
- ✅ JavaScript/Node.js项目
- ✅ Java项目
- ✅ C/C++项目
- ✅ Go项目
- ✅ Rust项目
- ✅ PHP项目
- ✅ Ruby项目
- ✅ 任何其他语言项目

### 项目类型
- ✅ Web应用
- ✅ 移动应用
- ✅ 桌面应用
- ✅ 库/框架
- ✅ 文档项目
- ✅ 配置文件管理
- ✅ 脚本集合

## 🔧 高级用法

### 集成到构建脚本
```python
# build.py
import subprocess
import sys
from pathlib import Path

# 导入自动Git工具
sys.path.append('.')
from universal_auto_git import UniversalAutoGit

def build_project():
    with UniversalAutoGit() as auto_git:
        # 构建过程
        subprocess.run(['npm', 'run', 'build'])
        subprocess.run(['python', 'setup.py', 'sdist'])
        # 构建完成后自动提交
        auto_git.auto_commit("构建完成")
```

### Git Hook集成
```bash
# .git/hooks/pre-commit
#!/bin/bash
python auto_git.py --check
if [ $? -ne 0 ]; then
    echo "有未提交的更改，请先提交"
    exit 1
fi
```

### IDE集成
```json
// VSCode settings.json
{
    "tasks": {
        "version": "2.0.0",
        "tasks": [
            {
                "label": "Auto Git Commit",
                "type": "shell",
                "command": "python",
                "args": ["auto_git.py"],
                "group": "build"
            }
        ]
    }
}
```

## 📁 项目结构示例

安装后的项目结构：
```
your-project/
├── .git/
├── .auto_git_config.json    # 自动生成的配置
├── auto_git.py              # 主工具
├── auto_git.bat             # Windows快捷方式
├── auto_git.sh              # Linux/Mac快捷方式
├── AUTO_GIT_README.md       # 使用说明
└── ... (你的项目文件)
```

## 🛠️ 故障排除

### 常见问题

1. **"找不到auto_git脚本"**
   - 确保 `universal_auto_git.py` 在当前目录
   - 或者使用安装脚本部署

2. **"不是Git仓库"**
   - 运行 `git init` 初始化仓库
   - 确保在Git仓库目录下运行

3. **"没有重要的更改需要提交"**
   - 检查 `.auto_git_config.json` 中的 `important_extensions`
   - 添加你的文件类型到配置中

4. **提交失败**
   - 检查Git配置：
     ```bash
     git config user.name "你的名字"
     git config user.email "你的邮箱"
     ```
   - 确保有提交权限

### 调试模式
```bash
# 查看详细状态
python auto_git.py --check

# 查看配置
python auto_git.py --config

# 测试提交（不实际提交）
python universal_auto_git.py -p /path/to/repo --check
```

## 🔄 版本更新

更新工具：
```bash
# 下载最新版本
curl -O https://raw.githubusercontent.com/your-repo/auto-git-tool/main/universal_auto_git.py

# 替换现有文件
cp universal_auto_git.py /path/to/your/project/auto_git.py
```

## 📝 许可证

MIT License - 可自由使用和修改

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

**一句话总结：复制 `universal_auto_git.py` 到任何项目，运行 `python auto_git.py` 即可开始使用！** 🎉