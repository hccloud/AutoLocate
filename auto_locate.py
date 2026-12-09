"""
AutoLocate
==========

当文件被打开、或标签页被选中（切换）时，自动执行 ``File: Locate``
（即 SideBarEnhancements 的 ``reveal_in_side_bar``），在侧边栏中定位当前文件。

命令（命令面板）::

    Auto Locate: Toggle               开关自动定位
    Auto Locate: Locate Current File  对当前文件手动定位一次

设置见 ``AutoLocate.sublime-settings``。
"""

import os

import sublime
import sublime_plugin

SETTINGS_FILE = "AutoLocate.sublime-settings"
LOG_PREFIX = "[AutoLocate] "

# 与 AutoLocate.sublime-settings 中的默认值保持一致
DEFAULTS = {
    "enabled": True,
    "command": "reveal_in_side_bar",
    "delay_ms": 80,
    "only_when_sidebar_visible": True,
    "only_first_activation": False,
    "debug": False,
}


def get_settings():
    return sublime.load_settings(SETTINGS_FILE)


def opt(key):
    """读取设置项，未设置时回落到内置默认值。"""
    value = get_settings().get(key)
    return DEFAULTS.get(key) if value is None else value


def log(message):
    if opt("debug"):
        print(LOG_PREFIX + message)


def is_locatable(view):
    """判断这个视图是不是一个可以定位的真实文件。"""
    if view is None or not view.is_valid():
        return False
    if view.window() is None:
        return False
    # 未保存的 buffer、输出面板、Find Results 等都没有文件名
    if not view.file_name():
        return False
    if view.settings().get("is_widget"):
        return False
    if view.is_scratch():
        return False
    return True


def locate(window, view):
    """对指定视图执行定位命令。"""
    command = opt("command") or "reveal_in_side_bar"
    try:
        if command == "open_dir":
            # 备选方案：在系统文件管理器中打开并选中该文件
            path = view.file_name()
            window.run_command(
                "open_dir",
                {"dir": os.path.dirname(path), "file": os.path.basename(path)},
            )
        else:
            window.run_command(command)
        log("locate -> {} ({})".format(command, view.file_name()))
    except Exception as exc:  # 命令不存在时不要让事件循环崩掉
        print(LOG_PREFIX + "执行 {} 失败: {}".format(command, exc))


class AutoLocateListener(sublime_plugin.EventListener):
    def __init__(self):
        self._timer = None
        self._last_view_id = None
        self._revealed_views = set()

    # ---- 事件 ----------------------------------------------------------

    def on_activated(self, view):
        """文件被打开、或标签页被选中时触发。"""
        if not opt("enabled"):
            return
        if not is_locatable(view):
            return

        window = view.window()

        # 窗口重新获得焦点时也会触发 on_activated，同一视图不重复定位
        if view.id() == self._last_view_id:
            return
        self._last_view_id = view.id()

        if opt("only_first_activation") and view.id() in self._revealed_views:
            return
        self._revealed_views.add(view.id())

        if opt("only_when_sidebar_visible") and not window.is_sidebar_visible():
            log("跳过：侧边栏不可见")
            return

        self._schedule(view)

    def on_close(self, view):
        self._revealed_views.discard(view.id())
        if view.id() == self._last_view_id:
            self._last_view_id = None

    def on_close_window(self, window):
        self._cancel_timer()

    # ---- 内部实现 ------------------------------------------------------

    def _schedule(self, view):
        """延迟执行，避免快速切换标签页时连续触发。"""
        self._cancel_timer()
        delay = max(0, int(opt("delay_ms") or 0))
        view_id = view.id()
        self._timer = sublime.set_timeout(lambda: self._run(view_id), delay)

    def _cancel_timer(self):
        if self._timer is not None:
            sublime.cancel_timeout(self._timer)
            self._timer = None

    def _run(self, view_id):
        self._timer = None
        try:
            view = sublime.View(view_id)
        except Exception:
            return
        if not view.is_valid():
            return

        window = view.window()
        if window is None:
            return

        # 延迟期间用户可能已经切走，只在仍然是当前标签页时才定位
        active = window.active_view()
        if active is None or active.id() != view_id:
            log("跳过：标签页已切换")
            return

        locate(window, view)


class AutoLocateToggleCommand(sublime_plugin.ApplicationCommand):
    """在命令面板中开关自动定位。"""

    def run(self):
        enabled = not opt("enabled")
        settings = get_settings()
        settings.set("enabled", enabled)
        sublime.save_settings(SETTINGS_FILE)
        sublime.status_message(
            "AutoLocate: 自动定位已{}".format("开启" if enabled else "关闭")
        )

    def is_checked(self):
        return bool(opt("enabled"))


class AutoLocateNowCommand(sublime_plugin.WindowCommand):
    """手动对当前文件定位一次。"""

    def run(self):
        view = self.window.active_view()
        if not is_locatable(view):
            sublime.status_message("AutoLocate: 当前文件未保存，无法定位")
            return
        locate(self.window, view)

    def is_enabled(self):
        return is_locatable(self.window.active_view())
