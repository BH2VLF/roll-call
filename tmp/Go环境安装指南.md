# Go语言环境安装指南

## 当前状态
系统中未检测到Go语言环境，需要安装后才能编译Go版本的点名软件。

## 安装步骤

### 方法一：使用官方安装包（推荐）

1. **下载Go语言**
   - 访问：https://golang.org/dl/
   - 下载Windows版本的安装包（.msi文件）

2. **安装步骤**
   - 运行下载的.msi文件
   - 按照向导完成安装
   - 默认安装路径：`C:\Go\`

3. **验证安装**
   ```cmd
   go version
   ```

### 方法二：使用包管理器

#### 使用Chocolatey
```powershell
# 安装Chocolatey（如果未安装）
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# 安装Go
choco install golang
```

#### 使用Scoop
```powershell
# 安装Scoop（如果未安装）
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
irm get.scoop.sh | iex

# 安装Go
scoop install go
```

## 环境配置

### 1. 设置GOPATH（可选）
```cmd
# 设置工作目录
setx GOPATH "%USERPROFILE%\go"
```

### 2. 添加到PATH环境变量
安装程序通常会自动添加，如需手动添加：
```cmd
# 添加到系统PATH
setx PATH "%PATH%;C:\Go\bin"
```

## 编译Go版本点名软件

### 1. 下载依赖
```cmd
cd d:\编程\点名软件
go mod tidy
```

### 2. 编译程序
```cmd
go build -o roll_call_app.exe roll_call_app.go pi_star_client.go
```

### 3. 运行程序
```cmd
.\roll_call_app.exe
```

## 替代方案

如果暂时不想安装Go环境，可以使用以下方案：

### 方案一：继续使用Python版本
原有的Python版本功能完整，可以直接使用。

### 方案二：在线编译服务
使用在线Go编译服务（如Go Playground的扩展服务）编译后下载可执行文件。

### 方案三：预编译版本
联系开发者获取预编译的Windows版本。

## 故障排除

### 常见问题

1. **"go不是内部或外部命令"**
   - 检查Go是否安装成功
   - 检查PATH环境变量是否包含Go的bin目录

2. **依赖下载失败**
   ```cmd
   # 设置代理
   go env -w GOPROXY=https://goproxy.cn,direct
   go env -w GOSUMDB=sum.golang.google.cn
   ```

3. **编译错误**
   - 确保所有依赖文件存在
   - 检查Go版本兼容性（需要Go 1.21+）

## 联系支持

如果遇到安装问题，可以：
1. 查看Go官方文档：https://golang.org/doc/install
2. 在Go社区寻求帮助
3. 联系项目维护者

## 注意事项

- Go语言版本需要Go 1.21或更高版本
- 编译后的程序为原生可执行文件，无需额外运行时环境
- 程序大小约为10-20MB，比Python版本小很多