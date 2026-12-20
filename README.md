# 友华 PT1500-H10 刷 OpenWrt 指南（公开脱敏版）

面向 **中国电信 友华 PT1500-H10 / PT1500R（2.5GE + 3×GE）** 的 OpenWrt 刷机资料整理。
芯片为 Realtek RTL9617C（aarch64，4× Cortex-A55），原厂系统是 XG-PON 光猫固件。

本仓库只放**通用工具、固件与方法**；任何设备专属信息（MAC、PON SN、LOID、超级密码、原厂分区备份、已生成的 factory 镜像）**均未包含**。

## 已验证环境

| 项目 | 版本 |
|---|---|
| 设备 | 友华 PT1500-H10（PT1500R），RTL9617C / aarch64 |
| 固件 | OpenWrt SNAPSHOT `r0-5e878e1`，Linux 6.18.64 |
| U-Boot | `youhua-pt1500-h10-ct-2p5g.boot.bin`（v0.9.0，2 MiB） |
| 迁移工具 | `rtl9617c-migration-tools` v0.5.0（aarch64 静态二进制） |
| factory 工具 | `rtl9617c-factory` v1.4（Windows x64） |
| 验证结果 | LuCI 正常，SSH 22（root 初始空密码），MAC 从 factory 正确读取 |

## 重要声明

1. **刷机有风险，可能失去原厂保修，操作前请完整备份原厂分区。**
2. **不要使用别人生成的 `factory.bin`**：它绑定了原设备的 MAC、PON SN 和认证参数。必须用自己的原厂 `mtd1_env.bin` / `mtd2_env2.bin` 重新生成。
3. 本仓库不含任何账号密码、SN、MAC 或原厂备份。脚本里的凭据一律通过环境变量传入。
4. 请遵守当地法律法规和运营商协议；本资料仅用于个人设备的技术研究与学习。

## 目录结构

```
.
├── README.md                 本文件
├── 刷机步骤.md               完整操作步骤（从原厂到 OpenWrt）
├── 常见问题.md               救砖、回原厂、注意事项
├── firmware/                 可公开固件与校验文件
│   ├── openwrt-pt1500-h10-sysupgrade.itb
│   ├── openwrt-pt1500-h10-recovery.itb
│   ├── youhua-pt1500-h10-ct-2p5g.boot.bin
│   ├── openwrt-sha256sums
│   ├── openwrt-manifest
│   └── sha256sums.txt
├── tools/                    通用工具
│   ├── rtl9617c-migration-tools
│   ├── rtl9617c-factory-v1.4-win.zip
│   └── factory_SHA256SUMS
├── scripts/                  辅助脚本（无硬编码凭据）
│   ├── ont_telnet.py
│   ├── run_migration.py
│   └── uboot_api.py
└── references/               上游链接与页面快照
    ├── GitHub_Fork说明.md
    ├── README_openwrt.md
    ├── mig_page.html
    └── uboot_index.html
```

## 校验值（SHA256）

```
ee96e84301784f47afbcd4f850b776178fbae6f3f5fd0d904745e30d3cb6eaea  firmware/openwrt-pt1500-h10-recovery.itb
bfe1a0bfe301a5273282d2301ed77221490060b67fbd23f03953d3fa8de4cffa  firmware/openwrt-pt1500-h10-sysupgrade.itb
df13e716ea199ae9fb451672034e679fbac2e4aa0a7d0a3d18da30c9ba60cf5c  firmware/youhua-pt1500-h10-ct-2p5g.boot.bin
19b202fa3b1bced92636beea2801080a4bfb289343f4d23ae1091d751285ed05  tools/rtl9617c-migration-tools
ef550239ee0a8576c2cbaa772f19704fc3158599f3404dd55173af9e122dbe16  tools/rtl9617c-factory-v1.4-win.zip
```

刷入前请自行复验；上游 release 的校验清单见 `firmware/openwrt-sha256sums` 和 `firmware/sha256sums.txt`。

## 已知硬件特性

- RTL9617C（Taurus）内置 **AES 硬件加密引擎**，内核驱动 `rtk-taurus-crypto` 已启用，支持 AES-CBC 与 AES-GCM / RFC4106，优先级 350（高于 ARMv8-CE 的 300）。
- Cortex-A55 也支持 ARMv8 AES 指令（`CONFIG_CRYPTO_AES_ARM64_CE=y`）。实测纯 AES-GCM 吞吐下 CPU 指令路径约 434 MB/s，硬件引擎约 293 MB/s；硬件引擎的价值主要在 IPsec 异步卸载与释放 CPU。
- 用户态 OpenSSL 走 ARMv8-CE，不走 Taurus 引擎（驱动标记 `KERN_DRIVER_ONLY`，且未安装 `devcrypto` engine）。WireGuard 使用 ChaCha20，与 AES 加速无关。

## 来源与许可证

- 迁移工具 / U-Boot / factory 工具：`lyq1996/rtl9617c-*` 系列仓库
- OpenWrt 源码：`lyq1996/rtl9617c-openwrt`（refactor 分支，commit `5e878e1`）
- 固件构建：`lu-1991/rtl9617c-openwrt-CI`
- 备选 ImmortalWrt 资料：`luxinxin0378-create/rtl9617c-youhua`
- 各上游项目的许可证以原仓库为准；OpenWrt / U-Boot 为 GPL 系列，使用时请遵守开源许可。

详见 `references/GitHub_Fork说明.md`。
