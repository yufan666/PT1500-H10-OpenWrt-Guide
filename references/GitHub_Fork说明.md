# PT1500-H10 刷 OpenWrt 用到的 GitHub 仓库与 Fork 说明（2026-12-19）

本次给友华 PT1500-H10（RTL9617C）刷 OpenWrt，一共用到 6 个第三方仓库。
2026-12-19 已全部 fork 到 GitHub 账号 **yufan666** 名下，原仓库保持上游同步，自己的 fork 可随意改。

## 一、仓库对照表（原仓库 → 我的 fork）

| # | 用途 | 原仓库 | 我的 fork | Fork 默认分支 | 本次用到的版本 |
|---|---|---|---|---|---|
| 1 | U-Boot（Web 恢复页，写入 mtd0） | `lyq1996/rtl9617c-uboot` | https://github.com/yufan666/rtl9617c-uboot | main | v0.9.0，产物 `youhua-pt1500-h10-ct-2p5g.boot.bin`（2 MiB） |
| 2 | 迁移工具（原厂系统下跑，3333 端口网页，写 mtd0） | `lyq1996/rtl9617c-migration-tools` | https://github.com/yufan666/rtl9617c-migration-tools | main | v0.5.0，aarch64 静态二进制 |
| 3 | Factory 镜像生成工具（Windows exe） | `lyq1996/rtl9617c-factory` | https://github.com/yufan666/rtl9617c-factory | main | v1.4，生成 64 KiB `factory.bin` |
| 4 | OpenWrt 源码（设备树、ubi-volume-factory 布局） | `lyq1996/rtl9617c-openwrt` | https://github.com/yufan666/rtl9617c-openwrt | **refactor** | commit `5e878e1`（固件版本号 r0-5e878e1 即来自它） |
| 5 | OpenWrt 固件 CI 构建（产出 release 固件） | `lu-1991/rtl9617c-openwrt-CI` | https://github.com/yufan666/rtl9617c-openwrt-CI | main | release `rtl9617c-openwrt-youhua_pt1500_h10_2p5g-refactor` 里的 `sysupgrade.itb` / `recovery.itb` |
| 6 | ImmortalWrt 备选方案（未实际使用，留作对照/备选） | `luxinxin0378-create/rtl9617c-youhua` | https://github.com/yufan666/rtl9617c-youhua | main | 仅查阅，未刷入 |

### 各仓库在刷机流程里的位置

```
原厂系统（root）
  └─ [2] rtl9617c-migration-tools  在 /tmp 运行 → 浏览器开 192.168.1.1:3333 → 下载分区备份、写 mtd0
        └─ 写入 [1] rtl9617c-uboot 的 youhua-pt1500-h10-ct-2p5g.boot.bin
断电 + Reset 上电 → U-Boot 恢复页 192.168.0.1
  ├─ [3] rtl9617c-factory（PC 上跑）用备份的 mtd1_env.bin / mtd2_env2.bin → 生成 pt1500-h10-factory.bin（本机专属）
  └─ 上传 factory → 上传 [5] 产出的 sysupgrade.itb → 启动 OpenWrt
        └─ [5] 的固件由 [4] lyq1996/rtl9617c-openwrt（refactor 分支）编译而来
```

## 二、Fork 后需要知道的几件事

1. **CI 工作流默认被禁用**：GitHub 对 fork 仓库不自动运行 Actions。
   `yufan666/rtl9617c-openwrt-CI` 想自己出固件，需进仓库 **Actions** 页点
   “I understand my workflows, go ahead and enable them”。
2. **Fork 不复制 Release 资产和 Wiki**：只复制分支和 tag。
   本次实际刷入的 `openwrt-pt1500-h10-sysupgrade.itb` 来自原仓库 `lu-1991/rtl9617c-openwrt-CI` 的 release，
   本地已存于 `光猫PT1500-H10/openwrt刷机/`，离线可用。
3. **`rtl9617c-openwrt` 的默认分支是 `refactor`**，不是 main/master；上游还有别的分支，需要时手动切。
4. **Fork 是独立副本**：在原仓库提交 PR 才会回流上游；上游更新后用 GitHub 页面 “Sync fork” 或下面命令同步。

## 三、常用操作

```bash
# 克隆自己的 fork（本机已存有 github.com 凭据）
git clone https://github.com/yufan666/rtl9617c-openwrt-CI.git

# 把上游更新同步进 fork（以 openwrt-CI 为例）
git remote add upstream https://github.com/lu-1991/rtl9617c-openwrt-CI.git
git fetch upstream && git checkout main && git merge upstream/main && git push origin main

# 验证某仓库确实是自己 fork 的、上游是谁（需 GitHub API）
curl -s https://api.github.com/repos/yufan666/rtl9617c-uboot | grep -E '"fork"|"full_name"'
```

## 四、提示

- 这些仓库本身是公开的开源项目（主要作者 lyq1996 / lu-1991 / luxinxin0378-create），fork 只是复制一份到自己账号，不涉及本机 MAC/SN/密码等隐私。
- 不要把自己基于本机备份生成的 `pt1500-h10-factory.bin`（含 MAC、SN、PON 认证参数）提交到任何公开仓库。
- 若以后要把改过的配置/脚本放上 fork，建议新开分支（如 `pt1500-h10-local`），保持 `main` 干净便于同步上游。

---

生成日期：2026-12-19　｜　适用设备：友华 PT1500-H10（PT1500R，RTL9617C / aarch64）
