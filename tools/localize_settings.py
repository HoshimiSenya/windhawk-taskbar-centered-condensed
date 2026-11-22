"""Localize the mod's Windhawk settings ($name / $description) to Chinese.

Property keys, defaults, $type and $options value keys are left untouched: the
code reads settings by property name and Windhawk stores them by property name,
so translating display text never resets a user's saved values.
"""
import io
import re
import sys
from pathlib import Path

# key -> (name, description or None)
ZH = {
    "TaskbarHeight": (
        "任务栏高度",
        "设置任务栏的高度。默认 74",
    ),
    "TaskbarIconSize": (
        "任务栏图标大小",
        "设置任务栏图标的宽度和高度。小于 8 的值会被限制为 8；大于当前任务栏/按钮大小的值会被限制以适配。默认 42",
    ),
    "TaskbarButtonSize": (
        "任务栏按钮大小",
        "设置任务栏按钮的尺寸（宽度和高度）。默认 72",
    ),
    "TaskbarOffsetY": (
        "任务栏垂直偏移",
        "将任务栏向上或向下移动，顶部会应用相同数值的内边距。默认 6",
    ),
    "TrayTaskGap": (
        "托盘与任务区域间距",
        "调整任务区域与托盘区域之间的间距。默认 10",
    ),
    "TaskbarBackgroundHorizontalPadding": (
        "任务栏背景水平内边距",
        "设置任务栏背景左右两侧的水平内边距。默认 2",
    ),
    "FullWidthTaskbarBackground": (
        "全宽任务栏背景",
        "启用后，任务栏背景会铺满整个屏幕宽度，类似 Windows 的默认行为。默认关闭",
    ),
    "IgnoreShowDesktopButton": (
        "忽略“显示桌面”按钮",
        "启用后，计算宽度时将忽略“显示桌面”按钮。默认关闭",
    ),
    "TaskbarCornerRadius": (
        "任务栏圆角半径",
        "控制任务栏圆角的弧度。默认 22",
    ),
    "TaskButtonCornerRadius": (
        "任务按钮圆角半径",
        "控制各个任务按钮圆角的弧度。默认 18",
    ),
    "FlatTaskbarBottomCorners": (
        "底部直角",
        "启用后，任务栏底部两角变为直角，并贴合屏幕边缘。此选项会覆盖任务栏垂直偏移；启用“全宽任务栏背景”时始终开启。默认关闭",
    ),
    "CustomizeTaskbarBackground": (
        "自定义任务栏背景",
        "启用后，本模组会应用自己的任务栏背景视觉效果。禁用后，本模组会跳过所有任务栏背景修改，以便由其它 Windhawk 模组提供背景。默认开启",
    ),
    "DisableCustomBlurBackground": (
        "禁用自定义模糊背景",
        "启用后，将跳过 WindhawkBlur 画刷，仅使用后备颜色，呈现纯色背景。背景模糊、色调、色调颜色、亮度、饱和度和反相设置都将被忽略。当背景色调为 100、背景模糊量为 0 或背景反相为 100 时也会自动启用。默认关闭",
    ),
    "TaskbarBackgroundOpacity": (
        "背景不透明度",
        "调整任务栏背景的不透明度。0 = 完全透明，100 = 完全不透明。默认 100",
    ),
    "TaskbarBackgroundTint": (
        "背景色调强度",
        "调整任务栏的色调程度。数值越大色调越重。范围 0-100。默认 0",
    ),
    "TaskbarBackgroundLuminosity": (
        "背景亮度",
        "调整任务栏背景的亮度。数值越大越不透明，数值越小越接近玻璃质感。范围 0-100。默认 20",
    ),
    "TaskbarBackgroundBlurAmount": (
        "背景模糊量",
        "WindhawkBlur 的高斯模糊量。数值越大，任务栏的玻璃模糊效果越强。必须为非负数。默认 30",
    ),
    "TaskbarBackgroundTintColor": (
        "背景色调颜色",
        "WindhawkBlur 的色调颜色。支持 `#RRGGBB`、`#AARRGGBB` 或 {ThemeResource 名称}。默认 {ThemeResource CardStrokeColorDefaultSolid}。若希望深色模式下显示白色、浅色模式下显示黑色，请使用 {ThemeResource SystemBaseHighColor}。",
    ),
    "TaskbarBackgroundTintSaturation": (
        "背景饱和度",
        "在应用色调前对 WindhawkBlur 施加的饱和度。0 = 灰度，100 = 正常，200-500 = 增强饱和度。必须为非负数。默认 200，最大 500",
    ),
    "TaskbarBackgroundInversion": (
        "背景反相",
        "将任务栏后方模糊的背景反相，以增强对比度。0 = 关闭，100 = 完全反相。默认 10",
    ),
    "TaskbarBackgroundFallbackColor": (
        "背景后备颜色",
        "在透明效果或节能模式禁用模糊时，或自定义模糊背景被禁用时使用的颜色。支持 `#RRGGBB`、`#AARRGGBB` 或 {ThemeResource 名称}。默认 {ThemeResource CardStrokeColorDefaultSolid}",
    ),
    "TaskbarBorderOpacity": (
        "边框不透明度",
        "设置任务栏边框以及应用分隔线的不透明度。范围 0-100。默认 10",
    ),
    "TaskbarBorderColorHex": (
        "边框颜色（十六进制）",
        "设置任务栏边框和应用分隔线的颜色，十六进制格式为 `#RRGGBB`。默认 `#ffffff`",
    ),
    "TaskbarBorderThickness": (
        "任务栏边框粗细比例（%）",
        "设置任务栏边框的粗细比例。范围 0-100。默认 8",
    ),
    "AppsDividerThickness": (
        "应用分隔线粗细比例（%）",
        "设置任务栏应用分隔线的粗细比例。范围 0-100。默认 8",
    ),
    "AppsDividerVerticalScale": (
        "应用分隔线垂直比例（%）",
        "设置任务栏应用分隔线的垂直比例。范围 0-100。默认 40",
    ),
    "AppsDividerAlignment": (
        "应用分隔线的显示位置",
        None,
    ),
    "DividedAppNames": (
        "添加分隔线的应用名称",
        "输入应用名称的片段，即可在对应位置添加分隔线。使用 ; 分隔多个条目（例如 Steam; Notepad\\+\\+; Settings）。不区分大小写，支持正则表达式。",
    ),
    "TrayAreaDivider": (
        "托盘区分隔线",
        "启用后，托盘区域会单独用分隔线隔开。默认关闭",
    ),
    "StyleTrayArea": (
        "修改托盘区域外观",
        "启用后，托盘图标大小相关选项才会生效。默认关闭",
    ),
    "TrayIconSize": (
        "托盘图标大小",
        "设置托盘图标的宽度和高度。最小值为 15。默认 15",
    ),
    "TrayButtonSize": (
        "托盘按钮大小",
        "设置托盘按钮的尺寸（宽度和高度）。最小值为 20。默认 30",
    ),
    "MoveFlyoutStartMenu": (
        "开始菜单随任务栏移动",
        "启用后，开始菜单和搜索菜单会移动，以对齐任务栏的大小和位置。默认开启",
    ),
    "MoveFlyoutControlCenter": (
        "控制中心随任务栏移动",
        "启用后，控制中心会移动，以对齐任务栏的大小和位置。默认开启",
    ),
    "MoveFlyoutNotificationCenter": (
        "通知中心随任务栏移动",
        "启用后，通知中心会移动，以对齐任务栏的大小和位置。默认开启",
    ),
    "AlignFlyoutInner": (
        "将浮出窗口对齐到任务栏内侧",
        "启用后，浮出窗口会对齐在任务栏边界之内。关闭时，它们会有 50% 位于任务栏边界内。默认开启",
    ),
}

OPTION_LABELS = {
    "Left side": "左侧",
    "Right side": "右侧",
}


def localize_settings_text(text: str) -> str:
    """Translate $name/$description lines, keyed by the property they belong to."""
    lines = text.split("\n")
    out = []
    current = None
    for line in lines:
        m = re.match(r"^-\s*([A-Za-z][A-Za-z0-9_]*)\s*:", line)
        if m:
            current = m.group(1)
            out.append(line)
            continue
        if current in ZH and re.match(r"^\s+\$name:", line):
            indent = line[: len(line) - len(line.lstrip())]
            out.append("%s$name: %s" % (indent, ZH[current][0]))
            continue
        if current in ZH and re.match(r"^\s+\$description:", line):
            desc = ZH[current][1]
            if desc is None:
                continue  # drop the line entirely
            indent = line[: len(line) - len(line.lstrip())]
            out.append("%s$description: %s" % (indent, desc))
            continue
        m2 = re.match(r"^(\s*-\s*)(left|right):\s*(.*)$", line)
        if m2:
            label = m2.group(3).strip()
            if label in OPTION_LABELS:
                out.append("%s%s: %s" % (m2.group(1), m2.group(2), OPTION_LABELS[label]))
                continue
        out.append(line)
    return "\n".join(out)


def read_crlf(path):
    data = Path(path).read_bytes()
    return data.decode("utf-8").replace("\r\n", "\n")


def write_crlf(path, text):
    Path(path).write_bytes(text.replace("\n", "\r\n").encode("utf-8"))


def update_settings_block(cpp_path: str) -> bool:
    text = read_crlf(cpp_path)
    begin = "// ==WindhawkModSettings=="
    end = "// ==/WindhawkModSettings=="
    i = text.index(begin)
    j = text.index(end)
    block = text[i + len(begin):j]
    # block is "\n/*\n...\n*/\n"
    m = re.match(r"(\n/\*\n)(.*?)(\n\*/\n)", block, re.S)
    if not m:
        raise SystemExit("settings block shape not recognized in " + cpp_path)
    localized = localize_settings_text(m.group(2))
    new_block = m.group(1) + localized + m.group(3)
    new_text = text[: i + len(begin)] + new_block + text[j:]
    write_crlf(cpp_path, new_text)
    return True


def main():
    repo = Path("windhawk-taskbar-centered-condensed")
    yml = repo / "mod-parts" / "mod-settings.yml"

    original = read_crlf(yml)
    localized = localize_settings_text(original)
    write_crlf(yml, localized)
    print("localized", yml)

    for cpp in [
        repo / "assembled-mod.cpp",
        Path("deliverable/taskbar-dock-like-fixed.wh.cpp"),
    ]:
        if cpp.exists():
            update_settings_block(str(cpp))
            print("localized", cpp)

    # sanity: every key got a Chinese name
    text = read_crlf(yml)
    keys = re.findall(r"^-\s*([A-Za-z][A-Za-z0-9_]*)\s*:", text, re.M)
    names = re.findall(r"^\s+\$name:\s*(.*)$", text, re.M)
    missing = [k for k in keys if k in ZH]
    print("\n%d settings, %d names" % (len(keys), len(names)))
    non_cn = [n for n in names if not re.search(r"[\u4e00-\u9fff]", n)]
    if non_cn:
        print("NOT localized:", non_cn)
    else:
        print("all names localized")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
