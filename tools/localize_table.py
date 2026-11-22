"""Localize the auto-generated options table (README.md + the copy embedded in
the mod's WindhawkModReadme block).

Rows are matched by property key, so the table keeps its exact shape and the
"Accepted values" column is translated via a fixed mapping.
"""
import re
import sys
from pathlib import Path

TYPE_ZH = {
    "Non-negative integer": "非负整数",
    "Integer (whole number)": "整数",
    "Decimal number": "小数",
    "Text": "文本",
    "Boolean (true/false)": "布尔值（true/false）",
    "string hex color": "十六进制颜色字符串",
    "unsigned int percentage": "百分比（无符号整数）",
    "string regex": "字符串（支持正则）",
}

ZH_NAMES = {
    "TaskbarHeight": "任务栏高度",
    "TaskbarIconSize": "任务栏图标大小",
    "TaskbarButtonSize": "任务栏按钮大小",
    "TaskbarOffsetY": "任务栏垂直偏移",
    "TrayTaskGap": "托盘与任务区域间距",
    "TaskbarBackgroundHorizontalPadding": "任务栏背景水平内边距",
    "FullWidthTaskbarBackground": "全宽任务栏背景",
    "IgnoreShowDesktopButton": "忽略“显示桌面”按钮",
    "TaskbarCornerRadius": "任务栏圆角半径",
    "TaskButtonCornerRadius": "任务按钮圆角半径",
    "FlatTaskbarBottomCorners": "底部直角",
    "CustomizeTaskbarBackground": "自定义任务栏背景",
    "DisableCustomBlurBackground": "禁用自定义模糊背景",
    "TaskbarBackgroundOpacity": "背景不透明度",
    "TaskbarBackgroundTint": "背景色调强度",
    "TaskbarBackgroundLuminosity": "背景亮度",
    "TaskbarBackgroundBlurAmount": "背景模糊量",
    "TaskbarBackgroundTintColor": "背景色调颜色",
    "TaskbarBackgroundTintSaturation": "背景饱和度",
    "TaskbarBackgroundInversion": "背景反相",
    "TaskbarBackgroundFallbackColor": "背景后备颜色",
    "TaskbarBorderOpacity": "边框不透明度",
    "TaskbarBorderColorHex": "边框颜色（十六进制）",
    "TaskbarBorderThickness": "任务栏边框粗细比例（%）",
    "AppsDividerThickness": "应用分隔线粗细比例（%）",
    "AppsDividerVerticalScale": "应用分隔线垂直比例（%）",
    "AppsDividerAlignment": "应用分隔线的显示位置",
    "DividedAppNames": "添加分隔线的应用名称",
    "TrayAreaDivider": "托盘区分隔线",
    "StyleTrayArea": "修改托盘区域外观",
    "TrayIconSize": "托盘图标大小",
    "TrayButtonSize": "托盘按钮大小",
    "MoveFlyoutStartMenu": "开始菜单随任务栏移动",
    "MoveFlyoutControlCenter": "控制中心随任务栏移动",
    "MoveFlyoutNotificationCenter": "通知中心随任务栏移动",
    "AlignFlyoutInner": "将浮出窗口对齐到任务栏内侧",
}

ZH_DESCS = {
    "TaskbarHeight": "设置任务栏的高度。默认 74",
    "TaskbarIconSize": "设置任务栏图标的宽度和高度。小于 8 的值会被限制为 8；大于当前任务栏/按钮大小的值会被限制以适配。默认 42",
    "TaskbarButtonSize": "设置任务栏按钮的尺寸（宽度和高度）。默认 72",
    "TaskbarOffsetY": "将任务栏向上或向下移动，顶部会应用相同数值的内边距。默认 6",
    "TrayTaskGap": "调整任务区域与托盘区域之间的间距。默认 10",
    "TaskbarBackgroundHorizontalPadding": "设置任务栏背景左右两侧的水平内边距。默认 2",
    "FullWidthTaskbarBackground": "启用后，任务栏背景会铺满整个屏幕宽度，类似 Windows 的默认行为。默认关闭",
    "IgnoreShowDesktopButton": "启用后，计算宽度时将忽略“显示桌面”按钮。默认关闭",
    "TaskbarCornerRadius": "控制任务栏圆角的弧度。默认 22",
    "TaskButtonCornerRadius": "控制各个任务按钮圆角的弧度。默认 18",
    "FlatTaskbarBottomCorners": "启用后，任务栏底部两角变为直角，并贴合屏幕边缘。此选项会覆盖任务栏垂直偏移；启用“全宽任务栏背景”时始终开启。默认关闭",
    "CustomizeTaskbarBackground": "启用后，本模组会应用自己的任务栏背景视觉效果。禁用后，本模组会跳过所有任务栏背景修改，以便由其它 Windhawk 模组提供背景。默认开启",
    "DisableCustomBlurBackground": "启用后，将跳过 WindhawkBlur 画刷，仅使用后备颜色，呈现纯色背景。背景模糊、色调、色调颜色、亮度、饱和度和反相设置都将被忽略。当背景色调为 100、背景模糊量为 0 或背景反相为 100 时也会自动启用。默认关闭",
    "TaskbarBackgroundOpacity": "调整任务栏背景的不透明度。0 = 完全透明，100 = 完全不透明。默认 100",
    "TaskbarBackgroundTint": "调整任务栏的色调程度。数值越大色调越重。范围 0-100。默认 0",
    "TaskbarBackgroundLuminosity": "调整任务栏背景的亮度。数值越大越不透明，数值越小越接近玻璃质感。范围 0-100。默认 20",
    "TaskbarBackgroundBlurAmount": "WindhawkBlur 的高斯模糊量。数值越大，任务栏的玻璃模糊效果越强。必须为非负数。默认 30",
    "TaskbarBackgroundTintColor": "WindhawkBlur 的色调颜色。支持 `#RRGGBB`、`#AARRGGBB` 或 {ThemeResource 名称}。默认 {ThemeResource CardStrokeColorDefaultSolid}。若希望深色模式下显示白色、浅色模式下显示黑色，请使用 {ThemeResource SystemBaseHighColor}。",
    "TaskbarBackgroundTintSaturation": "在应用色调前对 WindhawkBlur 施加的饱和度。0 = 灰度，100 = 正常，200-500 = 增强饱和度。必须为非负数。默认 200，最大 500",
    "TaskbarBackgroundInversion": "将任务栏后方模糊的背景反相，以增强对比度。0 = 关闭，100 = 完全反相。默认 10",
    "TaskbarBackgroundFallbackColor": "在透明效果或节能模式禁用模糊时，或自定义模糊背景被禁用时使用的颜色。支持 `#RRGGBB`、`#AARRGGBB` 或 {ThemeResource 名称}。默认 {ThemeResource CardStrokeColorDefaultSolid}",
    "TaskbarBorderOpacity": "设置任务栏边框以及应用分隔线的不透明度。范围 0-100。默认 10",
    "TaskbarBorderColorHex": "设置任务栏边框和应用分隔线的颜色，十六进制格式为 `#RRGGBB`。默认 `#ffffff`",
    "TaskbarBorderThickness": "设置任务栏边框的粗细比例。范围 0-100。默认 8",
    "AppsDividerThickness": "设置任务栏应用分隔线的粗细比例。范围 0-100。默认 8",
    "AppsDividerVerticalScale": "设置任务栏应用分隔线的垂直比例。范围 0-100。默认 40",
    "AppsDividerAlignment": "",
    "DividedAppNames": "输入应用名称的片段，即可在对应位置添加分隔线。使用 ; 分隔多个条目（例如 Steam; Notepad\\+\\+; Settings）。不区分大小写，支持正则表达式。",
    "TrayAreaDivider": "启用后，托盘区域会单独用分隔线隔开。默认关闭",
    "StyleTrayArea": "启用后，托盘图标大小相关选项才会生效。默认关闭",
    "TrayIconSize": "设置托盘图标的宽度和高度。最小值为 15。默认 15",
    "TrayButtonSize": "设置托盘按钮的尺寸（宽度和高度）。最小值为 20。默认 30",
    "MoveFlyoutStartMenu": "启用后，开始菜单和搜索菜单会移动，以对齐任务栏的大小和位置。默认开启",
    "MoveFlyoutControlCenter": "启用后，控制中心会移动，以对齐任务栏的大小和位置。默认开启",
    "MoveFlyoutNotificationCenter": "启用后，通知中心会移动，以对齐任务栏的大小和位置。默认开启",
    "AlignFlyoutInner": "启用后，浮出窗口会对齐在任务栏边界之内。关闭时，它们会有 50% 位于任务栏边界内。默认开启",
}

HEADER_ZH = "| 属性 | 名称 | 说明 | 可选值 |\n| --- | --- | --- | --- |"

ROW_RE = re.compile(r"^\|\s*`([A-Za-z][A-Za-z0-9_]*)`\s*\|(.*)\|(.*)\|(.*)\|\s*$")


def localize_table(text: str) -> str:
    lines = text.split("\n")
    out = []
    for line in lines:
        if line.strip() == "| Property | Name | Description | Accepted values |":
            out.append(HEADER_ZH.split("\n")[0])
            continue
        if line.strip() == "| --- | --- | --- | --- |":
            out.append(HEADER_ZH.split("\n")[1])
            continue
        m = ROW_RE.match(line)
        if not m:
            out.append(line)
            continue
        key = m.group(1)
        if key not in ZH_NAMES:
            out.append(line)
            continue
        accepted = m.group(4).strip()
        # keep any trailing parenthetical from the accepted-values column
        accepted_zh = TYPE_ZH.get(accepted, accepted)
        desc = ZH_DESCS.get(key, m.group(3).strip())
        out.append("| `%s` | %s | %s | %s |" % (key, ZH_NAMES[key], desc, accepted_zh))
    return "\n".join(out)


def process(path: Path, lo: int = None, hi: int = None):
    raw = path.read_bytes()
    crlf = b"\r\n" in raw
    text = raw.decode("utf-8").replace("\r\n", "\n")
    if lo is not None:
        head = "\n".join(text.split("\n")[: lo - 1])
        tail = "\n".join(text.split("\n")[hi:])
        body = "\n".join(text.split("\n")[lo - 1: hi])
        body = localize_table(body)
        text = head + "\n" + body + "\n" + tail
    else:
        text = localize_table(text)
    if crlf:
        text = text.replace("\n", "\r\n")
    path.write_bytes(text.encode("utf-8"))
    print("localized table in", path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    repo = Path("windhawk-taskbar-centered-condensed")
    process(repo / "README.md")
    # embedded copy lives between the "# Options" heading and the end of the
    # WindhawkModReadme block
    cpp = repo / "assembled-mod.cpp"
    raw = cpp.read_bytes().decode("utf-8")
    lines = raw.split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip() == "| Property | Name | Description | Accepted values |")
    end = next(i for i in range(start, len(lines)) if lines[i].strip() == "*/")
    process(cpp, start + 1, end)

    # deliverable copy
    d = Path("deliverable/taskbar-dock-like-fixed.wh.cpp")
    raw = d.read_bytes().decode("utf-8")
    lines = raw.split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip() == "| Property | Name | Description | Accepted values |")
    end = next(i for i in range(start, len(lines)) if lines[i].strip() == "*/")
    process(d, start + 1, end)
