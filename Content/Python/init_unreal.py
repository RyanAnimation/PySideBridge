import unreal

# 强制安装 PySide6（如果尚未安装）
try:
    import PySide6
except ImportError:
    unreal.log_warning("[PySideBridge] PySide6 not found. Installing automatically...")
    try:
        # 调用 pip 安装
        subprocess.check_call([sys.executable, "-m", "pip", "install", "PySide6"])
        import PySide6
        unreal.log("[PySideBridge] PySide6 installed successfully. Please restart Editor.")
    except Exception as e:
        unreal.log_error(f"[PySideBridge] Failed to install PySide6: {e}")

# 尝试导入你的工具脚本
try:
    import pyside_tool
    
    # 使用 unreal.Timer 在下一帧启动，确保 UI 系统已完全加载
    # 这样当用户打开编辑器时，工具就会自动准备好，或者至少已注册好
    def delayed_start():
        try:
            pyside_tool.run()
            unreal.log("✅ [PySideBridge] Auto-started successfully.")
        except Exception as e:
            unreal.log_error(f"❌ [PySideBridge] Failed to launch tool: {e}")

    # 延迟 1.0 秒启动，避免抢占编辑器初始化资源
    unreal.register_slate_post_tick_callback(lambda _: delayed_start() if _ == 0 else None)
    
except ImportError:
    unreal.log_error("❌ [PySideBridge] Could not find 'pyside_tool.py'. Check Content/Python folder.")