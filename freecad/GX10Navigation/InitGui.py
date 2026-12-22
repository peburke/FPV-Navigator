def _start_gx10():
    import FreeCAD as App, FreeCADGui as Gui
    from pathlib import Path
    import traceback
    try:
        path = Path(App.getUserAppDataDir()) / "Macro" / "RadioMaster.FCMacro"
        if not hasattr(Gui, "radioPanel"):
            exec(compile(path.read_bytes(), str(path), "exec"), {"__file__": str(path), "__name__": "gx10_navigation"})
    except Exception:
        App.Console.PrintError("GX10 startup failed\n" + traceback.format_exc())

from PySide import QtCore as _gx_core
_gx_core.QTimer.singleShot(1200, _start_gx10)
