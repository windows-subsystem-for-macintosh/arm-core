# WSM 原生基线（wsl-native）

ARM64 WSM 发行版的公开基线工具与变更记录。参考机型完整启动路线见 [docs/WSM-tech-route-matebook.md](../docs/WSM-tech-route-matebook.md)；仓库总览见 [arm-core README](../README.md)。

## 发行版形态

- 发行版存放在目标机 `%LOCALAPPDATA%\WSM\Distro`，客体在 `/data`，日志在 `/root/wsm/logs`。独立发行版运行 root 进程，不是安全沙箱；只运行可信客体。
- 启动入口（在目标机 Windows 终端直接运行，无需额外调度机、SSH 或 Docker）：

  ```powershell
  wsl.exe -d WSM --exec /usr/local/bin/wsm --check
  wsl.exe -d WSM --exec /usr/local/bin/wsm --hz 60
  ```

  在目标机浏览器打开 http://127.0.0.1:8081/ 手动登录。Ctrl+C 正常结束本次会话并保存日志；最长 30 分钟。`--hz` 为目标刷新率，不是实测帧率。不要同时启动两次。仅在异常卡死时用 `wsl --terminate WSM`，这会中断发行版内所有任务。
- 备份：先正常退出，再执行 `wsl --terminate WSM` 与 `wsl --export WSM <容量充足的私有路径>`。导出包包含客体数据，不要公开分发。

## 基线变更记录

- `baseline-network/`、`baseline-tahoe/`、`baseline-wsl/`：分层变更记录（DIFF_FILE.patch、ROLLBACK.sh、verify.py 等）。
- `ROLLBACK.sh` 对修改后的独立源码副本执行，回退至联网前的 WSL 版本，不改实机。若要撤销客体的启动项，必须先回退部署启动代码，再在已停止的客体上移除 `dev.wsm.network.plist`；不会恢复旧卷。
- 客体 `/Library/LaunchDaemons/dev.wsm.network.plist` 是一次性启动任务：等待 en0 就绪后读取实际网关，向 configd 发布 IPv4 和 DNS；正常运行一次后退出，不需要常驻进程。开发包在开机时同步 WSL `/etc/resolv.conf` 的 IPv4 DNS。没有使用外部公共 DNS，不改 Windows 网络配置，面板继续只监听回环。
- 在客体终端用 `launchctl print system/dev.wsm.network` 查看 last exit code，用 `scutil --nwi` 和 `scutil --dns` 检查 en0 和 DNS，用 `curl -I https://example.com` 验证端到端联网。宿主网络改变后请重新启动 WSM 会话。

## 工具

- `install.py`：向目标发行版安装独立启动入口（使用预装的紧凑渲染包；保留目标机的 Windows Adreno 驱动和本机 DXC 目录）。要求可通过 SSH 到达的目标设备，以及来自 [metald3d-graphics](https://github.com/windows-subsystem-for-macintosh/metald3d-graphics) 的 `launch_wsl` 模块（`gpu-ops/g3/v26`）。修改 ikernel 源码需要重新构建并更新匹配清单。
- `verify.py` / `test_baseline.py`：基线校验；会写出 `VERIFICATION.txt` 并再生变更记录（二者属验证产物，不作 git 跟踪）。
- `local/`：x86-64 侧的配套笔记与脚本（abi.c、audit.py、baseline.py、deploy.sh 等）。
- `migrate.sh` / `retire.py`：参考机历史迁移与清理的记录脚本，不用于安装新机。迁移到新机请基于 WSM 导出文件，并另行准备本机 GPU 驱动和 DXC。