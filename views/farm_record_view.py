from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QComboBox,
                             QFrame, QHeaderView, QAbstractItemView, QDateEdit,
                             QMenu)
from PyQt6.QtCore import Qt, QDate, QPoint
from PyQt6.QtGui import QFont, QBrush, QColor, QAction
from services.farm_record_service import FarmRecordService
from models import RecordStatus
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class FarmRecordView(QWidget):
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
        self.total_card = self._make_card("📋", "记录总数", "0", COLORS['primary_light'])
        self.pending_card = self._make_card("⏳", "待审核", "0", COLORS['warning'])
        self.approved_card = self._make_card("✅", "已批准", "0", COLORS['success'])
        self.completed_card = self._make_card("🏁", "已完成", "0", COLORS['info'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.pending_card)
        stats_row.addWidget(self.approved_card)
        stats_row.addWidget(self.completed_card)
        main_layout.addLayout(stats_row)

        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索操作或操作人...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.status_filter = QComboBox()
        self.status_filter.addItem("全部状态")
        self.status_filter.addItems([s.value for s in RecordStatus])
        self.status_filter.setStyleSheet(INPUT_STYLE)
        self.status_filter.currentTextChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 新增记录")
        self.add_btn.setStyleSheet(BTN_PRIMARY)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self.open_add_dialog)

        self.approve_btn = QPushButton("✔ 批准")
        self.approve_btn.setStyleSheet(BTN_OUTLINE)
        self.approve_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.approve_btn.clicked.connect(self.approve_selected)

        self.complete_btn = QPushButton("🏁 完成")
        self.complete_btn.setStyleSheet(BTN_OUTLINE)
        self.complete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.complete_btn.clicked.connect(self.complete_selected)

        self.delete_btn = QPushButton("🗑 删除")
        self.delete_btn.setStyleSheet(BTN_DANGER)
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.clicked.connect(self.delete_selected)

        self.refresh_btn = QPushButton("🔄 刷新")
        self.refresh_btn.setStyleSheet(BTN_OUTLINE)
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh_table)

        action_layout.addWidget(self.search_edit, 1)
        action_layout.addWidget(self.status_filter)
        action_layout.addStretch()
        action_layout.addWidget(self.add_btn)
        action_layout.addWidget(self.approve_btn)
        action_layout.addWidget(self.complete_btn)
        action_layout.addWidget(self.delete_btn)
        action_layout.addWidget(self.refresh_btn)
        main_layout.addWidget(action_bar)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "农田ID", "操作", "操作人", "日期", "详情", "状态"])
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

        hint = QLabel("💡 提示：双击编辑 | 右键菜单 | 记录流转：待审核→批准→完成")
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
        records = FarmRecordService.get_all(self.team_id)
        self.table.setRowCount(len(records))
        stats = {"total": 0, "pending": 0, "approved": 0, "completed": 0}
        for i, r in enumerate(records):
            self.table.setItem(i, 0, QTableWidgetItem(str(r.id)))
            self.table.setItem(i, 1, QTableWidgetItem(str(r.field_id)))
            self.table.setItem(i, 2, QTableWidgetItem(r.operation))
            self.table.setItem(i, 3, QTableWidgetItem(r.operator))
            self.table.setItem(i, 4, QTableWidgetItem(str(r.record_date)))
            self.table.setItem(i, 5, QTableWidgetItem(r.detail or "—"))
            status_item = QTableWidgetItem(r.status.value if r.status else "")
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            color_map = {
                RecordStatus.PENDING: (COLORS['warning_light'], COLORS['warning']),
                RecordStatus.APPROVED: (COLORS['success_light'], COLORS['success']),
                RecordStatus.COMPLETED: (COLORS['info_light'], COLORS['info']),
            }
            if r.status in color_map:
                bg, fg = color_map[r.status]
                status_item.setBackground(QBrush(QColor(bg)))
                status_item.setForeground(QBrush(QColor(fg)))
            self.table.setItem(i, 6, status_item)

            if r.status == RecordStatus.PENDING:
                stats["pending"] += 1
            elif r.status == RecordStatus.APPROVED:
                stats["approved"] += 1
            elif r.status == RecordStatus.COMPLETED:
                stats["completed"] += 1
            stats["total"] += 1

        for card, key in [(self.total_card, "total"), (self.pending_card, "pending"),
                          (self.approved_card, "approved"), (self.completed_card, "completed")]:
            self._update_card(card, str(stats[key]))

    def apply_filter(self):
        text = self.search_edit.text().strip().lower()
        status = self.status_filter.currentText()
        for row in range(self.table.rowCount()):
            show = True
            if text:
                op = (self.table.item(row, 2).text() or "").lower()
                operator = (self.table.item(row, 3).text() or "").lower()
                if text not in op and text not in operator:
                    show = False
            if status != "全部状态":
                if (self.table.item(row, 6).text() or "") != status:
                    show = False
            self.table.setRowHidden(row, not show)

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
        app_a = QAction("✔ 批准", self)
        app_a.triggered.connect(self.approve_selected)
        menu.addAction(app_a)
        com_a = QAction("🏁 完成", self)
        com_a.triggered.connect(self.complete_selected)
        menu.addAction(com_a)
        menu.addSeparator()
        del_a = QAction("🗑 删除", self)
        del_a.triggered.connect(self.delete_selected)
        menu.addAction(del_a)
        menu.exec(self.table.viewport().mapToGlobal(pos))

    def open_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("新增农事记录")
        dialog.setFixedSize(420, 340)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        field_edit = QLineEdit()
        field_edit.setStyleSheet(INPUT_STYLE)
        operation_combo = QComboBox()
        operation_combo.addItems(["播种", "施肥", "除草", "灌溉", "收割", "耕地", "打药", "其他"])
        operation_combo.setEditable(True)
        operation_combo.setStyleSheet(INPUT_STYLE)
        operator_edit = QLineEdit()
        operator_edit.setStyleSheet(INPUT_STYLE)
        date_edit = QDateEdit()
        date_edit.setDate(QDate.currentDate())
        date_edit.setCalendarPopup(True)
        date_edit.setStyleSheet(INPUT_STYLE)
        detail_edit = QLineEdit()
        detail_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("农田ID"), field_edit)
        form.addRow(QLabel("操作类型"), operation_combo)
        form.addRow(QLabel("操作人"), operator_edit)
        form.addRow(QLabel("日期"), date_edit)
        form.addRow(QLabel("详情"), detail_edit)
        btn_box = QHBoxLayout()
        ok_btn = QPushButton("提交审核")
        ok_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(ok_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_ok():
            try:
                fid = int(field_edit.text().strip())
            except:
                QMessageBox.warning(dialog, "错误", "农田ID必须为整数")
                return
            ok, msg = FarmRecordService.add_record(
                self.team_id, fid, operation_combo.currentText(), operator_edit.text().strip(),
                date_edit.date().toPyDate(), detail_edit.text().strip())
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
        dialog.setWindowTitle("编辑记录")
        dialog.setFixedSize(400, 280)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        op_edit = QLineEdit(self.table.item(row, 2).text())
        op_edit.setStyleSheet(INPUT_STYLE)
        operator_edit = QLineEdit(self.table.item(row, 3).text())
        operator_edit.setStyleSheet(INPUT_STYLE)
        detail_edit = QLineEdit(self.table.item(row, 5).text())
        detail_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("操作"), op_edit)
        form.addRow(QLabel("操作人"), operator_edit)
        form.addRow(QLabel("详情"), detail_edit)
        btn_box = QHBoxLayout()
        save_btn = QPushButton("保存修改")
        save_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(save_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_save():
            ok, msg = FarmRecordService.update_record(rec_id, operation=op_edit.text().strip(),
                                                      operator=operator_edit.text().strip(),
                                                      detail=detail_edit.text().strip())
            if ok:
                QMessageBox.information(dialog, "成功", msg)
                self.refresh_table()
                dialog.accept()
            else:
                QMessageBox.warning(dialog, "失败", msg)
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def approve_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows: return QMessageBox.warning(self, "提示", "请选择记录")
        for row in rows:
            rec_id = int(self.table.item(row, 0).text())
            ok, msg = FarmRecordService.approve(rec_id)
            if not ok: QMessageBox.warning(self, "失败", msg)
        self.refresh_table()

    def complete_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows: return QMessageBox.warning(self, "提示", "请选择记录")
        for row in rows:
            rec_id = int(self.table.item(row, 0).text())
            ok, msg = FarmRecordService.complete(rec_id)
            if not ok: QMessageBox.warning(self, "失败", msg)
        self.refresh_table()

    def delete_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows: return QMessageBox.warning(self, "提示", "请选择记录")
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 条记录吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                FarmRecordService.delete_record(int(self.table.item(row, 0).text()))
            self.refresh_table()