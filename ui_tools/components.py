from PyQt6 import QtGui
from PyQt6.QtCore import QPropertyAnimation, QTime
from PyQt6.QtWidgets import QGraphicsRectItem, QGraphicsTextItem, QGraphicsItem, QGraphicsView, QGraphicsScene

class MyScene(QGraphicsScene):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

    def mousePressEvent(self, event):
        item = self.itemAt(event.scenePos(), QtGui.QTransform())
        if item is None:
            cancel_edit(self.main_window)
            super().mousePressEvent(event)
            return

        node = item
        while node and not hasattr(node, "data"):
            node = node.parentItem()

        if not self.selectedItems():
            cancel_edit(self.main_window)

        super().mousePressEvent(event)

# 节点类
class DialogueNode(QGraphicsRectItem):
    def __init__(self, text, loop, rate, parent=None):
        super().__init__(0, 0, 180, 80, parent)

        # 👉 存数据
        self.data = {
            "text": text,
            "loop": loop,
            "rate": rate,
        }

        # 👉 显示文字
        self.label = QGraphicsTextItem(self)
        self.update_label()

    def update_label(self):
        text = self.data["text"]
        loop = self.data["loop"]
        self.label.setPlainText(f"{text[:10]}...\n循环:{loop}")

# 绘制添加节点
def add_dialogue(main_window):
    text = main_window.ui.textEdit.toPlainText()
    loop_time = main_window.ui.loopTime.value()
    rate = main_window.ui.rate.value()
    pause_time = main_window.ui.pauseTime.time()

    # 如果正在编辑 → 修改节点
    if main_window.current_edit_item:
        item = main_window.current_edit_item

        item.data["text"] = text
        item.data["loop"] = loop_time
        item.data["rate"] = rate
        item.data["pause"] = pause_time

        item.update_label()

        # 退出编辑模式
        main_window.current_edit_item = None
        # 取消节点高亮
        item.setBrush(QtGui.QColor("white"))
        main_window.ui.pushButton.setText("确定")
        main_window.scene.clearSelection()
    # 否则 → 新建节点
    else:
        item_w = 180
        item_h = 80
        spacing = 40
        view_w = main_window.ui.graphicsView.viewport().width()
        max_per_row = max(1, view_w // (item_w + spacing))

        item = DialogueNode(text, loop_time, rate)
        item.data["pause"] = pause_time

        item.setPos(main_window.current_x, main_window.current_y)
        item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)

        main_window.scene.addItem(item)
        main_window.nodes.append(item)

        # ===== 连线 =====
        if main_window.last_item:
            r1 = main_window.last_item.sceneBoundingRect()
            r2 = item.sceneBoundingRect()

            if abs(r1.top() - r2.top()) < 1:
                if r2.left() > r1.left():
                    main_window.scene.addLine(
                        r1.right(), r1.center().y(),
                        r2.left(), r2.center().y()
                    )
                else:
                    main_window.scene.addLine(
                        r1.left(), r1.center().y(),
                        r2.right(), r2.center().y()
                    )
            else:
                main_window.scene.addLine(
                    r1.center().x(), r1.bottom(),
                    r2.center().x(), r2.top()
                )

        main_window.last_item = item

        # ===== S形布局 =====
        main_window.current_x += (item_w + spacing) * main_window.direction

        count_in_row = len(main_window.nodes) % max_per_row

        if count_in_row == 0:
            main_window.current_y += item_h + spacing
            main_window.direction *= -1

            if main_window.direction == 1:
                main_window.current_x = 0
            else:
                main_window.current_x = (max_per_row - 1) * (item_w + spacing)

        # ===== 平滑滚动 =====
        smooth_center(main_window, item)

    # ===== 清空输入 =====
    clear_setting(main_window)

def smooth_center(main_window, item):
    view = main_window.ui.graphicsView

    center = view.mapFromScene(item.sceneBoundingRect().center())
    vbar = view.verticalScrollBar()

    target = vbar.value() + center.y() - view.viewport().height() // 2

    anim = QPropertyAnimation(vbar, b"value")
    anim.setDuration(300)
    anim.setStartValue(vbar.value())
    anim.setEndValue(int(target))
    anim.start()

    main_window.anim = anim

# 实现节点点击回填
def handle_item_selected(main_window):
    items = main_window.scene.selectedItems()
    if not items:
        if main_window.current_edit_item:
            main_window.current_edit_item.setBrush(QtGui.QColor("white"))
        main_window.current_edit_item = None
        return

    item = items[0]

    # 避免循环导入：用鸭子类型或延迟导入
    if not hasattr(item, "data"):
        return

    # 清除旧节点
    if main_window.current_edit_item and main_window.current_edit_item != item:
        main_window.current_edit_item.setBrush(QtGui.QColor("white"))
        main_window.scene.clearSelection()

    # 记录当前编辑节点
    main_window.current_edit_item = item
    # 高亮节点
    item.setBrush(QtGui.QColor("lightblue"))

    # 按钮文字变化
    if main_window.current_edit_item:
        main_window.ui.pushButton.setText("修改")
    else:
        main_window.ui.pushButton.setText("确定")

    data = item.data

    main_window.ui.textEdit.setPlainText(data["text"])
    main_window.ui.loopTime.setValue(data["loop"])
    main_window.ui.rate.setValue(data["rate"])

def clear_setting(main_window):
    main_window.ui.textEdit.clear()
    main_window.ui.loopTime.setValue(2)
    main_window.ui.rate.setValue(1)
    #main_window.ui.pauseTime.setTime(QTime(0, 0, 0))

def cancel_edit(main_window):
    if main_window.current_edit_item:
        main_window.current_edit_item.setBrush(QtGui.QColor("white"))

    main_window.current_edit_item = None
    main_window.ui.pushButton.setText("确定")

    # 阻断信号
    main_window.scene.blockSignals(True)
    main_window.scene.clearSelection()
    main_window.scene.blockSignals(False)

    clear_setting(main_window)