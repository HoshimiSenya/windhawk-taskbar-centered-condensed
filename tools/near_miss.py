"""For each mod signature that misses, find near-miss candidates so we can tell
'real signature regression' from 'lives in another module'."""
import re
import sys

MISSES = [
    "SystemTrayController::GetFrameSize",
    "SystemTraySecondaryController::GetFrameSize",
    "StartSizingFrame::UpdateWindowRegion",
    "SystemTrayController::UpdateFrameSize",
    "SearchButtonBase::UpdateButtonPadding",
    "_UpdateItemIcon",
    "SystemTrayFrame>::Height",
    "TaskbarFrame>::Height",
    "TaskbarFrame>::MaxHeight",
    "ResourceDictionary,:",
    "GetIconHeight",
]

POOLS = {
    "Taskbar": "symbols/Taskbar_new.txt",
    "Taskbar.View": "symbols/TaskbarView_new.txt",
}


def main():
    pats = {}
    for name, path in POOLS.items():
        with open(path, encoding="utf-8", errors="replace") as f:
            pats[name] = [l.rstrip("\n") for l in f]

    for m in MISSES:
        print("=" * 100)
        print("SEARCH:", m)
        found = False
        for name, syms in pats.items():
            hits = [s for s in syms if m.split("::")[-1].split(">")[0].strip(":") in s
                    and all(tok in s for tok in m.replace(">::", "::").split("::") if tok)]
            if not hits:
                # looser: any symbol containing the whole 'Class::Method' tail
                tail = m.split("::")[-1].split(">")[-1].strip(":")
                hits = [s for s in syms if tail and tail in s and
                        any(prefix in s for prefix in ["SystemTray", "StartSizingFrame", "SearchButtonBase",
                                                       "UpdateItemIcon", "TaskbarFrame", "ResourceDictionary",
                                                       "IconHeight"])]
            if hits:
                found = True
                print("  --", name, "(%d)" % len(hits))
                for h in hits[:8]:
                    print("     ", h[:190])
        if not found:
            print("  (not in checked modules - probably another DLL)")


if __name__ == "__main__":
    main()
