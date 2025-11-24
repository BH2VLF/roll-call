# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['roll_call_app.py'],
    pathex=['.'],
    binaries=[],
    datas=[('tools', 'tools'), ('app_config.ini', '.'), ('city_data.pkl', '.'), ('master_call_sign_library.db', '.'), ('call_sign_history.db', '.')],
    hiddenimports=['PIL', 'PIL._imagingtk', 'PIL._tkinter_finder', 'reportlab', 'reportlab.lib', 'reportlab.pdfbase', 'reportlab.pdfbase.ttfonts', 'docx', 'sqlite3', 'requests', 'configparser', 'pickle', 'hashlib', 'threading', 'time', 'csv', 're', 'io'],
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
    name='roll_call_app_console',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['CRAC.ico'],
)
