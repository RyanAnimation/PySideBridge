import unreal
import sys
import ctypes
from PySide6 import QtWidgets, QtCore, QtGui

# --- 样式表：深色虚幻风格 ---
UNREAL_STYLESHEET = """
QWidget {
    background-color: #1b1b1b;
    color: #e0e0e0;
    font-family: "Segoe UI", "Roboto", sans-serif;
    font-size: 13px;
}
QLineEdit {
    background-color: #0b0b0b;
    border: 1px solid #333;
    border-radius: 4px;
    padding: 4px;
    color: white;
}
QLineEdit:focus {
    border: 1px solid #00a1f1;
}
QPushButton {
    background-color: #353535;
    border: none;
    border-radius: 3px;
    padding: 6px 12px;
    color: white;
}
QPushButton:hover {
    background-color: #454545;
}
QPushButton:pressed {
    background-color: #222;
}
QListWidget {
    background-color: #111;
    border: 1px solid #333;
    border-radius: 4px;
}
QListWidget::item:selected {
    background-color: #005fb8;
    color: white;
}
QLabel#Title {
    font-weight: bold;
    font-size: 16px;
    color: #00a1f1;
    margin-bottom: 8px;
}
QProgressBar {
    border: 1px solid #333;
    border-radius: 4px;
    text-align: center;
    background-color: #0b0b0b;
}
QProgressBar::chunk {
    background-color: #00a1f1;
}
"""

class DemoToolWindow(QtWidgets.QDialog):
    def __init__(self, ue_hwnd):
        super().__init__(None)
        self.ue_hwnd = ue_hwnd
        self.is_attached = False # 记录是否已经挂载过父级
        
        # 窗口标志：无边框、工具窗口
        self.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.FramelessWindowHint | QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        
        self.setStyleSheet(UNREAL_STYLESHEET)
        self.setup_ui()

        # 60FPS 循环
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.sync_logic)
        self.timer.start(16) 

    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        # 标题区域
        top_bar = QtWidgets.QHBoxLayout()
        title = QtWidgets.QLabel("资源管理器")
        title.setObjectName("Title")
        top_bar.addWidget(title)
        
        # 状态指示灯（模拟）
        self.status_dot = QtWidgets.QLabel("● Online")
        self.status_dot.setStyleSheet("color: #4CAF50; font-weight: bold;")
        top_bar.addStretch()
        top_bar.addWidget(self.status_dot)
        layout.addLayout(top_bar)

        # 搜索
        search_layout = QtWidgets.QHBoxLayout()
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.setPlaceholderText("Filter assets...")
        search_btn = QtWidgets.QPushButton("Refresh")
        search_layout.addWidget(self.search_bar)
        search_layout.addWidget(search_btn)
        layout.addLayout(search_layout)

        # 列表
        self.list_widget = QtWidgets.QListWidget()
        assets = [
            "SM_Protag_01", "T_Noise_02", "M_Master_Skin", 
            "BP_Enemy_Grunt", "DA_LootTable", "S_Fire_VFX",
            "WBP_HUD_Main", "SK_Weapon_Rifle"
        ]
        self.list_widget.addItems(assets)
        layout.addWidget(self.list_widget)

        # 进度条
        self.progress = QtWidgets.QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        # 底部按钮
        btn_layout = QtWidgets.QHBoxLayout()
        btn_import = QtWidgets.QPushButton("Import")
        btn_import.clicked.connect(self.on_process)
        btn_close = QtWidgets.QPushButton("Close Tab") # 模拟关闭功能
        btn_close.clicked.connect(self.close) # 注意：这里只是关闭Qt窗口，实际应该触发UE Tab关闭
        
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)
        btn_layout.addWidget(btn_import)
        layout.addLayout(btn_layout)

    def on_process(self):
        self.progress.setVisible(True)
        self.progress.setValue(0)
        def anim():
            v = self.progress.value()
            if v < 100:
                self.progress.setValue(v + 10)
                QtCore.QTimer.singleShot(50, anim)
            else:
                self.progress.setVisible(False)
        anim()

    def sync_logic(self):
        state = unreal.PySideLib.get_py_side_tab_state()

        if state.exists and state.is_visible:
            if not self.isVisible():
                self.show()
                # 挂载到 UE 窗口 (只执行一次，或丢失时重新执行)
                if self.ue_hwnd and not self.is_attached:
                    ctypes.windll.user32.SetWindowLongPtrW(self.winId(), -8, self.ue_hwnd)
                    self.is_attached = True

            ratio = QtGui.QGuiApplication.primaryScreen().devicePixelRatio()

            # --- Padding 逻辑：让出顶部给 UE Tab 页签 ---
            TOP_PADDING = 30 * ratio 
            
            final_x = int(state.position.x / ratio)
            final_y = int((state.position.y + TOP_PADDING) / ratio)
            final_w = int(state.size.x / ratio)
            final_h = int((state.size.y - TOP_PADDING) / ratio)

            if final_h > 0:
                self.setFixedSize(final_w, final_h)
                self.move(final_x, final_y)
                
                # --- 核心修复：Z-Order 逻辑 ---
                # flags 解释：
                # 0x0001 (SWP_NOSIZE)    : 忽略宽高参数 (我们用Qt设置了)
                # 0x0002 (SWP_NOMOVE)    : 忽略XY参数 (我们用Qt设置了)
                # 0x0010 (SWP_NOACTIVATE): 不抢焦点
                # 0x0004 (SWP_NOZORDER)  : 【关键】不改变层级！让 Windows 自动管理
                #                          这样右键菜单生成时，就不会被强制压下去了
                
                flags = 0x0001 | 0x0002 | 0x0010 | 0x0004
                
                ctypes.windll.user32.SetWindowPos(self.winId(), 0, 0, 0, 0, 0, flags)
        else:
            if self.isVisible():
                self.hide()
                # 隐藏后重置挂载状态，防止下次显示时层级错乱
                self.is_attached = False

def run():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    hwnd = ctypes.windll.user32.FindWindowW("UnrealWindow", None)
    
    if hasattr(unreal, "_pyside_demo_fix"):
        try: unreal._pyside_demo_fix.close()
        except: pass

    tool = DemoToolWindow(hwnd)
    unreal._pyside_demo_fix = tool
    unreal.log("✅ PySide 最终修复版 (Z-Order Fix) 已启动")

run()