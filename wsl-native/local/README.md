# WSM-Local · macOS Tahoe 26 / x86-64

开发基线：**macOS Tahoe 26.6.2，ProductBuildVersion 25G83，x86_64**。选用该版本的真实 Intel 切片。构建或运行失败不会自动切换到旧版本、模拟器或远端。

## 本机运行

在安装了 WSM-Local 的 Windows 机器上运行：

```powershell
.\WSM-Local.cmd --info
.\WSM-Local.cmd --check
.\WSM-Local.cmd run uname -m
.\WSM-Local.cmd run echo "WSM Tahoe"
```

`--check` 检查本机安装的发布文件和 11 个命令用例。命令只在 WSM-Local 的 Linux 文件系统中以普通用户运行。Intel 指令由本机 CPU 执行；ELF 重新链接、Linux ABI 适配不等于启动了 XNU。因而 `uname -srm` 显示 Linux 宿主。运行不需要 MacBook、Docker、指令模拟器或 SSH。

## 构建输入与边界

- 私有输入位于基线 Ubuntu-24.04 内（私有，不随仓分发） `~/wsm-x86/tahoe-26/25G83/input`。从获准的 MacBook 只读取得 30 个系统文件；没有复制用户目录。MacBook 自身是 ARM64，但这里取的是同一系统中包含的 Intel 切片和 x86_64 共享缓存。
- `inputs.sha256` 固定 11 个命令；`desktop.sha256` 固定两份 SystemVersion.plist、内核、boot.efi、dyld、ls、launchd、loginwindow、Finder、WindowServer，以及 Intel 共享缓存主文件、6 个分片、atlas 和 map。只分发源码和清单，不将 Apple 二进制、缓存或重新链接后的程序纳入源码包。
- `audit.py --baseline` 检查版本、构建号、哈希、桌面关键程序的 Intel 切片、EFI 格式和缓存中的关键库。它不证明整个根文件系统齐备。**桌面移植未完成**；`--desktop` 以 3 退出，不会启动替代环境。
- `native.py` 按绑定表和 LC_MAIN 重新链接选定的 Intel 程序，逐字节比较最终 ELF 的 .mac_text 和输入 Mach-O 的 __TEXT；`abi.c`、`stack.S` 提供本批命令所需的 ABI 接口。校验范围只涵盖所列命令和参数，不是完整 Darwin ABI。

## 复验与切换

在基线 Ubuntu-24.04 进入本目录（`wsl-native/local`）：

```bash
bash stage-inputs.sh
python3 -B test_tahoe.py -v
bash deploy.sh
```

首次导入时可给 stage-inputs.sh 传入已挂载的同版 macOS 根目录绝对路径。只按清单复制，不覆盖现有输入。使用 Python 3.12、GCC、GNU binutils、静态 glibc。部署时先校验并在独立发布目录测试，通过后才替换入口。上级目录的 ROLLBACK.sh 仅回滚源码副本，不更改发行版，不能恢复已经删除的历史镜像或程序。
