from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QComboBox,
                             QFrame, QHeaderView, QAbstractItemView, QMenu)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFont, QBrush, QColor, QAction
from services.harvest_service import HarvestService
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class HarvestView(QWidget):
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
        self.total_card = self._make_card("🌽", "收获记录", "0", COLORS['primary_light'])
        self.yield_card = self._make_card("⚖", "总产量(kg)", "0", COLORS['warning'])
        self.avg_card = self._make_card("📊", "平均产量(kg)", "0", COLORS['info'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.yield_card)
        stats_row.addWidget(self.avg_card)
        main_layout.addLayout(stats_row)

        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索作物或品质...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 记录收获")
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
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "农田ID", "作物名称", "产量(kg)", "日期", "品质"])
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

        hint = QLabel("💡 提示：双击编辑 | 右键菜单 | 收获后自动重置农田为空闲状态")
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
        records = HarvestService.get_all(self.team_id)
        self.table.setRowCount(len(records))
        total_yield = 0
        for i, r in enumerate(records):
            self.table.setItem(i, 0, QTableWidgetItem(str(r.id)))
            self.table.setItem(i, 1, QTableWidgetItem(str(r.field_id)))
            self.table.setItem(i, 2, QTableWidgetItem(r.crop_name))
            self.table.setItem(i, 3, QTableWidgetItem(str(r.yield_kg)))
            self.table.setItem(i, 4, QTableWidgetItem(str(r.harvest_date)))
            quality_item = QTableWidgetItem(r.quality)
            quality_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if r.quality == "优":
                quality_item.setBackground(QBrush(QColor(COLORS['success_light'])))
                quality_item.setForeground(QBrush(QColor(COLORS['success'])))
            elif r.quality == "良":
                quality_item.setBackground(QBrush(QColor(COLORS['warning_light'])))
                quality_item.setForeground(QBrush(QColor(COLORS['warning'])))
            else:
                quality_item.setBackground(QBrush(QColor(COLORS['danger_light'])))
                quality_item.setForeground(QBrush(QColor(COLORS['danger'])))
            self.table.setItem(i, 5, quality_item)
            total_yield += r.yield_kg or 0
        self._update_card(self.total_card, str(len(records)))
        self._update_card(self.yield_card, f"{total_yield:,.1f}")
        avg_y = round(total_yield / len(records), 1) if records else 0
        self._update_card(self.avg_card, str(avg_y))

    def apply_filter(self):
        text = self.search_edit.text().strip().lower()
        for row in range(self.table.rowCount()):
            crop = (self.table.item(row, 2).text() or "").lower()
            quality = (self.table.item(row, 5).text() or "").lower()
            self.table.setRowHidden(row, text not in crop and text not in quality)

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
        dialog.setWindowTitle("记录收获")
        dialog.setFixedSize(380, 270)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        field_edit = QLineEdit()
        field_edit.setStyleSheet(INPUT_STYLE)
        crop_edit = QLineEdit()
        crop_edit.setStyleSheet(INPUT_STYLE)
        yield_edit = QLineEdit()
        yield_edit.setStyleSheet(INPUT_STYLE)
        quality_combo = QComboBox()
        quality_combo.addItems(["优", "良", "差"])
        quality_combo.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("农田ID"), field_edit)
        form.addRow(QLabel("作物名称"), crop_edit)
        form.addRow(QLabel("产量(公斤)"), yield_edit)
        form.addRow(QLabel("品质"), quality_combo)
        btn_box = QHBoxLayout()
        ok_btn = QPushButton("确定记录")
        ok_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(ok_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_ok():
            try:
                fid = int(field_edit.text().strip())
                yld = float(yield_edit.text().strip())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = HarvestService.record_harvest(self.team_id, fid, crop_edit.text().strip(),
                                                    yld, quality_combo.currentText())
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
        rec_id = int(self.table.item(row, 0).text())
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑收获记录")
        dialog.setFixedSize(380, 240)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        crop_edit = QLineEdit(self.table.item(row, 2).text())
        crop_edit.setStyleSheet(INPUT_STYLE)
        yield_edit = QLineEdit(self.table.item(row, 3).text())
        yield_edit.setStyleSheet(INPUT_STYLE)
        quality_combo = QComboBox()
        quality_combo.addItems(["优", "良", "差"])
        quality_combo.setCurrentText(self.table.item(row, 5).text())
        quality_combo.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("作物"), crop_edit)
        form.addRow(QLabel("产量"), yield_edit)
        form.addRow(QLabel("品质"), quality_combo)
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
                yld = float(yield_edit.text().strip())
            except:
                QMessageBox.warning(dialog, "错误", "产量格式错误")
                return
            ok, msg = HarvestService.update_record(rec_id, crop_name=crop_edit.text().strip(),
                                                   yield_kg=yld, quality=quality_combo.currentText())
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
        if not rows: return QMessageBox.warning(self, "提示", "请选择记录")
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 条收获记录吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                HarvestService.delete_record(int(self.table.item(row, 0).text()))
            self.refresh_table()