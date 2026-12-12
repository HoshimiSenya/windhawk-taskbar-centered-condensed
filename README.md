<p align="center">中文 | <a href="README.en.md">English</a></p>

<p align="center">
  <img src="https://github.com/HoshimiSenya/windhawk-taskbar-centered-condensed/raw/main/screenshot.gif" alt="TAI 效果截图">
</p>

# TAI（Taskbar as Island）

**把 Windows 11 任务栏变成悬浮胶囊，托盘区移到任务区旁边，功能一个不少**

> **项目状态：个人适配分支。** 基于 [DarkionAvey/windhawk-taskbar-centered-condensed](https://github.com/DarkionAvey/windhawk-taskbar-centered-condensed)（122 stars），新增 Windows 26H2 适配与设置界面汉化。上游未提供开源许可。

## 为什么用它

Windows 11 的任务栏是固定的整条，图标挤在中间，托盘在右边。TAI 把它改成一块悬浮的圆角胶囊：宽度随内容收缩，高度和圆角可调，开始菜单、控制中心、通知中心跟着一起移动。

**这个 fork 做了什么**：

| 改动 | 说明 |
| --- | --- |
| **Windows 26H2 适配** | 上游版本在 Build 26300 上初始化失败，任务栏无任何效果；本分支修复了失效的 hook 签名 |
| **2026-12 新版任务栏布局** | 自动识别 `TaskbarFrame` 与托盘的新位置，托盘回到岛内并随岛缩放（v1.5.250） |
| **设置界面汉化** | 36 个配置项的显示名称与说明译为中文，选项值不变，已保存的设置不受影响 |
| **符号核查工具** | `tools/` 下 17 个脚本，用于 Windows 升级后快速定位哪些 hook 失效 |

**什么时候不该用它**：如果你只需要「托盘区居中」，上游原版就够了。本分支的价值在 26H2 及以后的兼容性。

## 前提

| 项目 | 要求 |
| --- | --- |
| 系统 | Windows 11 |
| Windhawk | 已安装（<https://windhawk.net/>） |
| 其它任务栏 mod | **需先关闭**影响任务栏高度或图标大小的 mod |

本 mod 已内置任务栏高度与图标大小的调整，同时开启其它同类 mod 会冲突。

## 快速开始

两个版本，设置界面语言不同，功能完全一致：

| 文件 | 设置界面 |
| --- | --- |
| [`assembled-mod.cpp`](https://raw.githubusercontent.com/HoshimiSenya/windhawk-taskbar-centered-condensed/main/assembled-mod.cpp) | 中文 |
| [`assembled-mod-en.cpp`](https://raw.githubusercontent.com/HoshimiSenya/windhawk-taskbar-centered-condensed/main/assembled-mod-en.cpp) | 英文 |

**方法一：Windhawk 界面安装**（推荐）

1. 复制所选版本文件的全部内容
2. 打开 Windhawk → `Explore` → `Create a new mod`
3. `Ctrl+A` 全选，`Ctrl+V` 粘贴
4. 点左上角 **Compile Mod**
5. 编译完成后按需调整设置

**方法二：替换本地源码**（需管理员）

把所选版本文件的内容写入：

```text
C:\ProgramData\Windhawk\ModsSource\local@taskbar-dock-like.wh.cpp
```

然后在 Windhawk 里对该 mod 点 **Recompile**。

**装好后**：本 mod 在注册表里可能是禁用状态，需要手动启用。

## 配置

36 个配置项，全部在 Windhawk 的设置界面里。键名保持英文（代码按名读取），显示文本已汉化。

### 尺寸与布局

| 键名 | 名称 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `TaskbarHeight` | 任务栏高度 | 74 | 任务栏的高度 |
| `TaskbarIconSize` | 任务栏图标大小 | 42 | 小于 8 的值会被限制为 8 |
| `TaskbarButtonSize` | 任务栏按钮大小 | 72 | 按钮的宽和高 |
| `TaskbarOffsetY` | 任务栏垂直偏移 | 6 | 向上或向下移动，顶部应用相同内边距 |
| `TrayTaskGap` | 托盘与任务区间距 | 10 | 任务区与托盘区之间的间距 |
| `TaskbarBackgroundHorizontalPadding` | 背景水平内边距 | 2 | 背景左右两侧的内边距 |
| `FullWidthTaskbarBackground` | 全宽背景 | 关 | 背景铺满屏幕宽度，类似系统默认 |
| `IgnoreShowDesktopButton` | 忽略显示桌面按钮 | 关 | 计算宽度时忽略该按钮 |

### 圆角

| 键名 | 名称 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `TaskbarCornerRadius` | 任务栏圆角半径 | 22 | 任务栏圆角弧度 |
| `TaskButtonCornerRadius` | 任务按钮圆角半径 | 18 | 各任务按钮圆角弧度 |
| `FlatTaskbarBottomCorners` | 底部直角 | 关 | 底部两角变直角并贴合屏幕边缘；会覆盖垂直偏移 |

### 背景

| 键名 | 名称 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `CustomizeTaskbarBackground` | 自定义背景 | 开 | 关闭后跳过所有背景修改，交给其它 mod |
| `DisableCustomBlurBackground` | 禁用自定义模糊 | 关 | 只用后备颜色呈现纯色背景 |
| `TaskbarBackgroundOpacity` | 不透明度 | 100 | 0 完全透明，100 完全不透明 |
| `TaskbarBackgroundTint` | 色调强度 | 0 | 范围 0-100，越大色调越重 |
| `TaskbarBackgroundLuminosity` | 背景亮度 | 20 | 越大越不透明，越小越接近玻璃质感 |
| `TaskbarBackgroundBlurAmount` | 模糊量 | 30 | 高斯模糊强度 |
| `TaskbarBackgroundTintColor` | 色调颜色 | `{ThemeResource CardStrokeColorDefaultSolid}` | 支持 `#RRGGBB`、`#AARRGGBB` 或主题资源名 |
| `TaskbarBackgroundTintSaturation` | 饱和度 | 200 | 0 灰度，100 正常，200-500 增强，最大 500 |
| `TaskbarBackgroundInversion` | 背景反相 | 10 | 反相后方模糊背景以增强对比度 |
| `TaskbarBackgroundFallbackColor` | 后备颜色 | `{ThemeResource CardStrokeColorDefaultSolid}` | 模糊不可用时使用 |

### 边框与分隔线

| 键名 | 名称 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `TaskbarBorderOpacity` | 边框不透明度 | 10 | 边框与应用分隔线的不透明度 |
| `TaskbarBorderColorHex` | 边框颜色 | `#ffffff` | 十六进制格式 |
| `TaskbarBorderThickness` | 边框粗细比例 | 8 | 百分比 0-100 |
| `AppsDividerThickness` | 分隔线粗细比例 | 8 | 百分比 0-100 |
| `AppsDividerVerticalScale` | 分隔线垂直比例 | 40 | 百分比 0-100 |
| `AppsDividerAlignment` | 分隔线显示位置 | — | 上游未提供说明 |
| `DividedAppNames` | 添加分隔线的应用 | 空 | 应用名片段，`;` 分隔多个，不区分大小写，支持正则 |
| `TrayAreaDivider` | 托盘区分隔线 | 关 | 托盘区单独用分隔线隔开 |

### 托盘区

| 键名 | 名称 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `StyleTrayArea` | 修改托盘区外观 | 关 | 开启后托盘图标大小相关选项才生效 |
| `TrayIconSize` | 托盘图标大小 | 15 | 最小 15 |
| `TrayButtonSize` | 托盘按钮大小 | 30 | 最小 20 |

### 浮出窗口

| 键名 | 名称 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `MoveFlyoutStartMenu` | 开始菜单随任务栏移动 | 开 | 对齐任务栏的大小和位置 |
| `MoveFlyoutControlCenter` | 控制中心随任务栏移动 | 开 | 同上 |
| `MoveFlyoutNotificationCenter` | 通知中心随任务栏移动 | 开 | 同上 |
| `AlignFlyoutInner` | 浮出窗口对齐到内侧 | 开 | 关闭时 50% 位于任务栏边界内 |

## 工作原理

```mermaid
flowchart LR
    A[Windhawk 加载 mod] --> B[HookSymbols 解析签名]
    B --> C{全部 REQUIRED 解析成功?}
    C -- 否 --> D[mod 初始化失败<br/>任务栏无效果]
    C -- 是 --> E[应用任务栏尺寸与圆角]
    E --> F[应用背景与边框]
    F --> G[重定位托盘区与浮出窗口]
```

mod 通过 Windhawk 注入 explorer.exe，hook 掉 `taskbar.dll`、`Taskbar.View.dll` 等模块里的关键函数，改写任务栏的布局计算、背景绘制和窗口位置。

**26H2 的失败原因**：`CTaskBand::_UpdateItemIcon` 的第 3 个参数类型从 `vector<Variant>` 变成了 `vector<IconMetrics>`，而这条 hook 没有标记 `optional`。符号解析失败导致整个 mod 初始化中止。

本分支的处理：把第 3 个参数改为不透明指针透传，并把三种版本签名都列为备选且标记 `optional`——这条 hook 只用于触发设置重新应用，属装饰性，不该因为它缺失让整个 mod 起不来。

## 构建

**不要手动编辑 `assembled-mod.cpp`**，它是构建产物，下次构建会被覆盖。

源码在 `mod-parts/` 下，用 Python 脚本合并：

```bash
python assemble-mod.py
```

改代码请改 `mod-parts/` 里的文件，然后重新生成。

## 已知问题

- **注册表可能仍是禁用状态**。装好后需在 Windhawk 里手动启用。
- **Windows 升级后可能失效**。上游的 hook 签名随系统版本变化，升级后如无效果，用 `tools/` 下的脚本核查：

| 脚本 | 用途 |
| --- | --- |
| `tools/entry_check.py` | 逐条列出哪些 hook 解析失败、是否 optional |
| `tools/authoritative_check.py` | 全量签名比对 |
| `tools/rawscan.py` / `tools/pdbdump.py` | 从 PDB 提取符号 |
| `tools/diff_sigs.py` | 对比两版签名差异 |

## 致谢

原作者 [DarkionAvey](https://github.com/DarkionAvey)，以及上游 README 中致谢的：

- [Michael Maltsev (m417z)](https://github.com/m417z)
- [Valentin Radu (valinet)](https://github.com/valinet)
- [TranslucentTB team](https://github.com/translucenttb/translucenttb)

## 推荐搭配

- [Taskbar Fluent Media Player](https://windhawk.net/mods/taskbar-fluent-media-player)（播放器位置设为 Tray）
- [Smart Auto Hide for Taskbar](https://windhawk.net/mods/taskbar-auto-hide-when-maximized)
- [Taskbar Auto-Hide Speed/Frame Rate](https://windhawk.net/mods/taskbar-auto-hide-speed)
- [Show All Tray Icons](https://windhawk.net/mods/taskbar-notification-icons-show-all)

## 反馈

上游 issue 区：<https://github.com/DarkionAvey/windhawk-taskbar-centered-condensed/issues>

本 fork 特有的 26H2 适配问题，请提到 <https://github.com/HoshimiSenya/windhawk-taskbar-centered-condensed/issues>。

## 许可证

上游仓库**未提供开源许可**，本 fork 沿用同一状态。代码权利归原作者 DarkionAvey 所有，本分支的适配与汉化改动同样不附带任何许可。
