# WSM · arm-core

The ARM64 core of [WSM (Windows Subsystem for Macintosh)](https://github.com/windows-subsystem-for-macintosh).

[English](#english) · [中文](#中文)

---

## English

A standalone WSL2-based WSM distribution for ARM64 Windows devices. Reference hardware: Huawei MateBook E Go (Snapdragon 8cx Gen 3, Adreno GPU), Windows 11 ARM64; the guest workload is the iDroid macOS userland brought up under WSL2.

Contents:

- `wsl-native/` — baseline tooling: `install.py` (installs the standalone launcher into the migrated distro), `verify.py` / `test_baseline.py` (baseline verification), per-layer change records (`baseline-network/`, `baseline-tahoe/`, `baseline-wsl/`), `ROLLBACK.sh`; `local/` holds companion notes and scripts for the x86-64 side.
- `docs/WSM-tech-route-matebook.md` — the full public bring-up route on the reference device: WSL2 and Docker setup, iDroid images, macOS boot alignment, per-stage acceptance, troubleshooting, and optional remote access.
- `WSM-MateBook-120.cmd`, `WSM-Finder.cmd` — launch entries (120 Hz guest target / local viewer).
- `evidence/` — guest desktop screenshots.

**Reproduce (public route).**

1. Follow `docs/WSM-tech-route-matebook.md` end to end on an ARM64 Windows machine (it is written for a fresh target, not for any private setup).
2. Install the standalone launcher with `wsl-native/install.py` against the target distro; it expects a reachable target device over SSH and the `launch_wsl` module from [metald3d-graphics](https://github.com/windows-subsystem-for-macintosh/metald3d-graphics) (`gpu-ops/g3/v26`).
3. Verify with `wsl-native/verify.py` and `wsl-native/test_baseline.py`; revert with `ROLLBACK.sh`.
4. Back up: exit cleanly, then `wsl --terminate WSM` and `wsl --export WSM <archive>`. The export contains guest data; do not publish it.

Operational notes: the distro runs a root process — it is not a security sandbox; the panel listens on loopback only; `--hz` sets the target refresh rate, not a measured frame rate.

**Status.** Technical verification stage. GPU acceleration is accepted separately from the desktop baseline.

**Part of WSM.** Sibling repositories: [x86-core](https://github.com/windows-subsystem-for-macintosh/x86-core) (x86-64 core) · [metald3d-graphics](https://github.com/windows-subsystem-for-macintosh/metald3d-graphics) (Metal → Direct3D 12 backend).

## 中文

面向 ARM64 Windows 设备的独立 WSL2 WSM 发行版。参考机型：华为 MateBook E Go（骁龙 8cx Gen 3，Adreno GPU），Windows 11 ARM64；客体负载为 WSL2 下启动的 iDroid macOS 用户空间。

内容：

- `wsl-native/` —— 基线工具：`install.py`（向已迁移发行版安装独立启动器）、`verify.py` / `test_baseline.py`（基线校验）、分层变更记录（`baseline-network/`、`baseline-tahoe/`、`baseline-wsl/`）、`ROLLBACK.sh`；`local/` 为 x86-64 侧的配套笔记与脚本。
- `docs/WSM-tech-route-matebook.md` —— 参考机型完整公开启动路线：WSL2 与 Docker 准备、iDroid 镜像、macOS 启动对齐、逐段验收、故障排查、可选远程访问。
- `WSM-MateBook-120.cmd`、`WSM-Finder.cmd` —— 启动入口（120 Hz 客体目标 / 本机查看器）。
- `evidence/` —— 客体桌面截图。

**复现（公开路线）。**

1. 在任意 ARM64 Windows 机器上端到端跟随 `docs/WSM-tech-route-matebook.md`（该文面向全新目标机编写，不依赖私有环境）。
2. 用 `wsl-native/install.py` 向目标发行版安装独立启动器；它要求可通过 SSH 到达的目标设备，以及来自 [metald3d-graphics](https://github.com/windows-subsystem-for-macintosh/metald3d-graphics) 的 `launch_wsl` 模块（`gpu-ops/g3/v26`）。
3. 用 `wsl-native/verify.py` 与 `wsl-native/test_baseline.py` 校验；用 `ROLLBACK.sh` 回退。
4. 备份：先正常退出，再执行 `wsl --terminate WSM` 与 `wsl --export WSM <存档路径>`。导出包含客体数据，不要公开分发。

运行说明：发行版以 root 进程运行，不是安全沙箱；面板仅监听回环；`--hz` 为目标刷新率，不是实测帧率。

**状态。** 技术验证阶段。GPU 加速与桌面基线分开验收。

**同属 WSM。** 相关仓库：[x86-core](https://github.com/windows-subsystem-for-macintosh/x86-core)（x86-64 核心）· [metald3d-graphics](https://github.com/windows-subsystem-for-macintosh/metald3d-graphics)（Metal → Direct3D 12 后端）。