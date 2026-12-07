# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller one-file build for Windows.

Run from the project directory with:
    python -m PyInstaller --noconfirm --clean WanderWise.spec
"""

from pathlib import Path
from PyInstaller.utils.hooks import collect_all

PROJECT_DIR = Path(SPECPATH).resolve()

datas = [
    (str(PROJECT_DIR / "assets"), "assets"),
]
binaries = []
hiddenimports = []

# Collect package data/templates and dynamic imports used by the map and PDF
# exporters. PyInstaller's normal analysis handles their ordinary imports.
for package_name in ("folium", "branca", "xyzservices", "reportlab", "PIL"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package_name)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

a = Analysis(
    [str(PROJECT_DIR / "app.py")],
    pathex=[str(PROJECT_DIR)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

# One-file, windowed executable: end users launch WanderWise.exe directly.
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="WanderWise",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(PROJECT_DIR / "assets" / "wanderwise.ico"),
)
