# WSM · arm-core

[English](#english) · [中文](#中文)

---

## English

The **ARM64 core** of [WSM (Windows Subsystem for Macintosh)](https://github.com/windows-subsystem-for-macintosh).

This repository owns the ARM64 baseline of the project:

- A standalone WSL2-based WSM distribution for ARM64 Windows devices. Reference hardware: Huawei MateBook E Go (Snapdragon 8cx Gen 3, Adreno GPU), Windows 11 ARM64. The reference guest workload is the iDroid macOS environment brought up under WSL2.
- The distribution keeps its own launch entries and files; it does not mix with the x86-64 build.
- Native launch from Windows Terminal: `wsl.exe -d WSM --exec /usr/local/bin/wsm --check` (or `--hz 60` for the target refresh rate). The panel listens on loopback only (`http://127.0.0.1:8081/`).
- The distribution runs a root process — it is not a security sandbox. Run only trusted guests. Backup: exit cleanly, then `wsl --terminate WSM` and `wsl --export WSM <archive>`.
- Guest networking baseline: a one-shot launch task waits for the network interface to be ready, then publishes IPv4 and DNS; it is not a daemon.

**Status.** Technical verification stage. GPU acceleration is accepted separately from the desktop baseline.

**Part of WSM.** Sibling repositories: [x86-core](https://github.com/windows-subsystem-for-macintosh/x86-core) (x86-64 core) · [d3dmetal-graphics](https://github.com/windows-subsystem-for-macintosh/metald3d-graphics) (Metal → Direct3D 12 backend).

## 中文

[WSM（Windows Subsystem for Macintosh）](https://github.com/windows-subsystem-for-macintosh) 的 **ARM64 核心**。

本仓库负责项目的 ARM64 基线：

- 面向 ARM64 Windows 设备的独立 WSL2 WSM 发行版。参考机型：华为 MateBook E Go（骁龙 8cx Gen 3，Adreno GPU），Windows 11 ARM64；参考客体负载为 WSL2 下启动的 iDroid macOS 环境。
- 发行版保留独立的启动入口与文件，不与 x86-64 版本混用。
- 在 Windows 终端直接启动：`wsl.exe -d WSM --exec /usr/local/bin/wsm --check`（或 `--hz 60` 表示目标刷新率）。面板仅监听回环地址（`http://127.0.0.1:8081/`）。
- 发行版以 root 进程运行，不是安全沙箱，只运行可信客体。备份：先正常退出，再执行 `wsl --terminate WSM` 与 `wsl --export WSM <存档路径>`。
- 客体网络基线：一次性启动任务等待网口就绪后发布 IPv4 与 DNS，非常驻进程。

**状态。** 技术验证阶段。GPU 加速与桌面基线分开验收。

**同属 WSM。** 相关仓库：[x86-core](https://github.com/windows-subsystem-for-macintosh/x86-core)（x86-64 核心）· [d3dmetal-graphics](https://github.com/windows-subsystem-for-macintosh/metald3d-graphics)（Metal → Direct3D 12 后端）。