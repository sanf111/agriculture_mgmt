from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QComboBox,
                             QFrame, QHeaderView, QAbstractItemView, QDateEdit,
                             QMenu)
from PyQt6.QtCore import Qt, QDate, QPoint
from PyQt6.QtGui import QFont, QAction
from services.personnel_service import PersonnelService
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class PersonnelView(QWidget):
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
        self.total_card = self._make_card("👤", "人员总数", "0", COLORS['primary_light'])
        self.position_card = self._make_card("💼", "岗位数", "0", COLORS['info'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.position_card)
        stats_row.addStretch()
        main_layout.addLayout(stats_row)

        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索姓名或职位...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 添加人员")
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
        self.table.setHorizontalHeaderLabels(["ID", "姓名", "职位", "电话", "入职日期"])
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

        hint = QLabel("💡 提示：双击编辑 | 右键菜单 | 支持自定义职位名称")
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
        persons = PersonnelService.get_all(self.team_id)
        self.table.setRowCount(len(persons))
        positions = set()
        for i, p in enumerate(persons):
            self.table.setItem(i, 0, QTableWidgetItem(str(p.id)))
            self.table.setItem(i, 1, QTableWidgetItem(p.name))
            self.table.setItem(i, 2, QTableWidgetItem(p.position))
            self.table.setItem(i, 3, QTableWidgetItem(p.phone))
            self.table.setItem(i, 4, QTableWidgetItem(str(p.hire_date) if p.hire_date else "—"))
            positions.add(p.position)
        self._update_card(self.total_card, str(len(persons)))
        self._update_card(self.position_card, str(len(positions)))

    def apply_filter(self):
        text = self.search_edit.text().strip().lower()
        for row in range(self.table.rowCount()):
            name = (self.table.item(row, 1).text() or "").lower()
            position = (self.table.item(row, 2).text() or "").lower()
            self.table.setRowHidden(row, text not in name and text not in position)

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
        dialog.setWindowTitle("添加人员")
        dialog.setFixedSize(380, 300)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        name_edit = QLineEdit()
        name_edit.setStyleSheet(INPUT_STYLE)
        position_combo = QComboBox()
        position_combo.addItems(["农场主", "技术员", "操作工", "销售员", "财务", "管理员"])
        position_combo.setEditable(True)
        position_combo.setStyleSheet(INPUT_STYLE)
        phone_edit = QLineEdit()
        phone_edit.setStyleSheet(INPUT_STYLE)
        date_edit = QDateEdit()
        date_edit.setDate(QDate.currentDate())
        date_edit.setCalendarPopup(True)
        date_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("姓名"), name_edit)
        form.addRow(QLabel("职位"), position_combo)
        form.addRow(QLabel("电话"), phone_edit)
        form.addRow(QLabel("入职日期"), date_edit)
        btn_box = QHBoxLayout()
        ok_btn = QPushButton("确定添加")
        ok_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(ok_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_ok():
            name = name_edit.text().strip()
            if not name:
                QMessageBox.warning(dialog, "错误", "姓名不能为空")
                return
            ok, msg = PersonnelService.add_person(self.team_id, name, position_combo.currentText(),
                                                  phone_edit.text().strip(), date_edit.date().toPyDate())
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
        person_id = int(self.table.item(row, 0).text())
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑人员")
        dialog.setFixedSize(380, 300)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        name_edit = QLineEdit(self.table.item(row, 1).text())
        name_edit.setStyleSheet(INPUT_STYLE)
        position_combo = QComboBox()
        position_combo.addItems(["农场主", "技术员", "操作工", "销售员", "财务", "管理员"])
        position_combo.setEditable(True)
        position_combo.setCurrentText(self.table.item(row, 2).text())
        position_combo.setStyleSheet(INPUT_STYLE)
        phone_edit = QLineEdit(self.table.item(row, 3).text())
        phone_edit.setStyleSheet(INPUT_STYLE)
        date_str = (self.table.item(row, 4).text() or "")
        date_edit = QDateEdit()
        if date_str and date_str != "—":
            date_edit.setDate(QDate.fromString(date_str, "yyyy-MM-dd"))
        else:
            date_edit.setDate(QDate.currentDate())
        date_edit.setCalendarPopup(True)
        date_edit.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("姓名"), name_edit)
        form.addRow(QLabel("职位"), position_combo)
        form.addRow(QLabel("电话"), phone_edit)
        form.addRow(QLabel("入职日期"), date_edit)
        btn_box = QHBoxLayout()
        save_btn = QPushButton("保存修改")
        save_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(save_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_save():
            ok, msg = PersonnelService.update_person(person_id, name=name_edit.text().strip(),
                                                     position=position_combo.currentText(),
                                                     phone=phone_edit.text().strip(),
                                                     hire_date=date_edit.date().toPyDate())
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
        if not rows: return QMessageBox.warning(self, "提示", "请选择人员")
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 名人员吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                PersonnelService.delete_person(int(self.table.item(row, 0).text()))
            self.refresh_table()