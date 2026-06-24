from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QFrame,
                             QHeaderView, QAbstractItemView, QMenu)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFont, QAction
from services.purchase_service import PurchaseService
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class PurchaseView(QWidget):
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

        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self.total_card = self._make_card("🛒", "采购单数", "0", COLORS['primary_light'])
        self.spent_card = self._make_card("💸", "采购总额", "¥0.00", COLORS['warning'])
        self.avg_card = self._make_card("📊", "平均单价", "¥0.00", COLORS['info'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.spent_card)
        stats_row.addWidget(self.avg_card)
        main_layout.addLayout(stats_row)

        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索物品或供应商...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 新建采购单")
        self.add_btn.setStyleSheet(BTN_PRIMARY)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self.open_add_dialog)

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
        action_layout.addWidget(self.delete_btn)
        action_layout.addWidget(self.refresh_btn)
        main_layout.addWidget(action_bar)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "物品名称", "数量", "单价(元)", "供应商", "日期", "总金额(元)"])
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

        hint = QLabel("💡 提示：双击编辑 | 右键菜单 | 自动计算总金额")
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
        orders = PurchaseService.get_all(self.team_id)
        self.table.setRowCount(len(orders))
        total_spent = 0
        for i, o in enumerate(orders):
            self.table.setItem(i, 0, QTableWidgetItem(str(o.id)))
            self.table.setItem(i, 1, QTableWidgetItem(o.item_name))
            self.table.setItem(i, 2, QTableWidgetItem(str(o.quantity)))
            self.table.setItem(i, 3, QTableWidgetItem(f"¥{o.unit_price:.2f}"))
            self.table.setItem(i, 4, QTableWidgetItem(o.supplier))
            self.table.setItem(i, 5, QTableWidgetItem(str(o.order_date)))
            self.table.setItem(i, 6, QTableWidgetItem(f"¥{o.total_amount:,.2f}"))
            total_spent += o.total_amount
        self._update_card(self.total_card, str(len(orders)))
        self._update_card(self.spent_card, f"¥{total_spent:,.2f}")
        avg_p = round(total_spent / len(orders), 2) if orders else 0
        self._update_card(self.avg_card, f"¥{avg_p:,.2f}")

    def apply_filter(self):
        text = self.search_edit.text().strip().lower()
        for row in range(self.table.rowCount()):
            item = (self.table.item(row, 1).text() or "").lower()
            supplier = (self.table.item(row, 4).text() or "").lower()
            self.table.setRowHidden(row, text not in item and text not in supplier)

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
        menu.addSeparator()
        del_a = QAction("🗑 删除", self)
        del_a.triggered.connect(self.delete_selected)
        menu.addAction(del_a)
        menu.exec(self.table.viewport().mapToGlobal(pos))

    def open_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("新建采购单")
        dialog.setFixedSize(400, 290)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        item_edit = QLineEdit()
        item_edit.setStyleSheet(INPUT_STYLE)
        qty_edit = QLineEdit()
        qty_edit.setStyleSheet(INPUT_STYLE)
        price_edit = QLineEdit()
        price_edit.setStyleSheet(INPUT_STYLE)
        supplier_edit = QLineEdit()
        supplier_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("物品名称"), item_edit)
        form.addRow(QLabel("数量"), qty_edit)
        form.addRow(QLabel("单价(元)"), price_edit)
        form.addRow(QLabel("供应商"), supplier_edit)
        btn_box = QHBoxLayout()
        ok_btn = QPushButton("确定创建")
        ok_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(ok_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_ok():
            try:
                qty = float(qty_edit.text())
                price = float(price_edit.text())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = PurchaseService.create_order(self.team_id, item_edit.text().strip(),
                                                   qty, price, supplier_edit.text().strip())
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
        order_id = int(self.table.item(row, 0).text())
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑采购单")
        dialog.setFixedSize(400, 260)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        item_edit = QLineEdit(self.table.item(row, 1).text())
        item_edit.setStyleSheet(INPUT_STYLE)
        qty_edit = QLineEdit(self.table.item(row, 2).text())
        qty_edit.setStyleSheet(INPUT_STYLE)
        price_edit = QLineEdit(self.table.item(row, 3).text().replace("¥", ""))
        price_edit.setStyleSheet(INPUT_STYLE)
        supplier_edit = QLineEdit(self.table.item(row, 4).text())
        supplier_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("物品"), item_edit)
        form.addRow(QLabel("数量"), qty_edit)
        form.addRow(QLabel("单价"), price_edit)
        form.addRow(QLabel("供应商"), supplier_edit)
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
                qty = float(qty_edit.text())
                price = float(price_edit.text())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = PurchaseService.update_order(order_id, item_name=item_edit.text().strip(),
                                                   quantity=qty, unit_price=price,
                                                   supplier=supplier_edit.text().strip())
            if ok:
                QMessageBox.information(dialog, "成功", msg)
                self.refresh_table()
                dialog.accept()
            else:
                QMessageBox.warning(dialog, "失败", msg)
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def delete_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows:
            QMessageBox.warning(self, "提示", "请选择采购单")
            return
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 个采购单吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                PurchaseService.delete_order(int(self.table.item(row, 0).text()))
            self.refresh_table()