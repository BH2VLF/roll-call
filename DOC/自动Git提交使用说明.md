# 自动Git提交工具使用说明

## 概述

本项目集成了自动Git提交功能，可以在代码更改后自动执行git add和git commit操作，避免手动操作的繁琐。

## 工具组件

### 1. git_utils.py
核心Git工具模块，提供以下功能：
- `GitUtils.is_git_repo()` - 检查是否为Git仓库
- `GitUtils.has_changes()` - 检查是否有未提交的更改
- `GitUtils.auto_commit()` - 执行自动提交
- `GitUtils.smart_commit()` - 智能提交（自动生成提交消息）
- `@auto_git_commit` - 装饰器，用于函数执行后自动提交
- `AutoGitContext` - 上下文管理器，用于代码块执行后自动提交

### 2. auto_git_commit.py
命令行工具，支持以下参数：
```bash
python auto_git_commit.py [选项]

选项:
  -m, --message TEXT  自定义提交消息
  -p, --path TEXT     Git仓库路径
  --check             仅检查状态，不提交
```

### 3. watch_and_commit.py
文件监控工具，支持：
- 实时监控文件变化
- 自动提交重要文件更改
- 可配置检查间隔
- 智能忽略临时文件和构建产物

```bash
python watch_and_commit.py [选项]

选项:
  -p, --path TEXT     监控路径
  -i, --interval INT  检查间隔（秒）
  --commit-once       仅提交一次，不进行监控
```

### 4. auto_commit.bat
Windows批处理脚本，提供图形化菜单：
1. 立即提交当前更改
2. 启动文件监控（30秒间隔）
3. 启动文件监控（60秒间隔）

## 使用方法

### 方法一：命令行快速提交
```bash
# 提交当前所有更改
python auto_git_commit.py

# 自定义提交消息
python auto_git_commit.py -m "修复了某个bug"

# 仅检查状态
python auto_git_commit.py --check
```

### 方法二：文件监控模式
```bash
# 启动文件监控（默认30秒间隔）
python watch_and_commit.py

# 自定义检查间隔
python watch_and_commit.py --interval 60

# 仅提交一次
python watch_and_commit.py --commit-once
```

### 方法三：Windows批处理脚本
双击 `auto_commit.bat` 文件，选择相应选项即可。

### 方法四：集成到Python脚本
```python
from git_utils import GitUtils, AutoGitContext, auto_git_commit

# 方法1：直接调用
GitUtils.auto_commit("更新配置文件")

# 方法2：使用装饰器
@auto_git_commit("数据处理")
def process_data():
    # 你的代码
    pass

# 方法3：使用上下文管理器
with AutoGitContext("文件操作"):
    # 你的代码
    # 代码块执行完成后会自动提交
    pass
```

## 配置说明

### 忽略文件规则
自动提交工具会智能忽略以下文件：
- Git相关文件（`.git/`）
- Python缓存文件（`__pycache__/`, `*.pyc`）
- 构建产物（`build/`, `dist/`）
- 日志文件（`*.log`）
- 临时文件（`*.tmp`, `*.temp`）
- IDE配置文件（`.vscode/`, `.idea/`）

### 提交消息格式
- 智能提交：`操作类型 - 时间戳`
- 例如：`打包exe文件 - 2025-11-26 15:30:45`

## 集成示例

### 构建脚本集成
```python
from git_utils import AutoGitContext

def build_project():
    with AutoGitContext("项目构建"):
        # 清理构建目录
        # 编译代码
        # 生成可执行文件
        # 函数执行完成后自动提交
```

### 开发工作流集成
```python
# 在开发过程中，可以启动文件监控
python watch_and_commit.py --interval 30

# 然后正常编写代码，工具会自动提交更改
```

## 注意事项

1. **安全性**：自动提交不会推送（push）到远程仓库，只提交到本地
2. **频率控制**：文件监控有最小提交间隔（60秒），避免过于频繁的提交
3. **文件过滤**：只会提交重要的源代码文件，忽略临时和构建文件
4. **手动控制**：任何时候都可以手动干预，使用 `git reset` 等命令

## 故障排除

### 常见问题

1. **"不是Git仓库"错误**
   - 确保在Git仓库目录下运行脚本
   - 运行 `git init` 初始化仓库

2. **"没有需要提交的更改"**
   - 这是正常提示，表示没有文件变化需要提交

3. **提交失败**
   - 检查Git配置：`git config --list`
   - 设置用户信息：
     ```bash
     git config user.name "你的名字"
     git config user.email "你的邮箱"
     ```

## 更新日志

- v1.0 (2025-11-26): 初始版本，支持基本自动提交功能
- 包含命令行工具、文件监控、批处理脚本等多种使用方式