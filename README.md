# Smooth 简体中文版（第三方非官方汉化仓库）

> [!IMPORTANT]
> **声明**：本仓库是开源项目 **[fursonek/smooth](https://github.com/fursonek/smooth)** 的**第三方简体中文汉化与自动构建仓库**，**并非官方仓库**，与原作者无隶属关系。
> - 如需查看原版源码、反馈程序 Bug 或提出功能建议，请前往官方仓库：[fursonek/smooth](https://github.com/fursonek/smooth)。
> - 如仅需反馈**中文翻译问题**或协助校对词条，欢迎在本仓库提交 Issue / PR。

---

## 下载与使用

1. 前往本仓库右侧的 **[Releases](https://github.com/XianYuYaaa/smooth/releases)** 页面，下载最新版本中的 `smooth.exe`。
2. 直接双击运行即可（仅支持 Windows 11 x64）。中文系统下默认自动启用简体中文；若仍显示英文，请在 **设置 → 通用 → 语言** 中选择 **自动** 或 **简体中文**。
3. **从原版无缝切换**：无需卸载旧版，先右键任务栏选择 `Quit` 退出原版，再用下载的汉化版 `smooth.exe` 直接覆盖原文件即可，所有配置与数据（位于 `%LOCALAPPDATA%\Smooth`）均会保留。

> [!WARNING]
> **更新提示**：软件内置的“立即更新”会从官方仓库拉取英文原版并覆盖本地程序。使用汉化版时请勿点击软件自带更新，直接关注本仓库 Releases 获取新版覆盖即可。

---

## 汉化实现与自动追更机制

为避免与上游源码产生合并冲突，本仓库不直接修改上游业务代码，而是通过外置词库与自动补丁脚本完成构建：

- `zh-cn/zh.txt`：独立维护的简体中文词库（`英文原文 = 中文译文`）。
- `zh-cn/apply_zh.py`：编译前自动注入中文词库，替换日期/星期/复数量词格式，开启中文系统语言自动识别，并将天气城市搜索切为中文。
- `.github/workflows/build-zh.yml`：定时监测上游 [fursonek/smooth](https://github.com/fursonek/smooth) 的新 Release，自动拉取对应版本源码、应用汉化补丁、云端编译 `smooth.exe` 并发布到本仓库 Releases。

---

## 致谢与开源协议

- 原项目：**[fursonek/smooth](https://github.com/fursonek/smooth)**
- 本仓库严格遵循原项目的开源许可证（主体部分采用 **GPL-3.0** 协议，详见 [LICENSE](./LICENSE)）。
