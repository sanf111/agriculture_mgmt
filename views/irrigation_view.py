from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QFrame,
                             QHeaderView, QAbstractItemView, QMenu)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFont, QBrush, QColor, QAction
from services.irrigation_service import IrrigationService
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class IrrigationView(QWidget):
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
        self.total_card = self._make_card("💧", "计划总数", "0", COLORS['primary_light'])
        self.pending_card = self._make_card("⏳", "待执行", "0", COLORS['warning'])
        self.executed_card = self._make_card("✅", "已执行", "0", COLORS['success'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.pending_card)
        stats_row.addWidget(self.executed_card)
        main_layout.addLayout(stats_row)

        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索农田ID...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 制定计划")
        self.add_btn.setStyleSheet(BTN_PRIMARY)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self.open_add_dialog)

        self.execute_btn = QPushButton("▶ 执行计划")
        self.execute_btn.setStyleSheet(BTN_OUTLINE)
        self.execute_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.execute_btn.clicked.connect(self.execute_selected)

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
        action_layout.addWidget(self.execute_btn)
        action_layout.addWidget(self.delete_btn)
        action_layout.addWidget(self.refresh_btn)
        main_layout.addWidget(action_bar)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "农田ID", "开始时间", "时长(小时)", "用水量(吨)", "状态"])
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

        hint = QLabel("💡 提示：双击编辑 | 右键菜单 | 执行后将自动更新农田状态为「灌溉中」")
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
        plans = IrrigationService.get_all(self.team_id)
        self.table.setRowCount(len(plans))
        pending = 0
        executed = 0
        for i, p in enumerate(plans):
            self.table.setItem(i, 0, QTableWidgetItem(str(p.id)))
            self.table.setItem(i, 1, QTableWidgetItem(str(p.field_id)))
            self.table.setItem(i, 2, QTableWidgetItem(str(p.start_time)[:19] if p.start_time else "—"))
            self.table.setItem(i, 3, QTableWidgetItem(str(p.duration_hours)))
            self.table.setItem(i, 4, QTableWidgetItem(str(p.water_amount)))
            status_item = QTableWidgetItem("已执行" if p.executed else "待执行")
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if p.executed:
                status_item.setBackground(QBrush(QColor(COLORS['success_light'])))
                status_item.setForeground(QBrush(QColor(COLORS['success'])))
                executed += 1
            else:
                status_item.setBackground(QBrush(QColor(COLORS['warning_light'])))
                status_item.setForeground(QBrush(QColor(COLORS['warning'])))
                pending += 1
            self.table.setItem(i, 5, status_item)
        self._update_card(self.total_card, str(len(plans)))
        self._update_card(self.pending_card, str(pending))
        self._update_card(self.executed_card, str(executed))

    def apply_filter(self):
        text = self.search_edit.text().strip()
        for row in range(self.table.rowCount()):
            field_id = (self.table.item(row, 1).text() or "")
            self.table.setRowHidden(row, text not in field_id)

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
        exe_a = QAction("▶ 执行", self)
        exe_a.triggered.connect(self.execute_selected)
        menu.addAction(exe_a)
        menu.addSeparator()
        del_a = QAction("🗑 删除", self)
        del_a.triggered.connect(self.delete_selected)
        menu.addAction(del_a)
        menu.exec(self.table.viewport().mapToGlobal(pos))

    def open_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("制定灌溉计划")
        dialog.setFixedSize(380, 240)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        field_edit = QLineEdit()
        field_edit.setStyleSheet(INPUT_STYLE)
        dur_edit = QLineEdit()
        dur_edit.setStyleSheet(INPUT_STYLE)
        water_edit = QLineEdit()
        water_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("农田ID"), field_edit)
        form.addRow(QLabel("时长(小时)"), dur_edit)
        form.addRow(QLabel("用水量(吨)"), water_edit)
        btn_box = QHBoxLayout()
        ok_btn = QPushButton("确定制定")
        ok_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(ok_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_ok():
            try:
                fid = int(field_edit.text().strip())
                dur = float(dur_edit.text().strip())
                water = float(water_edit.text().strip())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = IrrigationService.schedule_irrigation(self.team_id, fid, dur, water)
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
        plan_id = int(self.table.item(row, 0).text())
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑灌溉计划")
        dialog.setFixedSize(380, 220)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        dur_edit = QLineEdit(self.table.item(row, 3).text())
        dur_edit.setStyleSheet(INPUT_STYLE)
        water_edit = QLineEdit(self.table.item(row, 4).text())
        water_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("时长(小时)"), dur_edit)
        form.addRow(QLabel("用水量(吨)"), water_edit)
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
                dur = float(dur_edit.text().strip())
                water = float(water_edit.text().strip())
            except:
                QMessageBox.warning(dialog, "错误", "数值格式错误")
                return
            ok, msg = IrrigationService.update_plan(plan_id, duration_hours=dur, water_amount=water)
            if ok:
                QMessageBox.information(dialog, "成功", msg)
                self.refresh_table()
                dialog.accept()
            else:
                QMessageBox.warning(dialog, "失败", msg)
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def execute_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows: return QMessageBox.warning(self, "提示", "请选择计划")
        for row in rows:
            plan_id = int(self.table.item(row, 0).text())
            ok, msg = IrrigationService.execute_plan(plan_id)
            if not ok: QMessageBox.warning(self, "失败", msg)
        self.refresh_table()

    def delete_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows: return QMessageBox.warning(self, "提示", "请选择计划")
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 个灌溉计划吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                IrrigationService.delete_plan(int(self.table.item(row, 0).text()))
            self.refresh_table()