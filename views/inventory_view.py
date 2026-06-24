from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QComboBox,
                             QFrame, QHeaderView, QAbstractItemView, QInputDialog,
                             QMenu)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFont, QBrush, QColor, QAction
from services.inventory_service import InventoryService
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class InventoryView(QWidget):
    def __init__(self, team_id):
        super().__init__()
        self.team_id = team_id
        self.setStyleSheet(f"background: {COLORS['bg_main']};")
        self.setup_ui()
        self.refresh_table()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 16, 20, 16)
        main_layout.setSpacing(14)

        # 统计卡片
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self.total_card = self._make_card("📦", "物品种类", "0", COLORS['primary_light'])
        self.qty_card = self._make_card("📊", "库存总量", "0", COLORS['info'])
        self.low_card = self._make_card("⚠️", "低库存预警", "0", COLORS['danger'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.qty_card)
        stats_row.addWidget(self.low_card)
        main_layout.addLayout(stats_row)

        # 操作栏
        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索物品或类别...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 添加物品")
        self.add_btn.setStyleSheet(BTN_PRIMARY)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self.open_add_dialog)

        self.adjust_btn = QPushButton("⚖ 调整库存")
        self.adjust_btn.setStyleSheet(BTN_OUTLINE)
        self.adjust_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.adjust_btn.clicked.connect(self.adjust_stock)

        self.replenish_btn = QPushButton("📋 补货建议")
        self.replenish_btn.setStyleSheet(BTN_OUTLINE)
        self.replenish_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.replenish_btn.clicked.connect(self.show_replenish)

        self.delete_btn = QPushButton("🗑 删除")
        self.delete_btn.setStyleSheet(BTN_DANGER)
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.clicked.connect(self.delete_selected)

        self.refresh_btn = QPushButton("🔄 刷新")
        self.refresh_btn.setStyleSheet(BTN_OUTLINE)
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh_table)

        action_layout.addWidget(self.search_edit, 2)
        action_layout.addStretch()
        action_layout.addWidget(self.add_btn)
        action_layout.addWidget(self.adjust_btn)
        action_layout.addWidget(self.replenish_btn)
        action_layout.addWidget(self.delete_btn)
        action_layout.addWidget(self.refresh_btn)
        main_layout.addWidget(action_bar)

        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "物品名称", "类别", "数量", "单位", "安全库存"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setStyleSheet(TABLE_STYLE)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.cellDoubleClicked.connect(self.open_edit_dialog)
        self.table.verticalHeader().setVisible(False)
        main_layout.addWidget(self.table, 1)

        # 底部提示
        hint = QLabel("💡 提示：双击行编辑 | 右键更多操作 | 库存低于安全线将自动触发预警")
        hint.setFont(QFont(FONTS['family'], 11))
        hint.setStyleSheet(f"color: {COLORS['text_secondary']};")
        main_layout.addWidget(hint)

    def _make_card(self, icon, title, value, accent):
        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet(f"""
            QFrame#card {{
                background: white;
                border-radius: 14px;
                border: 1px solid {COLORS['border_light']};
                border-left: 4px solid {accent};
            }}
        """)
        card.setMinimumHeight(88)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(2)
        t = QLabel(f"{icon}  {title}")
        t.setFont(QFont(FONTS['family'], 11))
        t.setStyleSheet(f"color: {COLORS['text_secondary']};")
        layout.addWidget(t)
        v = QLabel(value)
        v.setObjectName("val")
        v.setFont(QFont(FONTS['family'], 22, QFont.Weight.Bold))
        v.setStyleSheet(f"color: {COLORS['text_primary']};")
        layout.addWidget(v)
        return card

    def _update_card(self, card, value):
        lbl = card.findChild(QLabel, "val")
        if lbl: lbl.setText(value)

    def refresh_table(self):
        items = InventoryService.get_all(self.team_id)
        self.table.setRowCount(len(items))
        total_qty = 0
        low_count = 0
        for i, item in enumerate(items):
            self.table.setItem(i, 0, QTableWidgetItem(str(item.id)))
            self.table.setItem(i, 1, QTableWidgetItem(item.item_name))
            self.table.setItem(i, 2, QTableWidgetItem(item.category))
            self.table.setItem(i, 3, QTableWidgetItem(str(item.quantity)))
            self.table.setItem(i, 4, QTableWidgetItem(item.unit))
            self.table.setItem(i, 5, QTableWidgetItem(str(item.safety_stock)))
            total_qty += item.quantity
            if item.quantity <= item.safety_stock:
                low_count += 1
                for col in range(6):
                    self.table.item(i, col).setBackground(QBrush(QColor(COLORS['warning_light'])))
        self._update_card(self.total_card, str(len(items)))
        self._update_card(self.qty_card, str(total_qty))
        self._update_card(self.low_card, str(low_count))

    def apply_filter(self):
        text = self.search_edit.text().strip().lower()
        for row in range(self.table.rowCount()):
            name = (self.table.item(row, 1).text() or "").lower()
            cat = (self.table.item(row, 2).text() or "").lower()
            self.table.setRowHidden(row, text not in name and text not in cat)

    def show_context_menu(self, pos: QPoint):
        row = self.table.rowAt(pos.y())
        if row < 0: return
        self.table.selectRow(row)
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{ background: white; border: 1px solid {COLORS['border']}; border-radius: 10px; padding: 6px; }}
            QMenu::item {{ padding: 10px 30px 10px 20px; border-radius: 6px; }}
            QMenu::item:selected {{ background: {COLORS['success_light']}; color: {COLORS['primary_light']}; }}
        """)
        edit_a = QAction("✏️ 编辑", self)
        edit_a.triggered.connect(lambda: self.open_edit_dialog(row, 0))
        menu.addAction(edit_a)
        adj_a = QAction("⚖ 调整库存", self)
        adj_a.triggered.connect(self.adjust_stock)
        menu.addAction(adj_a)
        menu.addSeparator()
        del_a = QAction("🗑 删除", self)
        del_a.triggered.connect(self.delete_selected)
        menu.addAction(del_a)
        menu.exec(self.table.viewport().mapToGlobal(pos))

    def open_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("添加物品")
        dialog.setFixedSize(420, 340)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        name_edit = QLineEdit()
        name_edit.setStyleSheet(INPUT_STYLE)
        cat_combo = QComboBox()
        cat_combo.addItems(["种子", "化肥", "农药", "农具", "其他"])
        cat_combo.setStyleSheet(INPUT_STYLE)
        qty_edit = QLineEdit()
        qty_edit.setStyleSheet(INPUT_STYLE)
        unit_combo = QComboBox()
        unit_combo.addItems(["公斤", "吨", "升", "袋", "瓶", "件"])
        unit_combo.setStyleSheet(INPUT_STYLE)
        safety_edit = QLineEdit()
        safety_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("名称"), name_edit)
        form.addRow(QLabel("类别"), cat_combo)
        form.addRow(QLabel("数量"), qty_edit)
        form.addRow(QLabel("单位"), unit_combo)
        form.addRow(QLabel("安全库存"), safety_edit)
        btn_box = QHBoxLayout()
        ok_btn = QPushButton("确定添加")
        ok_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(ok_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_ok():
            try:
                qty = float(qty_edit.text())
                safety = float(safety_edit.text())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = InventoryService.add_item(self.team_id, name_edit.text().strip(),
                                                cat_combo.currentText(), qty,
                                                unit_combo.currentText(), safety)
            if ok:
                QMessageBox.information(dialog, "成功", msg)
                self.refresh_table()
                dialog.accept()
            else:
                QMessageBox.warning(dialog, "失败", msg)
        ok_btn.clicked.connect(on_ok)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def open_edit_dialog(self, row, col):
        item_id = int(self.table.item(row, 0).text())
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑物品")
        dialog.setFixedSize(400, 260)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        name_edit = QLineEdit(self.table.item(row, 1).text())
        name_edit.setStyleSheet(INPUT_STYLE)
        cat_combo = QComboBox()
        cat_combo.addItems(["种子", "化肥", "农药", "农具", "其他"])
        cat_combo.setCurrentText(self.table.item(row, 2).text())
        cat_combo.setStyleSheet(INPUT_STYLE)
        safety_edit = QLineEdit(self.table.item(row, 5).text())
        safety_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("名称"), name_edit)
        form.addRow(QLabel("类别"), cat_combo)
        form.addRow(QLabel("安全库存"), safety_edit)
        btn_box = QHBoxLayout()
        save_btn = QPushButton("保存修改")
        save_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(save_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_save():
            try:
                safety = float(safety_edit.text())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = InventoryService.update_item(item_id, item_name=name_edit.text().strip(),
                                                   category=cat_combo.currentText(), safety_stock=safety)
            if ok:
                QMessageBox.information(dialog, "成功", msg)
                self.refresh_table()
                dialog.accept()
            else:
                QMessageBox.warning(dialog, "失败", msg)
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def adjust_stock(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows:
            QMessageBox.warning(self, "提示", "请选择物品")
            return
        delta, ok = QInputDialog.getDouble(self, "调整库存", "变化量（正数=入库，负数=出库）:", 0, -10000, 10000, 2)
        if ok and delta != 0:
            for row in rows:
                item_id = int(self.table.item(row, 0).text())
                ok2, msg = InventoryService.adjust_stock(item_id, delta)
                if not ok2:
                    QMessageBox.warning(self, "失败", msg)
            self.refresh_table()

    def show_replenish(self):
        suggestions = InventoryService.calculate_replenish(self.team_id)
        if not suggestions:
            QMessageBox.information(self, "补货建议", "✅ 所有物品库存充足！")
            return
        text = "\n".join([f"📦 {name}: 建议补货 {qty:.1f}" for name, qty in suggestions])
        QMessageBox.information(self, "补货建议", text)

    def delete_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows:
            QMessageBox.warning(self, "提示", "请选择物品")
            return
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 个物品吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                InventoryService.delete_item(int(self.table.item(row, 0).text()))
            self.refresh_table()