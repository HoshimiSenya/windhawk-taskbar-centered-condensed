<p align="center"><a href="README.md">中文</a> | English</p>

<p align="center">
  <img src="https://github.com/HoshimiSenya/windhawk-taskbar-centered-condensed/raw/main/screenshot.gif" alt="TAI screenshot">
</p>

# TAI (Taskbar as Island)

**Turn the Windows 11 taskbar into a floating capsule, with the tray area moved next to the task area - nothing lost**

> **Status: personal fork.** Based on [DarkionAvey/windhawk-taskbar-centered-condensed](https://github.com/DarkionAvey/windhawk-taskbar-centered-condensed) (122 stars), adding Windows 26H2 support and a Chinese settings UI. The upstream project ships no open-source license.

## Why this fork

Windows 11 keeps the taskbar as one fixed strip, icons squeezed in the middle and the tray on the right. TAI turns it into a floating rounded capsule: the width shrinks to fit the content, height and corner radius are adjustable, and the Start menu, Control Center and Notification Center move along with it.

**What this fork adds**:

| Change | Details |
| --- | --- |
| **Windows 26H2 support** | The upstream build fails to initialize on Build 26300 and the taskbar shows no effect; this branch fixes the broken hook signature |
| **December 2026 taskbar layout** | Auto-detects the new `TaskbarFrame` and tray placement, keeps the tray inside the island and scaled with it (v1.5.250) |
| **Chinese settings UI** | Display names and descriptions of 36 settings translated; values unchanged, saved settings unaffected |
| **Symbol checking tools** | 17 scripts under `tools/` to quickly locate broken hooks after a Windows update |

**When not to use it**: if you only need a centered tray area, upstream is enough. This fork's value is 26H2 and later compatibility.

## Requirements

| Item | Requirement |
| --- | --- |
| OS | Windows 11 |
| Windhawk | Installed (<https://windhawk.net/>) |
| Other taskbar mods | **Disable** any that affect taskbar height or icon size |

This mod already handles taskbar height and icon size; running other mods for the same thing will conflict.

## Quick start

Two builds, differing only in the language of the settings UI:

| File | Settings UI |
| --- | --- |
| [`assembled-mod.cpp`](https://raw.githubusercontent.com/HoshimiSenya/windhawk-taskbar-centered-condensed/main/assembled-mod.cpp) | Chinese |
| [`assembled-mod-en.cpp`](https://raw.githubusercontent.com/HoshimiSenya/windhawk-taskbar-centered-condensed/main/assembled-mod-en.cpp) | English |

**Method 1: Windhawk UI** (recommended)

1. Copy the entire contents of the build you want
2. Open Windhawk → `Explore` → `Create a new mod`
3. `Ctrl+A` to select all, `Ctrl+V` to paste
4. Click **Compile Mod** in the top-left corner
5. Adjust settings after compiling

**Method 2: Replace the local source** (admin required)

Write the contents of the chosen build to:

```text
C:\ProgramData\Windhawk\ModsSource\local@taskbar-dock-like.wh.cpp
```

Then click **Recompile** on that mod in Windhawk.

**After installing**: the mod may be disabled in the registry and needs to be enabled manually.

## Settings

36 settings, all in the Windhawk settings UI. Key names stay in English (the code reads them by name); display text is translated.

### Size and layout

| Key | Name | Default | Notes |
| --- | --- | --- | --- |
| `TaskbarHeight` | Taskbar height | 74 | Height of the taskbar |
| `TaskbarIconSize` | Taskbar icon size | 42 | Values below 8 are clamped to 8 |
| `TaskbarButtonSize` | Taskbar button size | 72 | Width and height of buttons |
| `TaskbarOffsetY` | Vertical offset | 6 | Moves the taskbar up or down; same padding applied at top |
| `TrayTaskGap` | Tray/task gap | 10 | Gap between task area and tray area |
| `TaskbarBackgroundHorizontalPadding` | Background horizontal padding | 2 | Padding on both sides of the background |
| `FullWidthTaskbarBackground` | Full-width background | Off | Background spans the screen width, like the system default |
| `IgnoreShowDesktopButton` | Ignore Show Desktop button | Off | Excludes the button from width calculation |

### Corners

| Key | Name | Default | Notes |
| --- | --- | --- | --- |
| `TaskbarCornerRadius` | Taskbar corner radius | 22 | Corner curvature of the taskbar |
| `TaskButtonCornerRadius` | Task button corner radius | 18 | Corner curvature of each task button |
| `FlatTaskbarBottomCorners` | Flat bottom corners | Off | Bottom corners become square and hug the screen edge; overrides vertical offset |

### Background

| Key | Name | Default | Notes |
| --- | --- | --- | --- |
| `CustomizeTaskbarBackground` | Customize background | On | When off, skips all background changes and leaves it to other mods |
| `DisableCustomBlurBackground` | Disable custom blur | Off | Uses only the fallback color for a solid background |
| `TaskbarBackgroundOpacity` | Opacity | 100 | 0 fully transparent, 100 fully opaque |
| `TaskbarBackgroundTint` | Tint strength | 0 | Range 0-100, higher means stronger tint |
| `TaskbarBackgroundLuminosity` | Luminosity | 20 | Higher is more opaque, lower is more glass-like |
| `TaskbarBackgroundBlurAmount` | Blur amount | 30 | Gaussian blur strength |
| `TaskbarBackgroundTintColor` | Tint color | `{ThemeResource CardStrokeColorDefaultSolid}` | Accepts `#RRGGBB`, `#AARRGGBB` or a theme resource name |
| `TaskbarBackgroundTintSaturation` | Saturation | 200 | 0 grayscale, 100 normal, 200-500 boosted, max 500 |
| `TaskbarBackgroundInversion` | Background inversion | 10 | Inverts the blurred backdrop to boost contrast |
| `TaskbarBackgroundFallbackColor` | Fallback color | `{ThemeResource CardStrokeColorDefaultSolid}` | Used when blur is unavailable |

### Borders and dividers

| Key | Name | Default | Notes |
| --- | --- | --- | --- |
| `TaskbarBorderOpacity` | Border opacity | 10 | Opacity of the border and app dividers |
| `TaskbarBorderColorHex` | Border color | `#ffffff` | Hex format |
| `TaskbarBorderThickness` | Border thickness | 8 | Percentage 0-100 |
| `AppsDividerThickness` | Divider thickness | 8 | Percentage 0-100 |
| `AppsDividerVerticalScale` | Divider vertical scale | 40 | Percentage 0-100 |
| `AppsDividerAlignment` | Divider position | - | Upstream provides no description |
| `DividedAppNames` | Apps with dividers | Empty | App name fragments, `;` separated, case-insensitive, regex supported |
| `TrayAreaDivider` | Tray area divider | Off | Separates the tray area with its own divider |

### Tray area

| Key | Name | Default | Notes |
| --- | --- | --- | --- |
| `StyleTrayArea` | Style the tray area | Off | Tray icon size options only apply when enabled |
| `TrayIconSize` | Tray icon size | 15 | Minimum 15 |
| `TrayButtonSize` | Tray button size | 30 | Minimum 20 |

### Flyouts

| Key | Name | Default | Notes |
| --- | --- | --- | --- |
| `MoveFlyoutStartMenu` | Move Start menu | On | Aligns with the taskbar's size and position |
| `MoveFlyoutControlCenter` | Move Control Center | On | Same |
| `MoveFlyoutNotificationCenter` | Move Notification Center | On | Same |
| `AlignFlyoutInner` | Align flyouts inside | On | When off, 50% sits inside the taskbar bounds |

## How it works

```mermaid
flowchart LR
    A[Windhawk loads the mod] --> B[HookSymbols resolves signatures]
    B --> C{All REQUIRED resolved?}
    C -- No --> D[Mod init fails<br/>taskbar unchanged]
    C -- Yes --> E[Apply size and corners]
    E --> F[Apply background and border]
    F --> G[Reposition tray area and flyouts]
```

The mod injects into explorer.exe through Windhawk and hooks key functions in `taskbar.dll`, `Taskbar.View.dll` and related modules, rewriting the taskbar's layout calculation, background painting and window positions.

**Why 26H2 broke**: the third parameter of `CTaskBand::_UpdateItemIcon` changed from `vector<Variant>` to `vector<IconMetrics>`, and that hook was not marked `optional`. The failed symbol resolution aborted the whole mod's initialization.

This branch passes the third parameter through as an opaque pointer and lists all three signature variants as fallbacks, marked `optional` - that hook only triggers a settings reapply and is decorative, so it should never take the whole mod down.

## Building

**Do not edit `assembled-mod.cpp` by hand** - it is a build artifact and will be overwritten.

Sources live under `mod-parts/` and are merged by a Python script:

```bash
python assemble-mod.py
```

Edit files in `mod-parts/`, then regenerate.

## Known issues

- **The registry entry may still be disabled.** Enable it manually in Windhawk after installing.
- **A Windows update may break it.** Upstream hook signatures change between builds; if it stops working, check with the scripts under `tools/`:

| Script | Purpose |
| --- | --- |
| `tools/entry_check.py` | Lists which hooks fail to resolve and whether they are optional |
| `tools/authoritative_check.py` | Full signature comparison |
| `tools/rawscan.py` / `tools/pdbdump.py` | Extract symbols from a PDB |
| `tools/diff_sigs.py` | Diff signatures between two builds |

## Credits

Original author [DarkionAvey](https://github.com/DarkionAvey), plus those credited in the upstream README:

- [Michael Maltsev (m417z)](https://github.com/m417z)
- [Valentin Radu (valinet)](https://github.com/valinet)
- [TranslucentTB team](https://github.com/translucenttb/translucenttb)

## Recommended mods

- [Taskbar Fluent Media Player](https://windhawk.net/mods/taskbar-fluent-media-player) (set player position to Tray)
- [Smart Auto Hide for Taskbar](https://windhawk.net/mods/taskbar-auto-hide-when-maximized)
- [Taskbar Auto-Hide Speed/Frame Rate](https://windhawk.net/mods/taskbar-auto-hide-speed)
- [Show All Tray Icons](https://windhawk.net/mods/taskbar-notification-icons-show-all)

## Feedback

Upstream issues: <https://github.com/DarkionAvey/windhawk-taskbar-centered-condensed/issues>

For 26H2-specific problems in this fork, file them at <https://github.com/HoshimiSenya/windhawk-taskbar-centered-condensed/issues>.

## License

The upstream repository **ships no open-source license**, and this fork keeps that status. Code rights belong to the original author DarkionAvey; the adaptation and translation in this branch carry no license either.
