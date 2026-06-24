from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QComboBox,
                             QFrame, QHeaderView, QAbstractItemView, QInputDialog,
                             QMenu)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFont, QAction
from services.crop_service import CropService
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class CropView(QWidget):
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
        self.total_card = self._make_card("🌱", "作物总数", "0", COLORS['primary_light'])
        self.avg_days_card = self._make_card("📆", "平均生长天数", "0", COLORS['warning'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.avg_days_card)
        stats_row.addStretch()
        main_layout.addLayout(stats_row)

        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索作物名称...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 添加作物")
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
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "名称", "生长天数", "季节", "适宜温度"])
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

        bottom = QHBoxLayout()
        self.estimate_btn = QPushButton("📊 产量预估")
        self.estimate_btn.setStyleSheet(BTN_PRIMARY)
        self.estimate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.estimate_btn.clicked.connect(self.estimate_yield)
        hint = QLabel("💡 提示：双击编辑 | 右键菜单 | 基于面积×季节系数估算产量")
        hint.setFont(QFont(FONTS['family'], 11))
        hint.setStyleSheet(f"color: {COLORS['text_secondary']};")
        bottom.addWidget(hint)
        bottom.addStretch()
        bottom.addWidget(self.estimate_btn)
        main_layout.addLayout(bottom)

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
        crops = CropService.get_all(self.team_id)
        self.table.setRowCount(len(crops))
        total_days = 0
        for i, c in enumerate(crops):
            self.table.setItem(i, 0, QTableWidgetItem(str(c.id)))
            self.table.setItem(i, 1, QTableWidgetItem(c.name))
            self.table.setItem(i, 2, QTableWidgetItem(str(c.growth_days)))
            self.table.setItem(i, 3, QTableWidgetItem(c.season or "—"))
            min_t = f"{c.min_temp:.0f}" if c.min_temp else "—"
            max_t = f"{c.max_temp:.0f}" if c.max_temp else "—"
            self.table.setItem(i, 4, QTableWidgetItem(f"{min_t}℃ ~ {max_t}℃"))
            total_days += c.growth_days or 0
        avg = round(total_days / len(crops), 1) if crops else 0
        self._update_card(self.total_card, str(len(crops)))
        self._update_card(self.avg_days_card, str(avg))

    def apply_filter(self):
        text = self.search_edit.text().strip().lower()
        for row in range(self.table.rowCount()):
            name = (self.table.item(row, 1).text() or "").lower()
            self.table.setRowHidden(row, text not in name)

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
        est_a = QAction("📊 产量预估", self)
        est_a.triggered.connect(self.estimate_yield)
        menu.addAction(est_a)
        menu.addSeparator()
        del_a = QAction("🗑 删除", self)
        del_a.triggered.connect(self.delete_selected)
        menu.addAction(del_a)
        menu.exec(self.table.viewport().mapToGlobal(pos))

    def open_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("添加作物")
        dialog.setFixedSize(400, 320)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        name_edit = QLineEdit()
        name_edit.setStyleSheet(INPUT_STYLE)
        growth_edit = QLineEdit()
        growth_edit.setStyleSheet(INPUT_STYLE)
        season_combo = QComboBox()
        season_combo.addItems(["春季", "夏季", "秋季", "冬季"])
        season_combo.setStyleSheet(INPUT_STYLE)
        min_edit = QLineEdit()
        min_edit.setStyleSheet(INPUT_STYLE)
        max_edit = QLineEdit()
        max_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("名称"), name_edit)
        form.addRow(QLabel("生长天数"), growth_edit)
        form.addRow(QLabel("季节"), season_combo)
        form.addRow(QLabel("最低温(℃)"), min_edit)
        form.addRow(QLabel("最高温(℃)"), max_edit)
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
                growth = int(growth_edit.text())
                min_t = float(min_edit.text())
                max_t = float(max_edit.text())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = CropService.add_crop(self.team_id, name_edit.text().strip(),
                                           growth, season_combo.currentText(), min_t, max_t)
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
        crop_id = int(self.table.item(row, 0).text())
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑作物")
        dialog.setFixedSize(400, 280)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        name_edit = QLineEdit(self.table.item(row, 1).text())
        name_edit.setStyleSheet(INPUT_STYLE)
        growth_edit = QLineEdit(self.table.item(row, 2).text())
        growth_edit.setStyleSheet(INPUT_STYLE)
        season_combo = QComboBox()
        season_combo.addItems(["春季", "夏季", "秋季", "冬季"])
        season_combo.setCurrentText(self.table.item(row, 3).text())
        season_combo.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("名称"), name_edit)
        form.addRow(QLabel("生长天数"), growth_edit)
        form.addRow(QLabel("季节"), season_combo)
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
                growth = int(growth_edit.text())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = CropService.update_crop(crop_id, name=name_edit.text().strip(),
                                              growth_days=growth, season=season_combo.currentText())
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
        if not rows: return QMessageBox.warning(self, "提示", "请选择作物")
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 个作物吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                CropService.delete_crop(int(self.table.item(row, 0).text()))
            self.refresh_table()

    def estimate_yield(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows: return QMessageBox.warning(self, "提示", "请选择作物")
        for row in rows:
            crop_name = self.table.item(row, 1).text()
            area, ok = QInputDialog.getDouble(self, "产量预估", f"请为「{crop_name}」输入种植面积(亩):", 1, 0, 10000, 2)
            if ok:
                result = CropService.estimate_harvest(crop_name, area)
                QMessageBox.information(self, "预估结果", f"🌾 {crop_name}\n\n种植面积: {area} 亩\n预计产量: {result:,.1f} 公斤")
