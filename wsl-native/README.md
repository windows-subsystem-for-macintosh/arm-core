# WSM 开发基线

- 本机 x86-64：**[macOS Tahoe 26.6.2（25G83）](local/README.md)**。入口 `WSM-Local.cmd`，Intel 原生指令、Linux ABI 桥接。当前可验证命令行；桌面移植尚未完成。
- MateBook ARM64：保持现有独立 WSM 发行版和原有启动入口，不与本机 x86 版本混用文件。

## MateBook · WSM 原生 WSL 2

在 MateBook Windows 终端直接运行，无需开发机、SSH 或 Docker：

```powershell
wsl.exe -d WSM --exec /usr/local/bin/wsm --check
wsl.exe -d WSM --exec /usr/local/bin/wsm --hz 60
```

在 MateBook 浏览器打开 http://127.0.0.1:8081/ 手动登录。Ctrl+C 正常结束本次会话并保存日志。最长 30 分钟。可改为 --hz 120，表示目标刷新率，不是实测帧率。不要同时启动两次。仅在异常卡死时用 `wsl --terminate WSM`，这会中断发行版内所有任务。

开发机 D:\WSM 下原有六个 CMD 仍可使用；开发机的 Ubuntu-24.04 只运行 Python 调度和 SSH 转发，客体运行在 MateBook 的 WSM 中。开发机浏览器使用 http://127.0.0.1:18081/ 。要使用 G10 原生接收端，继续用 WSM-MateBook-120.cmd 启动。旧 v22/v24/v25 实验脚本及 Docker 专用诊断工具不是新启动入口。

## 开发基线：WSM 原生 + en0

ARM64 运行基线是 MateBook 的 WSM 发行版，不从 Docker 重新迁移。开发机仍用 Ubuntu-24.04 调度 SSH；MateBook 上的同名发行版不参与启动。旧版 macOS、iOS Docker 数据卷、关联容器、WSM 专用镜像和 G3 压缩快照已清理，不可由源码回滚恢复。

- 客体 /Library/LaunchDaemons/dev.wsm.network.plist 是一次性启动任务。等待 en0 就绪后读取实际网关，向 configd 发布 IPv4 和 DNS；正常运行一次后退出，不需要常驻进程。开发包在开机时同步 WSL /etc/resolv.conf 的 IPv4 DNS。没有使用外部公共 DNS，不改 Windows 网络配置，面板继续只监听回环。
- 在客体终端用 `launchctl print system/dev.wsm.network` 查看 last exit code，用 `scutil --nwi` 和 `scutil --dns` 检查 en0 和 DNS，用 `curl -I https://example.com` 验证端到端联网。宿主网络改变后请重新启动 WSM 会话。
- 不要用旧版 migrate.sh 或 retire.py 安装新机。这两个脚本只用于记录本机迁移和清理过程。迁移到新机请基于 WSM 导出文件，并另行准备本机 GPU 驱动和 DXC。

## 安装与数据

- 开发机在 D:\WSM 执行 `wsl -d Ubuntu-24.04 -- python3 -B wsl-native/install.py` 更新发行版内独立入口。该入口使用预装的紧凑渲染包；保留 MateBook 的 Windows Adreno 驱动和本机 DXC 目录。修改 ikernel 源码需要重新构建并更新匹配清单。
- 发行版存放在 MateBook 的 %LOCALAPPDATA%\WSM\Distro，客体在 /data，日志在 /root/wsm/logs。独立发行版运行 root 进程，不是安全沙箱。只运行可信客体。备份时先正常退出，再在 MateBook 用 `wsl --terminate WSM` 和 `wsl --export WSM X:\Backup\WSM.tar`（换成容量充足的私有路径）。导出包包含客体数据，不要公开分发。
- ROLLBACK.sh 对修改后的独立源码副本执行，回退至联网前的 WSL 版本，不改实机。若要撤销客体的启动项，必须先回退部署启动代码，再在已停止的客体上移除 dev.wsm.network.plist；不会恢复旧卷。
