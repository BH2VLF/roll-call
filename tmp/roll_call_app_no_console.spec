# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['roll_call_app.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('tools', 'tools'),
        ('app_config.ini', '.'),
        ('city_data.pkl', '.'),
        ('master_call_sign_library.db', '.'),
        ('call_sign_history.db', '.'),
        ('CRAC.ico', '.')
    ],
    hiddenimports=[
        'PIL',
        'PIL._imagingtk',
        'PIL._tkinter_finder',
        'reportlab',
        'reportlab.lib',
        'reportlab.pdfbase',
        'reportlab.pdfbase.ttfonts',
        'docx',
        'sqlite3',
        'requests',
        'configparser',
        'pickle',
        'hashlib',
        'threading',
        'time',
        'csv',
        're',
        'io'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='roll_call_app',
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
    icon='CRAC.ico'
)