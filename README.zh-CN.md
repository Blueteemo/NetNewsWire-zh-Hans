# NetNewsWire 简体中文语言包

[English](README.md)

面向 macOS 的社区简体中文本地化项目，非官方客户端、非完整软件分支。

## 支持版本

仅适配 NetNewsWire **7.3.1**（`mac-7.3.1`）。本资源包含 24 个语言文件、840 个顶层字典条目（含设备名规则），另含汉化的 `Credits.rtf`。

条目状态：**16 条已实机验证**（新增订阅、新建文件夹、重新命名三窗，加上此前轮次覆盖的 13 条）；**5 条在 7.3.1 无调用入口**（`AddFeedFromListSheet`，xib 无控制器类）；**8 条暂无法目视验证**（崩溃报告窗口，macOS 27.2.1 上官方原版同样空白）。已在 macOS 27.2.1 独立本机客户端副本验证主菜单、右键菜单、边栏、设置、状态栏中文显示。剩余英文为 `No selection` 占位、关于窗口的版本与版权行、少数底层错误消息。

## 内容与校验

- `localization/Contents/`：原实测资源，保持字节不变。
- `patches/`：源码语言目录转换工具及词表，供上游适配；已在 `mac-7.3.1` 浅克隆上验证 dry-run 与 apply，尚未跑 Xcode 构建。
- `scripts/verify_resources.py`：校验资源哈希、条目数及 plist 结构。
- `scripts/build_zh_app.sh`、`docs/LOCAL-BUILD.md`：本机构建与 ad-hoc 签名流程（已实测），并会替换顶层 `Credits.rtf`。
- `scripts/translate_credits.py`：改写 `Credits.rtf`，逐条断言唯一匹配并校验 19 个超链接不变。
- `screenshots/`：实测截图。
- `docs/`：测试范围、版本说明及限制。

在仓库根目录运行 `python3 scripts/verify_resources.py`。本地构建见 [本地构建说明](docs/LOCAL-BUILD.md)。源码操作见 [说明](patches/README.md)。

## 截图

`screenshots/` 为实测构建的真实截图：主窗口、主菜单、右键菜单、外观与时间线设置，另附仍为英文的关于窗口。图中订阅源均为公开博客，不含账号与路径信息。

## 安装状态和限制

本发布候选版仅提供语言资源，不提供可直接安装的 App 或自动重签工具。修改官方客户端会破坏原始签名及公证。独立临时副本的 ad-hoc 签名已在本机验证，但不应覆盖官方原版、共用原 App Group 或关闭 SIP/Gatekeeper。独立签名可能失去 iCloud 同步、推送等权限；OPML 只迁移订阅，不迁移所有文章状态。详见 [测试说明](docs/TESTING.md)。

## 上游与致谢

上游：[NetNewsWire](https://github.com/Ranchero-Software/NetNewsWire)，MIT，感谢 Brent Simmons 与贡献者。历史中文翻译见 [#3994](https://github.com/Ranchero-Software/NetNewsWire/pull/3994)，当前 Mac 多语言工作见 [#5463](https://github.com/Ranchero-Software/NetNewsWire/issues/5463)。译文由 AI 辅助起草，经过部分术语核对和实机测试，尚未完成逐条人工校对。欢迎纠错；希望未来按上游贡献流程纳入官方中文支持。
