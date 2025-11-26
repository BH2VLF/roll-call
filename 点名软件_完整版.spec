# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['roll_call_app.py'],
    pathex=[],
    binaries=[],
    datas=[('roll_call_app.py', '.'), ('app_config.ini', '.'), ('tools', 'tools'), ('city_data.pkl', '.'), ('*.db', '.')],
    hiddenimports=['PIL._tkinter_finder', 'tkinter.ttk', 'sqlite3', 'requests', 'reportlab', 'docx', 'pickle', 'configparser'],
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
    a.binaries,
    a.datas,
    [],
    name='点名软件_完整版',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['CRAC.ico'],
)
