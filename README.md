# 点名软件（Roll Call）

业余无线电台网点名工具，包含 **Windows 主控端**、**轻量 P2P 中继**、**手机点名/报名网页** 和 **Android WebView 客户端**。适用于数字台网、模拟台网的日常点名、场次报名、记录导出与多设备同步。

- 主控端版本：v2.35
- 中继版本：v1.52
- Android 客户端：v0.01
- 开发与版权：BH2VLF（bytsly@qq.com）

## 功能概览

### Windows 主控端（Tkinter）

- 台网信息：台网场次、主控呼号、主控密码、起始名次、数字/模拟台网切换
- 呼号录入：自动匹配本地呼号库，填充 QTH、设备、功率、天馈参数、接入方式
- 城市选择：按省份/城市/区县或拼音检索，自动生成 QTH
- 对讲机库：按品牌、型号选择设备，支持最近使用和自定义型号
- 记录列表：最新记录置顶、名次倒序显示，支持原位修改普通记录与主控行、设置起始名次
- 记录修改：选中行退回输入栏，原行仅保留名次；回车后更新原行，确认时间使用提交时间
- 输入辅助：回车、Tab 或鼠标切换到点名输入框时，已有文字自动全选，便于直接替换
- 悬浮帮助：鼠标停留在按钮、输入框、记录表等控件上时，在指针附近显示对应操作说明
- 表单导出：PDF、Word（DOCX）、CSV、JPEG
- 历史管理：历史点名查询（日期范围、台网/主控模糊查询）、导出查询结果、清空历史
- 抓取盒子：连接 Pi-Star，按呼号/时隙/最短通话时长/时间窗口抓取通话记录
- 手机记录：轮询中继上的手机点名记录，自动插入记录列表顶部
- P2P 同步：局域网发现、UDP 打洞、中继信箱兜底，增量同步呼号、记录、设备库
- 主库同步：`master_call_sign_library.db` 登录时并入本地库；`call_sign_library` 与中继持续汇聚
- 客户端更新：从更新服务器检查并下载新版本
- 管理员密码：支持修改本机管理员密码
- 隐藏功能：连续点击主界面底部“版权及开发 BH2VLF”6 次，可显示或隐藏“修改管理员密码”和“抓取参数”按钮

### 手机点名网页（`/mobile_roll_call`）

- 显示当前名次与下一位提交的名次
- 提交呼号、QTH、设备、功率、天馈、接入方式后点名
- 场次设置主控密码后，**提交点名**和**结束点名**都必须输入正确密码
- 结束点名后可返回首页；支持导出 CSV
- Android App 只是 WebView 外壳，网页更新后无需重新安装 APK

### 场次报名网页（`/signup`）

- 展示开放/已关闭场次、开始时间、已报名人数与容量、主控、说明
- 在线报名：呼号查询后自动填充 QTH 与设备信息
- 场次卡片只显示报名人数，不公开报名人员明细
- 电脑端重新确认台网时自动关闭上一场并创建新场次

### 轻量中继（`RELAY/relay_server.py`）

仅依赖 Python 标准库，单文件可运行：

- HTTP 服务（默认 4570）：
  - 设备注册、互相发现、UDP 打洞协助
  - 离线信箱：跨网直连失败时转发增量数据
  - 主库汇聚：呼号库统计、版本、快照、增量同步
  - 手机点名、场次报名、记录导出与删除校验
  - 主数据库查询：列表与搜索
- TCP 服务（默认 46001）：MMDVM 更新软件的联系人修改历史中继，节点上线时补齐
- 支持访问令牌、静默/详细日志、独立数据库文件

### Android 客户端（`ANDROID_APP`）

- WebView 加载中继的手机点名页
- 首次启动填写中继地址，例如 `http://192.168.1.100:4570`
- 菜单可修改服务器地址、刷新页面
- 允许局域网明文 HTTP，支持启动页与返回键导航

## 系统组成

```text
┌─────────────────────┐        HTTP 4570        ┌─────────────────────┐
│  Windows 主控端      │ ───────────────────────▶ │  轻量中继            │
│  roll_call_app.py   │  手机记录 / 报名场次 /   │  relay_server.py    │
│  Tkinter + SQLite   │  主库汇聚 / P2P 信箱     │  SQLite             │
└─────────┬───────────┘                         └──────────┬──────────┘
          │ UDP 4571 / HTTP 4572                            │
          │ P2P 增量同步                                     │ HTTP / TCP 46001
          ▼                                                 ▼
┌─────────────────────┐                         ┌─────────────────────┐
│  其他主控端/客户端    │                         │ 手机浏览器 / APK     │
│  p2p_sync.py        │                         │ 点名、报名、CSV 导出  │
└─────────────────────┘                         └─────────────────────┘
```

## 目录结构

```text
点名软件/
├─ roll_call_app.py              # Windows 主控端入口
├─ requirements.txt              # 主控端依赖
├─ app_config.ini                # 主控端配置
├─ call_sign_history.db          # 主控端运行数据库（首次运行生成）
├─ master_call_sign_library.db   # 呼号主库（可选，登录时同步到本地）
├─ p2p_sync.py                   # P2P 增量同步引擎
├─ master_library_sync.py        # 呼号库与中继汇聚同步
├─ client_updater.py             # 客户端更新模块
├─ chinese_call_sign_database.py # 呼号库工具
├─ city_data.pkl                 # 城市/QTH 数据
├─ tools/
│  └─ pi_star_http_test.py       # Pi-Star 抓取盒子
├─ 点名软件_最终版.spec           # PyInstaller 打包配置
├─ build_final_exe.py            # 打包脚本
├─ git_utils.py                  # 打包辅助 Git 工具
├─ 001.ico / 001.jpg             # 程序与快捷方式图标
├─ RELAY/
│  ├─ relay_server.py            # 中继服务
│  ├─ relay_server.spec          # 中继打包配置
│  ├─ start_relay.bat            # 启动最新 relay_server_v*.exe
│  ├─ mobile_roll_call.html      # 手机点名页
│  ├─ signup.html                # 场次报名页
│  ├─ relay_data.db              # 中继数据库（运行时生成）
│  └─ relay.token                # 中继访问令牌（不要提交到仓库）
└─ ANDROID_APP/                  # Android WebView 客户端
   ├─ build.gradle
   ├─ settings.gradle
   ├─ gradle.properties
   └─ app/src/main/
```

## 环境要求

- Windows 10/11
- Python 3.9+（含 tkinter，官方安装包默认自带）
- 主控端依赖：

```bash
pip install -r requirements.txt
```

主要运行依赖：requests、reportlab、Pillow、python-docx、beautifulsoup4（`requirements.txt` 中的 matplotlib、numpy、pandas 为历史保留项，运行时不使用）。

- 中继端无需第三方库，Python 3.8+ 标准库即可
- Android 构建需要 Android Studio（AGP 8.7.3、compileSdk 35、minSdk 21）

## 快速开始

### 1. 启动中继

```bash
python RELAY/relay_server.py --host 0.0.0.0 --port 4570 --db RELAY/relay_data.db
```

也可直接运行 `RELAY/start_relay.bat`（自动使用目录下最新的 `relay_server_v*.exe`），或单独启动 46001 联系人中继：

```bash
python RELAY/relay_server.py --mmdvm-port 46001
```

### 2. 启动主控端

```bash
python roll_call_app.py
```

首次运行会创建 `call_sign_history.db` 并弹出使用协议。

### 3. 配置台网与场次

1. 在主界面“台网信息”填写台网场次、主控呼号、主控密码（可选）
2. 选择数字台网/模拟台网，按需设置起始名次
3. 点击“确认”后，主控端连接中继并自动创建报名场次

### 4. 手机访问

- 场内报名：`http://<中继IP>:4570/signup`
- 手机点名：`http://<中继IP>:4570/mobile_roll_call`
- Android App：首次启动填写 `http://<中继IP>:4570`，程序会自动补全为手机点名页

### 5. 点名与导出

1. 在“输入信息”录入呼号，自动匹配呼号库与城市
2. 按回车提交后，记录进入列表顶部，名次按倒序显示
3. 选中普通记录或主控行并点击“修改”，内容退回输入栏；修改后按回车更新原行并保留名次
4. 需要时点击“生成表单”，导出 PDF / DOCX / CSV / JPEG
5. 手机端提交的记录通过“刷新手机记录”或后台轮询同步到主控端

## 配置说明

### 主控端 `app_config.ini`

| 段 | 键 | 说明 |
|---|---|---|
| `[Settings]` | `skip_agreement` | 是否跳过使用协议 |
| `[Settings]` | `api_base_url` | 内部接口地址（兼容保留项） |
| `[P2P]` | `enabled` | 是否启用 P2P 同步 |
| `[P2P]` | `device_name` | 本机显示名称 |
| `[P2P]` | `relay_url` | 中继地址，例如 `http://127.0.0.1:4570` |
| `[P2P]` | `relay_token` | 中继访问令牌，需与中继一致 |
| `[P2P]` | `udp_port` / `http_port` | 局域网发现与直连同步端口 |
| `[P2P]` | `sync_interval` | 同步间隔（秒） |
| `[P2P]` | `device_id` | 本机唯一标识，由程序生成 |
| `[GrabBox]` | `last_host` | 上次连接的 Pi-Star 地址 |
| `[GrabBox]` | `min_duration` | 最短通话时长（秒） |
| `[GrabBox]` | `window_minutes` | 抓取时间窗口（分钟） |
| `[Signup]` | `master_password` | 手机点名/结束点名的台网主控密码 |

首次部署请修改主控密码，并妥善保管 `relay.token`；不要将令牌、数据库和截图提交到公开仓库。

### 中继启动参数

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--host` | `0.0.0.0` | 监听地址 |
| `--port` | `4570` | HTTP 端口 |
| `--db` | `RELAY/relay_data.db` | 中继数据库 |
| `--token` | 环境变量 `P2P_RELAY_TOKEN` | 可选访问令牌 |
| `--mmdvm-port` | `46001` | 联系人中继端口，`0` 表示关闭 |
| `--mmdvm-history` | `5000` | 联系人修改历史条数上限 |
| `--quiet` / `--verbose` | 关 | 静默 / 详细日志 |

### 手机与报名地址

| 地址 | 用途 |
|---|---|
| `/` | 跳转到手机点名页 |
| `/signup` | 场次报名 |
| `/mobile_roll_call` | 手机点名 |
| `/api/mobile/rank` | 查询当前名次 |
| `/api/mobile/records` | 查询手机点名记录 |

## 数据与同步

### 数据库

| 文件 | 用途 | 主要表 |
|---|---|---|
| `call_sign_history.db` | 主控端业务库 | `call_signs`、`roll_call_records`、`call_sign_library`、`walkie_talkies`、`p2p_tombstones`、`admin` |
| `master_call_sign_library.db` | 呼号主库 | `call_sign_library`、`walkie_talkies` |
| `RELAY/relay_data.db` | 中继库 | `devices`、`mailbox`、`mmdvm_updates`、`master_call_signs`、`library_meta`、`mobile_batches`、`mobile_records`、`signup_sessions`、`signup_entries`、`device_catalog` |

### P2P 同步

- 同步范围：呼号库、点名记录、设备库、主呼号库表
- 局域网：UDP 广播发现后 HTTP 直连同步
- 跨网：中继协助 UDP 打洞，失败时走信箱转发
- 冲突策略：最后修改胜出（毫秒时间戳，相同则 `device_id` 较大者胜）
- 删除策略：`p2p_tombstones` 墓碑表防止旧数据复活

### 主库汇聚

- 主控端启动后立即与中继双向同步一次，之后按间隔持续同步
- 上传本地修改并拉取其他设备上传的修改，冲突规则同为 LWW

## 中继 API 简表

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/peers` | 在线设备列表 |
| POST | `/api/register` | 设备注册 |
| POST | `/api/punch` | 打洞协助 |
| GET/POST | `/api/mailbox` | 离线信箱读写 |
| POST | `/api/mailbox/ack` | 信箱确认 |
| GET | `/api/library/stats` | 主库统计 |
| GET | `/api/library/version` | 主库版本 |
| GET | `/api/library/snapshot` | 主库快照 |
| POST | `/api/library/sync` | 主库增量同步 |
| GET | `/api/master_database/list` | 主数据库列表 |
| GET | `/api/master_database/search` | 主数据库搜索 |
| POST | `/api/mobile/batch` | 开启手机点名批次 |
| POST | `/api/mobile/batch/close` | 关闭手机点名批次 |
| POST | `/api/mobile/batch/rank` | 电脑端同步下一位名次（只前进不回退） |
| GET | `/api/mobile/rank` | 当前名次 |
| GET | `/api/mobile/records` | 手机点名记录 |
| POST | `/api/mobile_roll_call` | 提交手机点名（可校验主控密码） |
| POST | `/api/mobile_roll_call/delete_tables` | 删除手机点名数据（校验主控密码） |
| GET | `/api/mobile_roll_call/check_data_before_delete` | 删除前检查批次数据 |
| GET | `/api/mobile_roll_call/export_csv` | 导出手机点名 CSV |
| GET | `/api/signup/sessions` | 场次列表 |
| POST | `/api/signup/sessions` | 创建场次 |
| POST | `/api/signup/sessions/close` | 关闭场次 |
| GET | `/api/signup/lookup` | 报名呼号查询 |
| GET | `/api/signup/options` | 报名选项 |
| POST | `/api/signup/entry` | 提交报名 |

## 打包

### Windows 主控端

```bash
pip install pyinstaller
python -m PyInstaller --clean --noconfirm 点名软件_最终版.spec
```

输出：`dist/点名软件_v2.35.exe`。版本号需同时修改 `roll_call_app.py` 的 `CLIENT_VERSION` 与 spec 中的 `name`。

### 中继

```bash
cd RELAY
python -m PyInstaller --clean --noconfirm relay_server.spec
```

输出：`RELAY/relay_server_v1.52.exe`，HTML 页面会一并打包。

### Android

用 Android Studio 打开 `ANDROID_APP`，或使用已配置的 Gradle 构建：

```bash
gradle assembleDebug
```

输出 APK 在 `ANDROID_APP/app/build/outputs/apk/`。修改网页后无需重新打包 APK。

## 安全与限制

- 中继默认面向局域网明文 HTTP，不建议直接暴露到公网；如需公网使用，请置于 HTTPS 反向代理之后并启用 `--token`
- `RELAY/relay.token`、`app_config.ini` 中的令牌和主控密码不要提交到公开仓库
- 中继数据库与主控数据库均为 SQLite，部署前请定期备份
- 手机端密码只用于保护点名与结束点名操作，不能替代网络层访问控制
- 抓取盒子与客户端更新依赖外部网络，超时或证书错误时请检查网络环境

## 版本记录

- **主控端 v2.35**：使用说明补充连续点击底部版权 6 次显示或隐藏管理按钮的彩蛋说明
- **主控端 v2.34**：点名输入框获得焦点时自动全选已有文字；新增覆盖主界面及弹窗的全局悬浮帮助
- **主控端 v2.33**：主列表“删除选中”改为“修改”，支持普通记录与主控行原位编辑，保留名次并刷新确认时间；接入方式获得焦点时自动全选
- **主控端 v2.31**：电脑端点名及记录调整后同步下一位名次到中继，网页端更快显示最新点名进度
- **主控端 v2.3**：台网信息改为“台网场次”；手机同步记录最新置顶；统一 001 图标；重新打包
- **中继 v1.4**：手机点名与结束点名增加主控密码校验；报名场次卡片隐藏报名人员明细；新增中继启动脚本与 Android 客户端源码
- **Android v0.01**：WebView 外壳，支持服务器地址配置与刷新

## 许可

本项目使用 ISC 风格许可，允许自由使用、修改和分发，软件按“现状”提供、不附带任何担保。详见 [LICENSE](LICENSE)。

Copyright (C) 2025 by BH2VLF, bytsly@qq.com
