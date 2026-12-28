**目标是在华为 MateBook E Go（骁龙 8cx Gen 3）上，从 Windows 11 ARM64 启动 WSL2 中的 iDroid，进入可操作的 macOS 桌面。** 首次验收要求能登录、打开 Finder、用键鼠操作、写入文件，并在停止和重新启动后读回该文件。GPU 加速单独验收。

2026 年 12 月 24 日 · 技术验证方案 · 目标机尚未实测。WSM 是本项目的简称。只覆盖 ARM64，所有命令均标明执行位置。

# 1　先确定需要开发的部分

[iDroid 上游说明](https://github.com/tiann/iDroid)列出了实验性的 macOS 27.2.1（M1 MacBook Air），其 Android 应用具备 macOS 登录流程。[Linux Dockerfile](https://github.com/tiann/iDroid/blob/main/Dockerfile) 的默认设备却是 iPhone14,7。**最先要验证的是 Linux 启动器能否完整选择 Mac 配置、准备系统卷并输出图形。** 仅修改设备字符串还不足以确认这三项。

[ikernel 架构](https://github.com/tiann/iDroid/blob/main/docs/architecture.md)利用 Linux 进程运行 ARM64 用户程序，通过 seccomp 接管系统调用，在用户态实现 Mach IPC、BSD 和部分 IOKit 接口。WSL2 提供 Linux 内核，首版无需额外的 XNU 内核、嵌套虚拟化或 GPU 直通。

```text
Windows 11 ARM64   浏览器、键鼠、可选的 SSH 管理入口
  └─ WSL2 / Ubuntu ARM64
       ├─ Docker Engine → iDroid Linux 启动器 → ikernel
       │                                       └─ macOS 用户空间
       │                                          launchd → 图形登录 → Finder
       └─ 显示与输入 → Web Viewer → Windows 浏览器
          后续可选 → GPU 代理 → Windows ARM64 渲染进程 → Vulkan
```

图中的 Web Viewer 已用于上游 iOS 示例。macOS 的帧输出、键鼠接入和 Windows GPU 代理都需要单独验证。

# 2　在 MateBook 上建立可复现的基线

## 2.1　Windows PowerShell

先记录实机信息。截图中的账户目录为 HUAWEI，尚未确认物理内存、系统版本、驱动版本或 WSL 发行版名称。后续以实际输出为准。

```powershell
Get-CimInstance Win32_ComputerSystem | Select-Object Model,TotalPhysicalMemory
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,BuildNumber,OSArchitecture
Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion
Get-PSDrive -Name C
wsl.exe --version
wsl.exe --list --verbose
```

若尚未安装 WSL，使用管理员 PowerShell 执行下列安装命令，按提示重启并首次打开 Ubuntu 创建用户。已有 ARM64 WSL2 发行版可以复用，先确认列表中的 VERSION 为 2。[微软 WSL 安装说明](https://learn.microsoft.com/windows/wsl/install)

```powershell
wsl.exe --list --online
wsl.exe --install -d Ubuntu-24.04
```

## 2.2　MateBook 的 Ubuntu 终端

以下 Linux 命令均在目标机执行。源码和工作文件放到 Linux 主目录。先记录资源，再决定是否调整内存。

```bash
mkdir -p ~/wsm/logs
cd ~/wsm
{
  uname -rm
  getconf PAGE_SIZE
  grep -m1 '^Features' /proc/cpuinfo
  grep -E 'Seccomp|NoNewPrivs' /proc/self/status
  free -h
  df -h "$HOME"
  ls -l /dev/dxg /dev/dri 2>&1
} | tee logs/host.txt
```

**继续条件**　架构为 aarch64，Features 包含 atomics。按上游 Docker 示例使用 Linux 5.13 或更新版本，给 Docker 至少 8 GB 可用内存。Seccomp 显示 0 仅说明当前进程没有活动过滤器。缺少 paca、pacg 或 /dev/dxg 时记录现象，继续验证无硬件加速的路径。

**磁盘预算**　上游 iOS Docker 示例约需 40 GB，macOS 设备配置标注 65 GB。若两套环境同时保留，建议预留 120–140 GB，并检查 Docker 实际数据盘的可用空间。此数值包含实验余量，尚未测量本机峰值。

若确认整机有 16 GB 且默认配额不足，可将下面两项合并到 Windows 用户目录的 `.wslconfig`，保留已有设置。先保存所有 WSL 工作，再执行 `wsl.exe --shutdown`，重新打开 Ubuntu 复查 `free -h`。这会停止所有 WSL 发行版。恢复时撤销这两项并再次停止 WSL。[WSL 配置说明](https://learn.microsoft.com/windows/wsl/wsl-config)

```ini
[wsl2]
memory=10GB
swap=8GB
```

# 3　先跑通官方 iOS 示例

在 Ubuntu 中使用一个 Docker 引擎。已有可用引擎时沿用原配置。没有引擎时按 [Docker Engine 官方 Ubuntu 安装指南](https://docs.docker.com/engine/install/ubuntu/) 安装 ARM64 版本。以下示例假设当前用户能执行 docker，若使用需要提权的本机引擎，请统一使用 sudo docker。

```bash
cd ~/wsm
docker info --format '{{.Architecture}} {{.MemTotal}} {{.DockerRootDir}}'
docker run --rm hello-world
docker pull --platform linux/arm64 ghcr.io/tiann/idroid:latest
docker image inspect ghcr.io/tiann/idroid:latest \
  --format '{{index .RepoDigests 0}}' | tee logs/ios-image.txt
docker run -d --name wsm-ios --platform linux/arm64 \
  --security-opt seccomp=unconfined \
  -p 127.0.0.1:8080:8080 \
  -v wsm-ios-data:/data "$(cat logs/ios-image.txt)"
docker logs -f wsm-ios
```

首次启动会下载并准备 iOS 固件，确认网络、磁盘和软件许可条件后再执行。上游示例放宽了该容器的默认 seccomp 限制。只在可信镜像和独立数据卷上使用，保留本机回环绑定，不挂载个人目录或 Docker 控制套接字。

在 MateBook 的 Windows 浏览器打开 [http://127.0.0.1:8080，进入主屏并操作设置。Ctrl+C](http://127.0.0.1:8080，进入主屏并操作设置。Ctrl+C) 仅退出日志跟踪。执行以下命令验证重启和持久化，最后停止 iOS 容器释放资源。

```bash
docker logs wsm-ios > ~/wsm/logs/ios-first.log 2>&1
docker inspect -f '{{.State.Status}} OOM={{.State.OOMKilled}} exit={{.State.ExitCode}}' wsm-ios
docker restart wsm-ios
# Check the viewer again before stopping it.
docker stop wsm-ios
```

**验收**　两次启动均有动态画面和输入反馈，第二次无需重新准备固件。此时可以确认基础运行环境可用。macOS 用户空间兼容性仍待验证。后续复测用 `docker start wsm-ios`，不要重复创建同名容器。

# 4　把 macOS 启动流程移到 WSL2

这是需要读源码和可能修改代码的阶段。先检查实际镜像和源码，确认上游是否已经补齐 Linux 的 Mac 启动入口。镜像摘要与源码提交要分别记录，不能假定两者一一对应。

```bash
cd ~/wsm
git clone https://github.com/tiann/iDroid.git
cd iDroid
git rev-parse HEAD | tee ../logs/idroid-commit.txt
git switch -c wsm-arm64
git grep -nEi 'macbookair|macos|IDROID_DEVICE|fwprep|ikernel' \
  -- Dockerfile docker app scripts tools/fwprep > ../logs/boot-map.txt
head -n 80 ../logs/boot-map.txt
docker run --rm --network none --entrypoint /bin/sh \
  "$(cat ../logs/ios-image.txt)" \
  -c 'cat /opt/idroid/docker/entrypoint.sh' > ../logs/image-entrypoint.sh
```

## 4.1　对齐固件和启动参数

1. 从 app 目录查找 M1 MacBook Air 对应的系统配置，记录设备标识、系统版本、构建号、固件清单与数据卷初始化逻辑。以该提交中的配置为准。

2. 对照 `docker/fetch-firmware.py`、`docker/entrypoint.sh` 和 `tools/fwprep`。逐项确认下载器能选择对应的 Mac 固件，准备工具能找到系统卷、dyld 共享缓存、启动程序和可写 Data 目录。若某一环节写死 iPhone，先修该环节。

3. 比较应用端启动 ikernel 的参数、环境变量和必需组件。把 Mac 专用逻辑提取到 Linux 启动入口，保留现有 iOS 默认值。若依赖 Xcode 构建的组件，先确认上游是否提供匹配产物。只有这台 WOA 设备时，缺少必需产物应单列为构建阻塞。

4. 为 macOS 使用独立的 `wsm-macos-data` 卷。启动前打印选择的系统、版本、设备、根目录和显示模式。发现回退到 iPhone 时立即停止，避免下载错误固件。只使用有权使用的系统文件，不把固件或密钥提交到仓库。

## 4.2　为改造后的镜像定义启动命令

以下 `WSM_PROFILE=macos` 是建议新增的启动器接口。先在自己的分支实现读取该变量、选择上游 Mac 配置及异常退出，再运行下面的命令。原版镜像没有经过这一验证。若上游已有等效参数，直接采用其原生接口。

```bash
cd ~/wsm/iDroid
git diff --check
docker build --platform linux/arm64 -t wsm-idroid:mac-dev .
docker run -d --name wsm-mac --platform linux/arm64 \
  --security-opt seccomp=unconfined \
  -e WSM_PROFILE=macos -v wsm-macos-data:/data \
  -p 127.0.0.1:8081:8080 wsm-idroid:mac-dev
docker logs -f wsm-mac
```

## 4.3　逐段验收桌面

**系统启动**　记录 ikernel 进入 dyld、launchd 启动及首个失败服务。用 `docker top wsm-mac` 辅助排查，宿主进程名可能只显示 ikernel，需结合 Guest 日志确认。

**图形登录**　确认 WindowServer 和 loginwindow 持续运行。先在 Linux 侧确认画面缓冲区有更新，再从 Windows 访问 [http://127.0.0.1:8081。若](http://127.0.0.1:8081。若) Web Viewer 仅实现手机画面和触摸，需要补接 Mac 的帧尺寸、行跨度、像素格式、鼠标坐标及键盘事件。先尝试 1280×800，前提是显示端支持该模式。

**用户会话**　按上游 Mac 配置登录。确认 Finder 和 Dock 可交互，在用户目录创建测试文件，执行 `docker restart wsm-mac`，重新登录后检查文件。建议连续冷启动三次，每次记录首帧、可登录、Finder 可操作三个时间点。

**软件绘制失败时**　若日志明确显示合成器依赖 Metal 设备，提前做最小渲染后端验证。仅注册虚拟设备或返回成功无法证明实际提交过一帧。

# 5　按故障现象定位

- **没有页面**　先查容器退出状态、端口映射和 Linux 内部的 HTTP 响应。如果 WSL 内能访问而 Windows 不能，检查 localhost 转发和端口占用。

- **能打开页面但一直黑屏**　依次检查 WindowServer 是否重启、帧计数是否增加、浏览器是否收到更新。若帧持续更新但颜色错乱，检查像素格式和行跨度。

- **进程崩溃**　记录首个 SIGILL、未处理的 SIGSYS 或未实现的 Mach/IOKit 请求及调用进程。ikernel 会主动利用 seccomp 捕获调用，单独观察到 SIGSYS 不足以判定故障。

- **退出码 137**　结合 OOMKilled 和内核日志确认内存不足。若属实，先停止另一套容器，降低分辨率并复核实际内存配额。

- **重启又进入初始化**　检查 /data 卷和 Data 目录映射。保留旧卷，不执行删除卷、注销 WSL 发行版或清空 Docker 数据的命令。

```bash
cd ~/wsm
name=wsm-mac   # use wsm-ios for the baseline
docker ps -a
docker port "$name"
docker inspect -f '{{json .State}}' "$name"
docker stats --no-stream "$name"
docker logs --timestamps "$name" > "logs/$name-$(date +%Y%m%d-%H%M%S).log" 2>&1
curl --max-time 5 -I http://127.0.0.1:8081/
sudo dmesg | tail -n 60
```

上面的 HTTP 检查针对 macOS。排查 iOS 时将端口换成 8080。日志对外分享前删除账户、令牌和设备标识。

# 6　验证 Adreno 690 的加速路径

先在 WSL 内运行 `vulkaninfo --summary`，再用 Windows ARM64 版本的 Vulkan 探测工具记录设备名、驱动和扩展。两侧结果分开保存。出现 /dev/dxg 只能说明存在接口，软件适配器也能返回 Vulkan 设备。

**先验证渲染，再决定部署位置。** 从 [iDroid GPU 文档](https://github.com/tiann/iDroid/blob/main/gpu/README.md) 和 `gpu/sources.lock` 取匹配的 [reims-vgpu](https://github.com/steelbrain/reims-vgpu) 版本。在可用的后端上跑一次计算读回和离屏纹理绘制，核对输出与 GPU 活动。WSL 的 Vulkan 路径若能通过，优先让两个进程留在 Linux，保留 Unix Socket 和共享内存。

若 WSL 的 Vulkan 能力不足，先独立验证 Windows ARM64 构建与实际 Adreno 驱动。成功后再实现 Linux 代理，按资源 ID 转发创建、上传、批量提交、完成通知和释放操作。第一版允许显式复制。Linux 文件描述符无法直接交给 Windows 进程使用，需单独设计内存和同步协议。Android 的 AHardwareBuffer 显示路径也需替换。

**通过标准**　同一分辨率、同一组 Finder 操作下对比软件和硬件路径，记录帧时间中位数及 P95、CPU 占用、GPU 活动和内存峰值。先完成 10 分钟交互测试，再考虑高分辨率、剪贴板和独立窗口。尚无该机帧率承诺。

# 附录　从开发机 WSL 远程操作

SSH 可选。截图中的 Install.ps1 在解析阶段即失败，中文乱码提示可能存在编码问题。先将原脚本另存为 UTF-8 带 BOM，用下面的命令只检查语法。若仍报错，检查首个错误之前的引号，尤其是中文字符串。

```powershell
Set-Location "$env:USERPROFILE\Desktop\WOA-OpenSSH"
$tokens = $null
$errors = $null
[void][System.Management.Automation.Language.Parser]::ParseFile(
    (Resolve-Path .\Install.ps1).Path, [ref]$tokens, [ref]$errors)
$errors | Format-List Message,Extent
Get-Service sshd -ErrorAction SilentlyContinue
```

只有语法检查无错误、核对公钥和目标账户后才运行安装脚本。默认管理员授权文件由管理员组共享。优先使用专门的普通开发账户和其个人公钥文件，防火墙仅允许可信来源。确保该 Windows 账户已注册目标 WSL 发行版。[微软 OpenSSH 公钥说明](https://learn.microsoft.com/windows-server/administration/openssh/openssh_keymanagement)

在开发机 WSL 中将下面的示例账户和地址换成实值。首次连接先与 MateBook 上的 SSH 主机密钥指纹核对，再测试免密。远程访问 Viewer 时使用 SSH 隧道。

```bash
ssh user@192.168.1.20
# After verifying the host key, exit and test public-key login.
ssh -o BatchMode=yes user@192.168.1.20 'wsl.exe --list --verbose'
ssh -N -L 18081:127.0.0.1:8081 user@192.168.1.20
```

隧道保持运行时，在开发机打开 [http://127.0.0.1:18081。若本机已经能操作桌面，SSH](http://127.0.0.1:18081。若本机已经能操作桌面，SSH) 故障只影响远程访问。

# 交付记录

每次验证保留 Windows 构建号、GPU 驱动、WSL 内核、内存上限、镜像摘要、源码提交、固件版本、启动日志和截图。记录最后成功阶段与第一个可复现错误。首次交付以三次可重复进入 Finder、键鼠可用和文件持久化为准。
