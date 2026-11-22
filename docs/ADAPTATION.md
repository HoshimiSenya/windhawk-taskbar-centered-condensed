# TAI (taskbar-dock-like) — Windows 26H2 / Build 26300 适配说明

## 问题根因（已用本机 PDB 逐条核实）

本机: Windows 26H2, Build **26300.9974**, explorer.exe 10.0.26100.9949

用 Microsoft 符号服务器下载当前 build 的 PDB，把 mod 里所有 `LR"(...)"` hook
签名解修饰（UnDecorateSymbolName）后与 PDB 公开符号做全量比对（70 个签名）：

| 模块 | 结果 |
|---|---|
| `taskbar.dll` | 18 个被 hook 符号中 17 个未变 |
| `Taskbar.View.dll` | `TaskbarTelemetry` 系列未变 |
| `SearchUx.UI.dll` / `SystemTray.dll` | 相关符号仍在，且原本已标 optional |

**唯一硬失败点**：`CTaskBand::_UpdateItemIcon`

```
21H2–24H2 : ?_UpdateItemIcon@CTaskBand@@IEAAXPEAUITaskGroup@@PEAUITaskItem@@@Z
22H2–24H2 : ...PEBV?$vector@UVariant@TaskbarIcon@@...@Z        (vector<Variant>)
26H2      : ...PEBV?$vector@UIconMetrics@TaskbarIcon@@...@Z    (vector<IconMetrics>)
```

mod 里写的是 **2 参数**签名，而这条 hook **没有** `optional=true`：

```cpp
{{LR"(..._UpdateItemIcon(struct ITaskGroup *,struct ITaskItem *))"}, ...},  // 缺第 3 参
```

`HookSymbols()` 找不到符号 → 返回 false → `Wh_ModInitTBIconSize()` 返回 FALSE
→ **整个 mod 初始化失败**，任务栏无任何效果。

## 改动

### 1. `mod-parts/hooks/taskbar.dll_methods.cpp`
第 3 个参数（`const std::vector<...>*`，走寄存器传参）改为不透明指针透传，
使 hook 在任一 build 上都保持 ABI 兼容：

```cpp
using CTaskBand__UpdateItemIcon_WithArgs_t =
    void(WINAPI*)(void* pThis, ITaskGroup* param1, ITaskItem* param2, const void* param3);
```

### 2. `mod-parts/hooks/taskbar.dll_sigs.cpp`（同步到 `assembled-mod.cpp`）
给出三种版本签名作为备选，并标记 `optional=true`（该 hook 只用于触发重新应用
设置，属装饰性；绝不能因为它缺失而让整个 mod 起不来）：

```cpp
{
    {
        LR"(..._UpdateItemIcon(struct ITaskGroup *,struct ITaskItem *,class std::vector<struct TaskbarIcon::IconMetrics,...> const *))",  // 26H2
        LR"(..._UpdateItemIcon(struct ITaskGroup *,struct ITaskItem *,class std::vector<struct TaskbarIcon::Variant,...> const *))",      // 22H2–24H2
        LR"(..._UpdateItemIcon(struct ITaskGroup *,struct ITaskItem *))",                                                                  // 更早
    },
    &CTaskBand__UpdateItemIcon_WithArgs_Original,
    CTaskBand__UpdateItemIcon_WithArgs_Hook,
    true,
},
```

## 3. 配置项汉化

`mod-parts/mod-settings.yml` 中 36 个配置项的 `$name` / `$description` 已译为中文，
`$options` 选项标签（左侧 / 右侧）同样汉化。README 的选项表格与 mod 说明区里嵌的
那份也一并汉化。

**只译显示文本，不动以下内容** —— 否则会丢用户已保存的设置：

- 属性键名（`TaskbarHeight` 等）：代码用 `Wh_GetIntSetting(L"TaskbarHeight")` 按名读取
- 默认值、`$type`
- `$options` 的取值键（仍是 `left` / `right`，只译了显示标签）

默认值与键名经 diff 校验：36 个键、36 个 `$type`、默认值全部与原文一致。

## 验证

- 全量符号检查：**76 个 hook 条目，0 个 REQUIRED 未解析**（改前是 1 个）
- Windhawk 自带 clang（`D:\Windhawk\Compiler`）实际编译：**0 error**，产出 5.6MB 对象文件
- 汉化后设置块结构校验：36 条目 / 36 `$name` / 35 `$description`（缺的 1 个是
  `AppsDividerAlignment` 原本就没有描述）/ 1 `$options`，无格式异常
- 文件为 UTF-8 无 BOM（Windhawk 要求）

## 安装

`ProgramData\Windhawk` 需要管理员权限，所以文件已生成在工作区：

```
deliverable/taskbar-dock-like-fixed.wh.cpp
```

**方式 A（推荐，Windhawk UI）**
1. 打开 Windhawk → `Explore` → `Create a new mod`
2. 全选 (Ctrl+A) → 粘贴整个文件内容 → `Compile Mod`
3. 或直接覆盖 `C:\ProgramData\Windhawk\ModsSource\local@taskbar-dock-like.wh.cpp`
   （需管理员），然后在 Windhawk 里对该 mod 点 Recompile

**方式 B（直接用已装好的 mod）**
1. 以管理员身份把本文件内容写入
   `C:\ProgramData\Windhawk\ModsSource\local@taskbar-dock-like.wh.cpp`
2. Windhawk 中打开 `TAI (taskbar as island)` → 编译/重编译
3. 重新启用该 mod（注册表里当前 `Disabled=1`）

## 注意事项

- 当前 mod 在注册表里是**禁用**状态（`HKLM\SOFTWARE\Windhawk\Engine\Mods\local@taskbar-dock-like` → `Disabled=1`），装好后要手动启用。
- README 提醒：启用本 mod 前请关闭其它影响任务栏高度/图标大小的 mod（本 mod 已内置这些功能），否则会打架。
- 若之后 Windows 再升级导致失效，可用下面工具重新核对，不必盲猜：
  - `tools/entry_check.py` — 逐条列出哪些 hook 解析失败、是否 optional
  - `tools/rawscan.py` / `tools/pdbdump.py` — 从 PDB 提取符号
  - `tools/authoritative_check.py` — 全量签名比对
