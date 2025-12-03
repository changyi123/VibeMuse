from setuptools import setup
import py2app
import os

APP = ['vibescribe_desktop.py']
DATA_FILES = [
    ('core', [
        'core/__init__.py',
        'core/audio_recorder.py',
        'core/speech_recognizer.py',
        'core/text_enhancer.py',
        'core/keyboard_controller.py',
        'core/config_manager.py',
        'core/unified_subprocess_editor.py',
        'core/simple_recording_indicator.py',
        'core/simple_standalone_editor.py'
    ]),
    ('utils', [
        'utils/__init__.py',
        'utils/logger.py'
    ])
]

OPTIONS = {
    'argv_emulation': False,
    'iconfile': 'icon.icns' if os.path.exists('icon.icns') else None,
    'plist': {
        'CFBundleName': 'VibeScribe',
        'CFBundleDisplayName': 'VibeScribe 语音助手',
        'CFBundleIdentifier': 'com.vibescribe.app',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSMicrophoneUsageDescription': 'VibeScribe 需要访问麦克风来录制语音',
        'NSAppleEventsUsageDescription': 'VibeScribe 需要发送按键事件来实现自动输入',
        'NSSystemAdministrationUsageDescription': 'VibeScribe 需要辅助功能权限来监听全局热键',
        'LSUIElement': True,  # 不在 Dock 中显示
        'NSHighResolutionCapable': True,
        'LSBackgroundOnly': False,
        'NSRequiresAquaSystemAppearance': False
    },
    'packages': ['tkinter', 'PIL', 'pystray', 'whisper', 'torch', 'numpy', 'pynput'],
    'includes': [
        'tkinter', 'tkinter.ttk', 'tkinter.messagebox', 'tkinter.font',
        'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageTk',
        'pystray', 'pystray.MenuItem', 'pystray.Menu',
        'whisper', 'torch', 'numpy', 'scipy',
        'pyperclip', 'pynput.keyboard', 'pynput.mouse', 'pynput._util.darwin',
        'requests', 'json'
    ],
    'excludes': [],
    'resources': [],
    'frameworks': []
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)