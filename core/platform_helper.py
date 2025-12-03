"""
跨平台兼容性助手模块
提供Windows、macOS、Linux的统一接口
"""

import sys
import os
import subprocess
import platform
from pathlib import Path
from typing import Optional, Tuple, List
from utils.logger import setup_logger

logger = setup_logger(__name__)


class PlatformHelper:
    """跨平台助手类"""
    
    def __init__(self):
        self.system = platform.system()  # Windows, Darwin(macOS), Linux
        self.platform = sys.platform      # win32, darwin, linux
        self.is_windows = self.system == 'Windows'
        self.is_macos = self.system == 'Darwin'
        self.is_linux = self.system == 'Linux'
        
        # 获取系统版本信息
        self.version = platform.version()
        self.release = platform.release()
        
        logger.info(f"平台检测: {self.system} {self.release} ({self.platform})")
    
    def get_app_data_dir(self) -> Path:
        """获取应用数据目录"""
        if self.is_windows:
            # Windows: %APPDATA%/VibeMuse
            app_data = os.getenv('APPDATA', os.path.expanduser('~'))
            return Path(app_data) / 'VibeMuse'
        elif self.is_macos:
            # macOS: ~/Library/Application Support/VibeMuse
            return Path.home() / 'Library' / 'Application Support' / 'VibeMuse'
        else:
            # Linux: ~/.config/VibeMuse
            config_dir = os.getenv('XDG_CONFIG_HOME', os.path.expanduser('~/.config'))
            return Path(config_dir) / 'VibeMuse'
    
    def get_log_dir(self) -> Path:
        """获取日志目录"""
        if self.is_windows:
            # Windows: %LOCALAPPDATA%/VibeMuse/Logs
            local_app_data = os.getenv('LOCALAPPDATA', os.path.expanduser('~'))
            return Path(local_app_data) / 'VibeMuse' / 'Logs'
        elif self.is_macos:
            # macOS: ~/Library/Logs/VibeMuse
            return Path.home() / 'Library' / 'Logs' / 'VibeMuse'
        else:
            # Linux: ~/.local/share/VibeMuse/logs
            data_dir = os.getenv('XDG_DATA_HOME', os.path.expanduser('~/.local/share'))
            return Path(data_dir) / 'VibeMuse' / 'logs'
    
    def get_cache_dir(self) -> Path:
        """获取缓存目录"""
        if self.is_windows:
            # Windows: %TEMP%/VibeMuse
            temp_dir = os.getenv('TEMP', os.path.expanduser('~/AppData/Local/Temp'))
            return Path(temp_dir) / 'VibeMuse'
        elif self.is_macos:
            # macOS: ~/Library/Caches/VibeMuse
            return Path.home() / 'Library' / 'Caches' / 'VibeMuse'
        else:
            # Linux: ~/.cache/VibeMuse
            cache_dir = os.getenv('XDG_CACHE_HOME', os.path.expanduser('~/.cache'))
            return Path(cache_dir) / 'VibeMuse'
    
    def ensure_directories(self):
        """确保所有必要的目录存在"""
        dirs = [
            self.get_app_data_dir(),
            self.get_log_dir(),
            self.get_cache_dir()
        ]
        
        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"确保目录存在: {dir_path}")
    
    def get_python_executable(self) -> str:
        """获取Python可执行文件路径"""
        if self.is_windows:
            # Windows优先使用python，其次python3
            for cmd in ['python', 'python3', 'py']:
                if self._command_exists(cmd):
                    return cmd
        else:
            # Unix系统优先使用python3
            for cmd in ['python3', 'python']:
                if self._command_exists(cmd):
                    return cmd
        
        # 返回sys.executable作为后备
        return sys.executable
    
    def _command_exists(self, command: str) -> bool:
        """检查命令是否存在"""
        try:
            if self.is_windows:
                result = subprocess.run(['where', command], 
                                     capture_output=True, 
                                     text=True, 
                                     shell=True)
            else:
                result = subprocess.run(['which', command], 
                                     capture_output=True, 
                                     text=True)
            return result.returncode == 0
        except:
            return False
    
    def check_microphone_permission(self) -> Tuple[bool, str]:
        """检查麦克风权限"""
        if self.is_windows:
            # Windows 10/11 需要在设置中授权
            # 检查注册表或尝试访问麦克风
            try:
                import sounddevice as sd
                # 尝试列出音频设备
                devices = sd.query_devices()
                if devices:
                    return True, "麦克风权限正常"
                return False, "未检测到麦克风设备"
            except Exception as e:
                return False, f"麦克风访问错误: {e}"
                
        elif self.is_macos:
            # macOS需要在系统偏好设置中授权
            # 可以通过tccutil检查，但需要管理员权限
            return True, "请在系统偏好设置 > 安全性与隐私 > 隐私 > 麦克风中授权"
            
        else:
            # Linux通常不需要特殊权限
            try:
                import sounddevice as sd
                devices = sd.query_devices()
                if devices:
                    return True, "麦克风权限正常"
                return False, "未检测到麦克风设备"
            except:
                return False, "请检查音频系统配置"
    
    def check_keyboard_permission(self) -> Tuple[bool, str]:
        """检查键盘监听权限"""
        if self.is_windows:
            # Windows不需要特殊权限
            return True, "键盘监听权限正常"
            
        elif self.is_macos:
            # macOS需要辅助功能权限
            return True, "请在系统偏好设置 > 安全性与隐私 > 隐私 > 辅助功能中授权"
            
        else:
            # Linux可能需要将用户添加到input组
            import os
            groups = os.getgroups()
            # 检查是否在input组中（组ID可能不同）
            return True, "如遇权限问题，请将用户添加到input组: sudo usermod -a -G input $USER"
    
    def get_system_info(self) -> dict:
        """获取系统信息"""
        info = {
            'system': self.system,
            'platform': self.platform,
            'version': self.version,
            'release': self.release,
            'machine': platform.machine(),
            'processor': platform.processor(),
            'python_version': platform.python_version(),
            'python_implementation': platform.python_implementation(),
        }
        
        # 添加特定平台信息
        if self.is_windows:
            info['windows_edition'] = platform.win32_edition() if hasattr(platform, 'win32_edition') else 'Unknown'
            info['windows_version'] = platform.win32_ver()
        elif self.is_macos:
            info['macos_version'] = platform.mac_ver()[0]
        elif self.is_linux:
            try:
                info['linux_distribution'] = self._get_linux_distribution()
            except:
                info['linux_distribution'] = 'Unknown'
                
        return info
    
    def _get_linux_distribution(self) -> str:
        """获取Linux发行版信息"""
        try:
            # 尝试读取/etc/os-release
            if os.path.exists('/etc/os-release'):
                with open('/etc/os-release', 'r') as f:
                    lines = f.readlines()
                    for line in lines:
                        if line.startswith('PRETTY_NAME='):
                            return line.split('=')[1].strip().strip('"')
        except:
            pass
        
        # 使用platform模块（可能已弃用）
        try:
            import distro
            return f"{distro.name()} {distro.version()}"
        except:
            return "Unknown Linux"
    
    def get_default_font(self) -> Tuple[str, int]:
        """获取平台默认字体"""
        if self.is_windows:
            return ('Segoe UI', 11)
        elif self.is_macos:
            return ('SF Pro Text', 12)
        else:
            return ('Ubuntu', 11)
    
    def get_monospace_font(self) -> Tuple[str, int]:
        """获取平台等宽字体"""
        if self.is_windows:
            return ('Consolas', 11)
        elif self.is_macos:
            return ('SF Mono', 12)
        else:
            return ('Ubuntu Mono', 11)
    
    def open_file_manager(self, path: str):
        """在文件管理器中打开路径"""
        path = os.path.abspath(path)
        
        if self.is_windows:
            os.startfile(path)
        elif self.is_macos:
            subprocess.run(['open', path])
        else:
            # Linux - 尝试常见的文件管理器
            for cmd in ['xdg-open', 'nautilus', 'dolphin', 'thunar']:
                if self._command_exists(cmd):
                    subprocess.run([cmd, path])
                    break
    
    def show_notification(self, title: str, message: str, icon_path: Optional[str] = None):
        """显示系统通知"""
        try:
            if self.is_windows:
                # Windows 10/11 toast notification
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                toaster.show_toast(title, message, icon_path=icon_path, duration=5)
                
            elif self.is_macos:
                # macOS notification
                script = f'display notification "{message}" with title "{title}"'
                subprocess.run(['osascript', '-e', script])
                
            else:
                # Linux - 使用notify-send
                if self._command_exists('notify-send'):
                    cmd = ['notify-send', title, message]
                    if icon_path:
                        cmd.extend(['-i', icon_path])
                    subprocess.run(cmd)
                    
        except Exception as e:
            logger.error(f"显示通知失败: {e}")
    
    def get_startup_folder(self) -> Optional[Path]:
        """获取开机启动文件夹"""
        if self.is_windows:
            # Windows启动文件夹
            startup = os.path.join(
                os.environ['APPDATA'],
                'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Startup'
            )
            return Path(startup)
            
        elif self.is_macos:
            # macOS LaunchAgents
            return Path.home() / 'Library' / 'LaunchAgents'
            
        else:
            # Linux自启动目录
            return Path.home() / '.config' / 'autostart'
    
    def create_startup_entry(self, app_name: str, app_path: str, args: List[str] = None) -> bool:
        """创建开机自启动项"""
        try:
            if self.is_windows:
                # 创建快捷方式到启动文件夹
                import win32com.client
                shell = win32com.client.Dispatch("WScript.Shell")
                shortcut_path = self.get_startup_folder() / f"{app_name}.lnk"
                shortcut = shell.CreateShortCut(str(shortcut_path))
                shortcut.Targetpath = app_path
                if args:
                    shortcut.Arguments = ' '.join(args)
                shortcut.save()
                return True
                
            elif self.is_macos:
                # 创建LaunchAgent plist文件
                plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.vibemuse.{app_name}</string>
    <key>ProgramArguments</key>
    <array>
        <string>{app_path}</string>
        {''.join(f'<string>{arg}</string>' for arg in (args or []))}
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>"""
                plist_path = self.get_startup_folder() / f"com.vibemuse.{app_name}.plist"
                plist_path.write_text(plist_content)
                return True
                
            else:
                # Linux .desktop文件
                desktop_content = f"""[Desktop Entry]
Type=Application
Name={app_name}
Exec={app_path} {' '.join(args or [])}
Hidden=false
X-GNOME-Autostart-enabled=true
"""
                desktop_path = self.get_startup_folder() / f"{app_name}.desktop"
                desktop_path.parent.mkdir(parents=True, exist_ok=True)
                desktop_path.write_text(desktop_content)
                return True
                
        except Exception as e:
            logger.error(f"创建自启动项失败: {e}")
            return False
    
    def remove_startup_entry(self, app_name: str) -> bool:
        """移除开机自启动项"""
        try:
            if self.is_windows:
                shortcut_path = self.get_startup_folder() / f"{app_name}.lnk"
                if shortcut_path.exists():
                    shortcut_path.unlink()
                    return True
                    
            elif self.is_macos:
                plist_path = self.get_startup_folder() / f"com.vibemuse.{app_name}.plist"
                if plist_path.exists():
                    plist_path.unlink()
                    return True
                    
            else:
                desktop_path = self.get_startup_folder() / f"{app_name}.desktop"
                if desktop_path.exists():
                    desktop_path.unlink()
                    return True
                    
        except Exception as e:
            logger.error(f"移除自启动项失败: {e}")
            
        return False


# 全局实例
platform_helper = PlatformHelper()