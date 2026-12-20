# pyinstaller --noconfirm parkur.spec
import sys

from PyInstaller.utils.hooks import collect_submodules, copy_metadata

a = Analysis(["desktop.py"], datas=[("parkur/web", "parkur/web"), ("parkur/suites", "parkur/suites"), *copy_metadata("mcp")],
             hiddenimports=collect_submodules("uvicorn") + ["parkur.mcp_server", "parkur.cli"], excludes=["tkinter", "pytest"])
icon = {"darwin": "assets/parkur.icns", "win32": "assets/parkur.ico"}.get(sys.platform)
exe = EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name="Parkur", console=False, icon=icon)
extra = [EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name="parkur-mcp", console=True, icon=icon)] if sys.platform == "win32" else []
coll = COLLECT(exe, *extra, a.binaries, a.datas, name="Parkur")
if sys.platform == "darwin":
    app = BUNDLE(coll, name="Parkur.app", icon=icon, bundle_identifier="io.github.mstfbiccer.parkur", info_plist={
        "CFBundleShortVersionString": "0.1.1", "NSHighResolutionCapable": True,
        "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True},
        "NSAppleEventsUsageDescription": "Colab girişi için Terminal penceresi açar."})
