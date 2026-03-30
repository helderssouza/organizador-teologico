# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path


root = Path(r"C:\organizador_teologico")
datas = [
    (str(root / "app.py"), "."),
    (str(root / "app_config.py"), "."),
    (str(root / "organizador_teologico.py"), "."),
    (str(root / "deduplicar_teologia.py"), "."),
    (str(root / "gerar_catalogo_xlsx.py"), "."),
    (str(root / "streamlit_app.py"), "."),
    (str(root / ".streamlit" / "config.toml"), ".streamlit"),
]


a = Analysis(
    ["teoliv_launcher.py"],
    pathex=[str(root)],
    binaries=[],
    datas=datas,
    hiddenimports=["streamlit.web.cli", "streamlit.web.bootstrap", "openpyxl", "et_xmlfile"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="TEOliv",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="TEOliv",
)
