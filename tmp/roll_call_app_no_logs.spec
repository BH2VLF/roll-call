# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['roll_call_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('call_sign_history.db', '.'),
        ('master_call_sign_library.db', '.'),
        ('app_config.ini', '.'),
        ('city_data.pkl', '.'),
        ('tools', 'tools')
    ],
    hiddenimports=['PIL', 'PIL._imagingtk', 'PIL._tkinter_finder'],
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
    name='roll_call_app_no_logs',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不带控制台日志
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['CRAC.ico'],
    onefile=True,
)
