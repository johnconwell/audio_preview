# -*- mode: python ; coding: utf-8 -*-
# PyInstaller build configuration for Audio Preview.
# Run by build.bat:  python -m PyInstaller audio_preview.spec --noconfirm
#
# Produces a one-folder, windowed build in dist/Audio Preview/.
# PyInstaller's PySide6 hooks collect the Qt Multimedia plugins and the
# FFmpeg libraries they need because QtMultimedia is imported.

import os

ROOT = SPECPATH
SRC = os.path.join(ROOT, "src")

a = Analysis(
    [os.path.join(SRC, "audio_preview", "__main__.py")],
    pathex=[SRC],
    binaries=[],
    datas=[],
    hiddenimports=["PySide6.QtMultimedia"],
    hookspath=[],
    runtime_hooks=[],
    # Large Qt modules the app does not use.
    excludes=[
        "tkinter",
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtWebEngineQuick",
        "PySide6.Qt3DCore",
        "PySide6.Qt3DRender",
        "PySide6.QtQuick",
        "PySide6.QtQuick3D",
        "PySide6.QtQml",
        "PySide6.QtPdf",
        "PySide6.QtCharts",
        "PySide6.QtDataVisualization",
        "PySide6.QtGraphs",
        "PySide6.QtDesigner",
        "PySide6.QtSql",
        "PySide6.QtTest",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Audio Preview",
    debug=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="Audio Preview",
)
