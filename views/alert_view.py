from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QComboBox,
                             QFrame, QHeaderView, QAbstractItemView, QMenu)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFont, QBrush, QColor, QAction
from services.alert_service import AlertService
from models import AlertLevel
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class AlertView(QWidget):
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
        self.total_card = self._make_card("🔔", "规则总数", "0", COLORS['primary_light'])
        self.active_card = self._make_card("⚠️", "激活预警", "0", COLORS['warning'])
        self.critical_card = self._make_card("🚨", "严重预警", "0", COLORS['danger'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.active_card)
        stats_row.addWidget(self.critical_card)
        main_layout.addLayout(stats_row)

        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索类型或条件...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 添加规则")
        self.add_btn.setStyleSheet(BTN_PRIMARY)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self.open_add_dialog)

        self.resolve_btn = QPushButton("✔ 解除预警")
        self.resolve_btn.setStyleSheet(BTN_OUTLINE)
        self.resolve_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.resolve_btn.clicked.connect(self.resolve_selected)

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
        action_layout.addWidget(self.resolve_btn)
        action_layout.addWidget(self.delete_btn)
        action_layout.addWidget(self.refresh_btn)
        main_layout.addWidget(action_bar)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "类型", "目标ID", "条件", "级别", "状态"])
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

        hint = QLabel("💡 提示：双击编辑 | 右键菜单 | 低库存时自动生成预警 | 解除后变为非激活")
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
        rules = AlertService.get_all(self.team_id)
        self.table.setRowCount(len(rules))
        active_count = 0
        critical_count = 0
        for i, r in enumerate(rules):
            self.table.setItem(i, 0, QTableWidgetItem(str(r.id)))
            self.table.setItem(i, 1, QTableWidgetItem(r.target_type))
            self.table.setItem(i, 2, QTableWidgetItem(str(r.target_id)))
            self.table.setItem(i, 3, QTableWidgetItem(r.condition))
            level_item = QTableWidgetItem(r.level.value if r.level else "")
            level_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if r.level == AlertLevel.CRITICAL:
                level_item.setBackground(QBrush(QColor(COLORS['danger_light'])))
                level_item.setForeground(QBrush(QColor(COLORS['danger'])))
                critical_count += 1
            elif r.level == AlertLevel.WARNING:
                level_item.setBackground(QBrush(QColor(COLORS['warning_light'])))
                level_item.setForeground(QBrush(QColor(COLORS['warning'])))
            else:
                level_item.setBackground(QBrush(QColor(COLORS['info_light'])))
                level_item.setForeground(QBrush(QColor(COLORS['info'])))
            self.table.setItem(i, 4, level_item)

            status_text = "激活" if r.active else "已解除"
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if r.active:
                active_count += 1
                status_item.setBackground(QBrush(QColor(COLORS['success_light'])))
                status_item.setForeground(QBrush(QColor(COLORS['success'])))
            else:
                status_item.setBackground(QBrush(QColor("#f5f5f5")))
                status_item.setForeground(QBrush(QColor("#757575")))
            self.table.setItem(i, 5, status_item)

        self._update_card(self.total_card, str(len(rules)))
        self._update_card(self.active_card, str(active_count))
        self._update_card(self.critical_card, str(critical_count))

    def apply_filter(self):
        text = self.search_edit.text().strip().lower()
        for row in range(self.table.rowCount()):
            target = (self.table.item(row, 1).text() or "").lower()
            condition = (self.table.item(row, 3).text() or "").lower()
            self.table.setRowHidden(row, text not in target and text not in condition)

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
        res_a = QAction("✔ 解除", self)
        res_a.triggered.connect(self.resolve_selected)
        menu.addAction(res_a)
        menu.addSeparator()
        del_a = QAction("🗑 删除", self)
        del_a.triggered.connect(self.delete_selected)
        menu.addAction(del_a)
        menu.exec(self.table.viewport().mapToGlobal(pos))

    def open_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("添加预警规则")
        dialog.setFixedSize(400, 300)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        type_edit = QLineEdit()
        type_edit.setPlaceholderText("如: 库存、农田、设备")
        type_edit.setStyleSheet(INPUT_STYLE)
        target_id_edit = QLineEdit()
        target_id_edit.setStyleSheet(INPUT_STYLE)
        condition_edit = QLineEdit()
        condition_edit.setPlaceholderText("如: 库存低于安全线")
        condition_edit.setStyleSheet(INPUT_STYLE)
        level_combo = QComboBox()
        level_combo.addItems([l.value for l in AlertLevel])
        level_combo.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("类型"), type_edit)
        form.addRow(QLabel("目标ID"), target_id_edit)
        form.addRow(QLabel("条件描述"), condition_edit)
        form.addRow(QLabel("级别"), level_combo)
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
                tid = int(target_id_edit.text().strip())
            except:
                QMessageBox.warning(dialog, "错误", "目标ID必须为整数")
                return
            level = AlertLevel(level_combo.currentText())
            ok, msg = AlertService.create_rule(self.team_id, type_edit.text().strip(),
                                               tid, condition_edit.text().strip(), level)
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
        rule_id = int(self.table.item(row, 0).text())
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑预警规则")
        dialog.setFixedSize(400, 260)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)
        condition_edit = QLineEdit(self.table.item(row, 3).text())
        condition_edit.setStyleSheet(INPUT_STYLE)
        level_combo = QComboBox()
        level_combo.addItems([l.value for l in AlertLevel])
        level_combo.setCurrentText(self.table.item(row, 4).text())
        level_combo.setStyleSheet(INPUT_STYLE)
        form.addRow(QLabel("条件"), condition_edit)
        form.addRow(QLabel("级别"), level_combo)
        btn_box = QHBoxLayout()
        save_btn = QPushButton("保存修改")
        save_btn.setStyleSheet(BTN_PRIMARY)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(BTN_OUTLINE)
        btn_box.addWidget(save_btn)
        btn_box.addWidget(cancel_btn)
        form.addRow(btn_box)
        def on_save():
            level = AlertLevel(level_combo.currentText())
            ok, msg = AlertService.update_rule(rule_id, condition=condition_edit.text().strip(), level=level)
            if ok:
                QMessageBox.information(dialog, "成功", msg)
                self.refresh_table()
                dialog.accept()
            else:
                QMessageBox.warning(dialog, "失败", msg)
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def resolve_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows: return QMessageBox.warning(self, "提示", "请选择预警")
        for row in rows:
            AlertService.resolve_alert(int(self.table.item(row, 0).text()))
        self.refresh_table()

    def delete_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows: return QMessageBox.warning(self, "提示", "请选择规则")
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 条预警规则吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                AlertService.delete_rule(int(self.table.item(row, 0).text()))
            self.refresh_table()