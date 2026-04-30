from PyQt6 import QtGui, QtCore
from PyQt6.QtCore import QPropertyAnimation

from parser import parse_dialogue
from ui_tools.components import DialogueNode, handle_item_selected, add_dialogue, clear_setting, cancel_edit, MyScene
from untitled import Ui_MainWindow
from voice_manager import VoiceManager
from generator import generate_audio
from tts.audio_utils import export

from PyQt6.QtWidgets import QMainWindow, QGraphicsScene

from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsTextItem

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.scene = MyScene(self)
        self.ui.graphicsView.setScene(self.scene)

        self.ui.graphicsView.setRenderHint(
            QtGui.QPainter.RenderHint.Antialiasing
        )

        # ===== 状态 =====
        self.nodes = []
        self.last_item = None
        self.current_edit_item = None

        self.current_x = 0
        self.current_y = 0
        self.direction = 1

        self.ui.pushButton.clicked.connect(lambda: add_dialogue(self))
        self.scene.selectionChanged.connect(lambda: handle_item_selected(self))

        self.current_edit_item = None

    # ESC取消编辑节点
    def keyPressEvent(self, event):
        if event.key() == QtCore.Qt.Key.Key_Escape:
            if self.current_edit_item:
                # 取消高亮
                self.current_edit_item.setBrush(QtGui.QColor("white"))
            self.current_edit_item = None
            cancel_edit(self)

if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

"""
text = 
W: What are you doing?
M: I am reading a book.

W: Really?
M: Yes, I am.


parsed = parse_dialogue(text)

vm = VoiceManager()

audio = generate_audio(parsed, vm)

export(audio, "output/final.wav")

print("生成完成")
"""