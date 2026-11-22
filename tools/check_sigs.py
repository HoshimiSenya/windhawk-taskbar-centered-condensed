"""Check the mod's required symbols against a fresh PDB symbol dump."""
import re
import sys

SIGS = [
    # taskbar.dll
    ("taskbar.dll", "public: virtual void __cdecl CTaskBand::RemoveIcon(struct ITaskItem *)"),
    ("taskbar.dll", "protected: void __cdecl CTaskBand::_UpdateItemIcon(struct ITaskGroup *,struct ITaskItem *)"),
    ("taskbar.dll", "protected: static __int64 __cdecl CImpWndProc::s_WndProc(struct HWND__ *,unsigned int,unsigned __int64,__int64)"),
    ("taskbar.dll", "protected: static __int64 __cdecl CTraySearchControl::s_WndProc(struct HWND__ *,unsigned int,unsigned __int64,__int64)"),
    ("taskbar.dll", "private: virtual __int64 __cdecl CSecondaryTaskBand::v_WndProc(struct HWND__ *,unsigned int,unsigned __int64,__int64)"),
    ("taskbar.dll", "protected: virtual __int64 __cdecl CTaskBand::v_WndProc(struct HWND__ *,unsigned int,unsigned __int64,__int64)"),
    ("taskbar.dll", "protected: virtual __int64 __cdecl CTaskListWnd::v_WndProc(struct HWND__ *,unsigned int,unsigned __int64,__int64)"),
    ("taskbar.dll", "protected: long __cdecl CTaskBand::_InsertItem(struct HWND__ *,struct ITaskItem * *,struct HWND__ *,struct HWND__ *)"),
    ("taskbar.dll", "protected: void __cdecl CTaskBand::_UpdateAllIcons(void)"),
    ("taskbar.dll", "public: virtual void __cdecl CTaskBand::TaskOrderChanged(struct ITaskGroup *,int)"),
    ("taskbar.dll", "protected: void __cdecl CTaskBand::_ProcessWindowDestroyed(struct HWND__ *)"),
    ("taskbar.dll", "public: void __cdecl TrayUI::_Hide(void)"),
    ("taskbar.dll", "private: void __cdecl CSecondaryTray::_AutoHide(bool)"),
    ("taskbar.dll", "public: virtual __int64 __cdecl TrayUI::WndProc(struct HWND__ *,unsigned int,unsigned __int64,__int64,bool *)"),
    ("taskbar.dll", "private: virtual __int64 __cdecl CSecondaryTray::v_WndProc(struct HWND__ *,unsigned int,unsigned __int64,__int64)"),
    ("taskbar.dll", "public: virtual int __cdecl winrt::impl::produce<struct winrt::WindowsUdk::UI::Shell::implementation::TaskbarSettings,struct winrt::WindowsUdk::UI::Shell::ITaskbarSettings>::get_Alignment(int *)"),
    ("taskbar.dll", "protected: long __cdecl CTaskListWnd::_ComputeJumpViewPosition(struct ITaskBtnGroup *,int,struct Windows::Foundation::Point &,enum Windows::UI::Xaml::HorizontalAlignment &,enum Windows::UI::Xaml::VerticalAlignment &)const "),
    ("taskbar.dll", "public: void __cdecl TrayUI::_OnDPIChanged(void)"),
    # Taskbar.View.dll
    ("Taskbar.View.dll", "public: static void __cdecl TaskbarTelemetry::StartItemEntranceAnimation<bool const &>(bool const &)"),
    ("Taskbar.View.dll", "public: static void __cdecl TaskbarTelemetry::StartItemPlateEntranceAnimation<bool const &>(bool const &)"),
    ("Taskbar.View.dll", "public: static void __cdecl TaskbarTelemetry::StartHideAnimationCompleted(void)"),
    ("Taskbar.View.dll", "public: static void __cdecl TaskbarTelemetry::StartEntranceAnimationCompleted(void)"),
]

FILES = {
    "taskbar.dll": "symbols/Taskbar_new.txt",
    "Taskbar.View.dll": "symbols/TaskbarView_new.txt",
}


def norm(s):
    return re.sub(r"\s+", " ", s.strip())


def main():
    syms = {}
    for dll, path in FILES.items():
        with open(path, encoding="utf-8") as f:
            syms[dll] = {norm(line) for line in f}

    missing = []
    for dll, sig in SIGS:
        n = norm(sig)
        if n in syms[dll]:
            print("OK      %-16s %s" % (dll, n[:100]))
        else:
            missing.append((dll, n))
            print("MISSING %-16s %s" % (dll, n[:100]))

    print("\n=== %d missing ===" % len(missing))
    for dll, n in missing:
        print("\n--- %s: %s" % (dll, n))
        cls = re.search(r"(\w+)::", n)
        cls_name = cls.group(1) if cls else ""
        meth = re.search(r"::(\w+)\(", n)
        meth_name = meth.group(1) if meth else ""
        needle = "%s::%s" % (cls_name, meth_name)
        cands = sorted(x for x in syms[dll] if needle in x)
        for c in cands[:12]:
            print("    cand:", c[:170])
        if not cands:
            print("    (no candidate containing %s)" % needle)


if __name__ == "__main__":
    main()
