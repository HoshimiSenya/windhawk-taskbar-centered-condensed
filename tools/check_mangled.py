"""Search MSVC-mangled symbol names in a dumped PDB symbol list.

Windhawk resolves mod hook signatures by matching the undecorated C++ signature
against the PDB's public symbols (which are MSVC-mangled). So to know whether a
signature still resolves, we look for its mangled form.

MSVC member function mangling is:
    ?<method>@<class>@@<access><cv><callconv><ret><params>@Z

so "does CTaskBand::RemoveIcon still exist" becomes a substring search for
"?RemoveIcon@CTaskBand@@".
"""
import re
import sys

# (dll, class::method search key, description)
KEYS = [
    ("taskbar.dll", "?RemoveIcon@CTaskBand@@", "CTaskBand::RemoveIcon"),
    ("taskbar.dll", "?_UpdateItemIcon@CTaskBand@@", "CTaskBand::_UpdateItemIcon"),
    ("taskbar.dll", "?s_WndProc@CImpWndProc@@", "CImpWndProc::s_WndProc"),
    ("taskbar.dll", "?s_WndProc@CTraySearchControl@@", "CTraySearchControl::s_WndProc"),
    ("taskbar.dll", "?v_WndProc@CSecondaryTaskBand@@", "CSecondaryTaskBand::v_WndProc"),
    ("taskbar.dll", "?v_WndProc@CTaskBand@@", "CTaskBand::v_WndProc"),
    ("taskbar.dll", "?v_WndProc@CTaskListWnd@@", "CTaskListWnd::v_WndProc"),
    ("taskbar.dll", "?_InsertItem@CTaskBand@@", "CTaskBand::_InsertItem"),
    ("taskbar.dll", "?_UpdateAllIcons@CTaskBand@@", "CTaskBand::_UpdateAllIcons"),
    ("taskbar.dll", "?TaskOrderChanged@CTaskBand@@", "CTaskBand::TaskOrderChanged"),
    ("taskbar.dll", "?_ProcessWindowDestroyed@CTaskBand@@", "CTaskBand::_ProcessWindowDestroyed"),
    ("taskbar.dll", "?_Hide@TrayUI@@", "TrayUI::_Hide"),
    ("taskbar.dll", "?_AutoHide@CSecondaryTray@@", "CSecondaryTray::_AutoHide"),
    ("taskbar.dll", "?WndProc@TrayUI@@", "TrayUI::WndProc"),
    ("taskbar.dll", "?v_WndProc@CSecondaryTray@@", "CSecondaryTray::v_WndProc"),
    ("taskbar.dll", "?get_Alignment@", "TaskbarSettings::get_Alignment"),
    ("taskbar.dll", "?_ComputeJumpViewPosition@CTaskListWnd@@", "CTaskListWnd::_ComputeJumpViewPosition"),
    ("taskbar.dll", "?_OnDPIChanged@TrayUI@@", "TrayUI::_OnDPIChanged"),
    ("Taskbar.View.dll", "?StartItemEntranceAnimation@", "TaskbarTelemetry::StartItemEntranceAnimation"),
    ("Taskbar.View.dll", "?StartItemPlateEntranceAnimation@", "TaskbarTelemetry::StartItemPlateEntranceAnimation"),
    ("Taskbar.View.dll", "?StartHideAnimationCompleted@", "TaskbarTelemetry::StartHideAnimationCompleted"),
    ("Taskbar.View.dll", "?StartEntranceAnimationCompleted@", "TaskbarTelemetry::StartEntranceAnimationCompleted"),
]

FILES = {
    "taskbar.dll": "symbols/Taskbar_new.txt",
    "Taskbar.View.dll": "symbols/TaskbarView_new.txt",
}

# Also the classes the mod relies on indirectly (checked by name only).
CLASSES = [
    ("taskbar.dll", "@CTaskBand@@", "class CTaskBand"),
    ("taskbar.dll", "@TrayUI@@", "class TrayUI"),
    ("taskbar.dll", "@CTaskListWnd@@", "class CTaskListWnd"),
    ("taskbar.dll", "@CSecondaryTray@@", "class CSecondaryTray"),
    ("taskbar.dll", "@CSecondaryTaskBand@@", "class CSecondaryTaskBand"),
    ("taskbar.dll", "@CImpWndProc@@", "class CImpWndProc"),
    ("taskbar.dll", "@CTraySearchControl@@", "class CTraySearchControl"),
    ("Taskbar.View.dll", "@TaskbarTelemetry@@", "class TaskbarTelemetry"),
]


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return [line.rstrip("\n") for line in f]


def main():
    syms = {dll: load(p) for dll, p in FILES.items()}

    print("=== class presence ===")
    for dll, key, label in CLASSES:
        n = sum(1 for s in syms[dll] if key in s)
        print("%-6s %-42s %s" % ("OK" if n else "ABSENT", label, "%d symbols" % n))

    print("\n=== member function presence ===")
    missing = []
    for dll, key, label in KEYS:
        hits = [s for s in syms[dll] if key in s]
        if hits:
            print("OK      %-45s %d match(es)" % (label, len(hits)))
            for h in hits[:4]:
                print("            ", h)
        else:
            missing.append((dll, key, label))
            print("MISSING %-45s" % label)

    print("\n%d missing of %d" % (len(missing), len(KEYS)))


if __name__ == "__main__":
    main()
