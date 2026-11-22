"""Compare MSVC-mangled symbols for the classes this mod hooks: old (cached) vs new PDB."""
import os
import subprocess
import sys
import glob

CACHE = r"C:\ProgramData\Windhawk\Engine\Symbols"
NEW = {
    "Taskbar": "symbols/Taskbar_new.txt",
    "Taskbar.View": "symbols/TaskbarView_new.txt",
}

KEYS = [
    "?RemoveIcon@CTaskBand@@",
    "?_UpdateItemIcon@CTaskBand@@",
    "?s_WndProc@CImpWndProc@@",
    "?s_WndProc@CTraySearchControl@@",
    "?v_WndProc@CSecondaryTaskBand@@",
    "?v_WndProc@CTaskBand@@",
    "?v_WndProc@CTaskListWnd@@",
    "?_InsertItem@CTaskBand@@",
    "?_UpdateAllIcons@CTaskBand@@",
    "?TaskOrderChanged@CTaskBand@@",
    "?_ProcessWindowDestroyed@CTaskBand@@",
    "?_Hide@TrayUI@@",
    "?_AutoHide@CSecondaryTray@@",
    "?WndProc@TrayUI@@",
    "?v_WndProc@CSecondaryTray@@",
    "?get_Alignment@",
    "?_ComputeJumpViewPosition@CTaskListWnd@@",
    "?_OnDPIChanged@TrayUI@@",
    "?StartItemEntranceAnimation@",
    "?StartItemPlateEntranceAnimation@",
    "?StartHideAnimationCompleted@",
    "?StartEntranceAnimationCompleted@",
    "?UpdateWindowRegion@StartSizingFrame@StartDocked@@",
]


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return [l.rstrip("\n") for l in f]


def dump_pdb(pdb_path, out):
    if not os.path.exists(out):
        subprocess.run([sys.executable, "-I", "tools/pdbdump.py", "pdb", pdb_path, out],
                       check=True, capture_output=True)
    return load(out)


def newest_cached(name):
    dirs = sorted(glob.glob(os.path.join(CACHE, name + ".pdb", "*")),
                  key=lambda d: os.path.getmtime(d), reverse=True)
    return dirs


def main():
    new_syms = {k: load(v) for k, v in NEW.items()}

    for module, newfile in NEW.items():
        dirs = newest_cached(module)
        print("=" * 90)
        print("%s   (cached PDBs: %d)" % (module, len(dirs)))
        for d in dirs:
            pdb = os.path.join(d, module + ".pdb")
            tag = os.path.basename(d)[:8]
            old = dump_pdb(pdb, "symbols/%s_%s.txt" % (module.replace(".", ""), tag))
            print("-" * 90)
            print("cached %s: %d symbols" % (tag, len(old)))
            for key in KEYS:
                old_hits = [s for s in old if key in s]
                if not old_hits:
                    continue
                new_hits = [s for s in new_syms[module] if key in s]
                same = set(old_hits) & set(new_hits)
                status = "SAME" if set(old_hits) == set(new_hits) else "CHANGED"
                print("  [%s] %s" % (status, key))
                if status == "CHANGED":
                    for s in old_hits:
                        print("      old:", s)
                    for s in new_hits:
                        print("      new:", s)
            break  # newest only


if __name__ == "__main__":
    main()
