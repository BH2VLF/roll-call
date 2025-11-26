# 通用自动Git工具集

## 📁 目录说明

本目录包含完整的通用自动Git提交工具，可以部署到任何项目中使用。

## 📦 文件清单

| 文件名 | 描述 | 用途 |
|--------|------|------|
| `universal_auto_git.py` | 核心工具 | 主要的自动Git提交功能 |
| `install_auto_git.py` | 安装脚本 | 一键部署到任何项目 |
| `ag` | Linux/Mac启动器 | 跨平台命令行工具 |
| `ag.bat` | Windows启动器 | Windows批处理启动器 |
| `通用自动Git工具说明.md` | 详细文档 | 完整使用说明 |
| `README.md` | 本文件 | 目录说明 |

## 🚀 快速开始

### 方法一：复制到目标项目
```bash
# 复制核心工具到你的项目
cp universal_auto_git.py /path/to/your/project/auto_git.py

# 进入项目使用
cd /path/to/your/project
python auto_git.py
```

### 方法二：使用安装脚本
```bash
# 安装到当前目录
python install_auto_git.py

# 安装到指定项目
python install_auto_git.py /path/to/your/project
```

### 方法三：全局安装
```bash
# Linux/Mac
sudo cp ag /usr/local/bin/ag
sudo cp universal_auto_git.py /usr/local/bin/auto_git

# Windows (添加到PATH)
# 复制 ag.bat 和 universal_auto_git.py 到系统PATH中的目录
```

## 📖 使用示例

```bash
# 基本使用
python universal_auto_git.py

# 自定义消息
python universal_auto_git.py -m "修复bug"

# 文件监控
python universal_auto_git.py --watch

# 查看配置
python universal_auto_git.py --config

# 查看帮助
python universal_auto_git.py --help
```

## 🎯 适用场景

- ✅ 任何Git项目
- ✅ 多语言开发项目
- ✅ 个人开发工作流
- ✅ 团队协作工具
- ✅ 自动化部署流程

## 🔧 高级配置

首次运行会创建 `.auto_git_config.json` 配置文件，支持：
- 自定义忽略规则
- 重要文件类型设置
- 提交间隔控制
- 自动推送配置

## 📞 支持

详细使用说明请参考：`通用自动Git工具说明.md`

---

**一句话：把这个目录的工具复制到任何项目，就能获得完整的自动Git功能！** 🎉