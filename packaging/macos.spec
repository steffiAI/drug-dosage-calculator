# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for the macOS build (.app bundle).

Build from the repository root:
    uv run pyinstaller packaging/macos.spec
"""

import os

from PyInstaller.utils.hooks import collect_data_files

ROOT = os.path.abspath(os.path.join(SPECPATH, '..'))

block_cipher = None

excludes = [
    'numpy',
    'pandas',
    'scipy',
    'matplotlib',
    'IPython',
    'jupyter',
    'notebook',
    'numba',
    'PyQt5',
    'zmq',
    'jedi',
    'parso',
    'pygments',
    'jinja2',
    'certifi',
    'lxml',
    'openpyxl',
    'pytest',
    'setuptools',
    'distutils',
]
# PIL is NOT excluded here - the CTk build needs it for CTkImage/Image.open,
# unlike the old tkinter build.

a = Analysis(
    [os.path.join(ROOT, 'main.py')],
    pathex=[os.path.join(ROOT, 'src')],
    binaries=[],
    datas=[
        (os.path.join(ROOT, 'assets'), 'assets'),  # icon.ico, pill3.png, icons/ - matches _asset_path()'s lookup
        *collect_data_files('customtkinter'),  # CTk's own fonts + theme JSONs
    ],
    hiddenimports=[
        'pubchempy',
        'calculators',
        'data_storage',
        'formatters',
        'gui_integration_ctk',
        'pubchem_api',
        'font_manager',
        'pdf_export',
        'darkdetect',
        'PIL._tkinter_finder',
        'reportlab',
        'reportlab.pdfgen',
        'reportlab.lib.pagesizes',
        'reportlab.lib.styles',
        'reportlab.lib.units',
        'reportlab.platypus',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='DrugCalculator',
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
    icon=os.path.join(ROOT, 'assets', 'appicon.png'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    name='DrugCalculator',
)

app = BUNDLE(
    coll,
    name='DrugCalculator.app',
    icon=os.path.join(ROOT, 'assets', 'appicon.png'),
    bundle_identifier='com.steffiai.drugcalculator',
    version='3.2.1',
    info_plist={
        'CFBundleName': 'Drug Calculator',
        'CFBundleDisplayName': 'Drug Calculator',
        'CFBundleShortVersionString': '3.2.1',
        'CFBundleVersion': '3.2.1',
        'NSHighResolutionCapable': True,
        'NSRequiresAquaSystemAppearance': False,
    },
)
