# PySideBridge for Unreal Engine 5

**PySideBridge** 是一个虚幻引擎 5 (UE5) 插件，旨在将 **PySide6 (Qt)** 窗口无缝集成到 UE 的原生 Slate 布局系统中。

与普通的“置顶窗口”不同，本插件创建的窗口可以像原生 UE 面板一样：
* ✅ **停靠 (Docking)**：支持拖拽停靠到编辑器的任意位置。
* ✅ **侧边栏 (Sidebar)**：完美支持收起/展开的侧边栏模式（解决了常见的窗口消失或残留问题）。
* ✅ **层级修复 (Z-Order Fix)**：解决了 Qt 窗口遮挡 UE 右键菜单的顽疾。
* ✅ **样式同步**：包含了一套模拟 UE5 深色风格的 QSS 样式表。

![License](https://img.shields.io/badge/license-MIT-green) ![Unreal Engine](https://img.shields.io/badge/Unreal%20Engine-5.0%2B-blue) ![Python](https://img.shields.io/badge/Python-3.9%2B-yellow)

## 📦 目录结构

```text
PySideBridge/
├── Content/
│   └── Python/
│       ├── pyside_tool.py    # 核心 Python 逻辑与 Demo UI
│       └── init_unreal.py    # 插件启动入口
├── Source/                   # C++ 核心源码 (负责 Slate 钩子与渲染树扫描)
├── Resources/                # 插件图标
├── PySideBridge.uplugin      # 插件描述文件
└── requirements.txt          # Python 依赖列表
```

🛠️ 安装指南
1. 获取插件
将本仓库克隆或下载到你的 UE 项目的 Plugins 目录下： YourProject/Plugins/PySideBridge

2. 安装 Python 依赖
本项目会强制安装pyside6.
本插件依赖 PySide6。你需要将其安装到虚幻引擎自带的 Python 环境中。

方法 A（在 UE 编辑器中）： 打开菜单 Tools -> Execute Python Command，运行以下命令：

Python
import subprocess; subprocess.check_call(["pip", "install", "-r", r"你的项目路径/Plugins/PySideBridge/requirements.txt"])
方法 B（命令行）： 找到 UE 引擎安装目录下的 Python 解释器（例如 Engine/Binaries/ThirdParty/Python3/.../python.exe），然后运行：

Bash
./python.exe -m pip install PySide6

3. 编译与启用(非必选，需要修改C++源码的可以尝试)

如果你的项目是 C++ 项目，右键 .uproject 文件选择 Generate Visual Studio project files。

visual studio2022，打开 .sln 并编译项目。

启动虚幻引擎编辑器。

在 Edit -> Plugins 中确认 PySide Bridge 已启用。

🚀 快速开始
插件默认配置了自动启动。

启动编辑器后，你会看到一个名为 "资源管理器" 的 PySide 窗口。

停靠测试：你可以拖拽该窗口的标签页，将其停靠在 Content Browser 或 Details 面板旁。

侧边栏测试：右键点击标签页选择 "Move to Sidebar"。测试收起和展开侧边栏，Qt 窗口会完美跟随，不会残留。

右键测试：在 Qt 窗口顶部的空隙处（预留的 Padding）右键，你会发现 UE 的原生菜单可以正常覆盖在 Qt 窗口之上。

手动运行脚本
如果你想修改 Python 逻辑并重新加载，可以在 UE 的 Output Log 中运行：

Python
import pyside_tool
import importlib
importlib.reload(pyside_tool)
pyside_tool.run()
🧠 技术原理 (How it works)
本插件通过 C++ 与 Python 的深度交互实现了完美的嵌入效果：

内容追踪 (Content Tracking)： UE5 的侧边栏机制极其复杂，会在收起时将 Tab 移出渲染树。本插件不追踪 SDockTab 外壳，而是通过 C++ 全局扫描 Slate 渲染树，精准追踪 Tab 内部的 Content Widget 指针。只要内容在渲染树中，Qt 窗口就会显示；否则自动隐藏。

Z-Order & Input 混合： 使用了 SetWindowPos 配合 SWP_NOZORDER 标志，确保 Qt 窗口作为子窗口挂载在 UE 主窗口上，同时不抢占层级，允许 UE 的 Popup 菜单（如右键菜单、下拉框）正常覆盖 Qt 内容。

顶部 Padding： 在计算几何位置时，自动为顶部预留了空间，露出了 UE 原生的 Tab 标签头，从而保留了原生右键菜单（Close/Dock）的功能。