# AutoLocate

Sublime Text 4 插件：文件打开或标签页被选中时，自动执行 `File: Locate`
（`reveal_in_side_bar`），在侧边栏中定位当前文件。

## 安装

把整个 `AutoLocate` 目录放到 Sublime Text 的 `Packages` 目录下：

- Windows: `%APPDATA%\Sublime Text\Packages\`
- macOS: `~/Library/Application Support/Sublime Text/Packages/`
- Linux: `~/.config/sublime-text/Packages/`

保存后插件立即生效，无需重启（`Ctrl+`` 打开控制台可以看到加载信息）。

## 命令

| 命令面板 | 作用 |
| --- | --- |
| `Auto Locate: Toggle` | 开关自动定位 |
| `Auto Locate: Locate Current File` | 立即定位当前文件一次 |

`Preferences > Package Settings > AutoLocate` 下也有同样的入口和设置项。

## 设置

用户设置在 `Packages/User/AutoLocate.sublime-settings`：

```json
{
    "enabled": true,
    "command": "reveal_in_side_bar",
    "delay_ms": 80,
    "only_when_sidebar_visible": true,
    "only_first_activation": false,
    "debug": false
}
```

- `command`：想改成在资源管理器里定位（选中文件），把它设为 `"open_dir"`。
- `delay_ms`：侧边栏偶尔没滚到位时调大（如 150）。
- `only_first_activation`：设为 `true` 后每个标签页只定位一次，适合侧边栏很吵的场景。
- `debug`：设为 `true` 后在控制台打印每次触发/跳过的原因。

## 说明

- 未保存的新建文件（`untitled`）会被跳过。
- 文件必须位于当前项目已打开的文件夹内，侧边栏才有对应条目。
- 同一标签页反复获得焦点（如从浏览器切回来）不会重复定位。
