from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QDialog, QFormLayout, QMessageBox, QComboBox,
                             QFrame, QHeaderView, QAbstractItemView, QInputDialog,
                             QMenu)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QFont, QBrush, QColor, QAction
from services.field_service import FieldService
from models import FieldStatus
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE, BTN_PRIMARY, BTN_OUTLINE, BTN_DANGER, INPUT_STYLE

class FieldView(QWidget):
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

        # ---- 统计卡片 ----
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self.total_card = self._make_card("📋", "农田总数", "0", COLORS['primary_light'])
        self.idle_card = self._make_card("🟢", "闲置农田", "0", COLORS['success'])
        self.planted_card = self._make_card("🌱", "已种植", "0", COLORS['warning'])
        self.harvest_card = self._make_card("🌽", "待收获", "0", COLORS['danger'])
        stats_row.addWidget(self.total_card)
        stats_row.addWidget(self.idle_card)
        stats_row.addWidget(self.planted_card)
        stats_row.addWidget(self.harvest_card)
        main_layout.addLayout(stats_row)

        # ---- 操作栏 ----
        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 10, 16, 10)
        action_layout.setSpacing(10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索名称或位置...")
        self.search_edit.setStyleSheet(INPUT_STYLE)
        self.search_edit.textChanged.connect(self.apply_filter)

        self.status_filter = QComboBox()
        self.status_filter.addItem("全部状态")
        self.status_filter.addItems([s.value for s in FieldStatus])
        self.status_filter.setStyleSheet(INPUT_STYLE)
        self.status_filter.currentTextChanged.connect(self.apply_filter)

        self.add_btn = QPushButton("＋ 添加农田")
        self.add_btn.setStyleSheet(BTN_PRIMARY)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self.open_add_dialog)

        self.refresh_btn = QPushButton("🔄 刷新")
        self.refresh_btn.setStyleSheet(BTN_OUTLINE)
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh_table)

        action_layout.addWidget(self.search_edit, 2)
        action_layout.addWidget(self.status_filter)
        action_layout.addStretch()
        action_layout.addWidget(self.add_btn)
        action_layout.addWidget(self.refresh_btn)
        main_layout.addWidget(action_bar)

        # ---- 表格 ----
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(["ID", "名称", "面积(亩)", "位置", "土壤类型", "当前作物", "状态", "种植日期"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setStyleSheet(TABLE_STYLE)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.cellDoubleClicked.connect(self.open_edit_dialog)
        self.table.verticalHeader().setVisible(False)
        main_layout.addWidget(self.table, 1)

        # ---- 底部操作栏 ----
        bottom_bar = QHBoxLayout()
        bottom_bar.setSpacing(10)
        
        hint = QLabel("💡 提示：双击行编辑 | 右键更多操作 | 选中多行批量处理")
        hint.setFont(QFont(FONTS['family'], 11))
        hint.setStyleSheet(f"color: {COLORS['text_secondary']};")

        self.recommend_btn = QPushButton("🌱 推荐作物")
        self.recommend_btn.setStyleSheet(BTN_PRIMARY)
        self.recommend_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.recommend_btn.clicked.connect(self.recommend_crop)

        self.status_btn = QPushButton("🔄 变更状态")
        self.status_btn.setStyleSheet(BTN_OUTLINE)
        self.status_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.status_btn.clicked.connect(self.change_status)

        self.delete_btn = QPushButton("🗑 删除选中")
        self.delete_btn.setStyleSheet(BTN_DANGER)
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.clicked.connect(self.delete_selected)

        bottom_bar.addWidget(hint)
        bottom_bar.addStretch()
        bottom_bar.addWidget(self.recommend_btn)
        bottom_bar.addWidget(self.status_btn)
        bottom_bar.addWidget(self.delete_btn)
        main_layout.addLayout(bottom_bar)

    def _make_card(self, icon, title, value, accent_color):
        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet(f"""
            QFrame#card {{
                background: white;
                border-radius: 14px;
                border: 1px solid {COLORS['border_light']};
                border-left: 4px solid {accent_color};
            }}
        """)
        card.setMinimumHeight(88)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(2)

        title_lbl = QLabel(f"{icon}  {title}")
        title_lbl.setFont(QFont(FONTS['family'], 11))
        title_lbl.setStyleSheet(f"color: {COLORS['text_secondary']};")
        layout.addWidget(title_lbl)

        val_lbl = QLabel(value)
        val_lbl.setObjectName("val")
        val_lbl.setFont(QFont(FONTS['family'], 22, QFont.Weight.Bold))
        val_lbl.setStyleSheet(f"color: {COLORS['text_primary']};")
        layout.addWidget(val_lbl)
        return card

    def _update_card(self, card, value):
        lbl = card.findChild(QLabel, "val")
        if lbl:
            lbl.setText(value)

    def refresh_table(self):
        fields = FieldService.get_all_fields(self.team_id)
        self.table.setRowCount(len(fields))
        stats = {"total": 0, "idle": 0, "planted": 0, "harvest": 0}
        for i, f in enumerate(fields):
            self.table.setItem(i, 0, QTableWidgetItem(str(f.id)))
            self.table.setItem(i, 1, QTableWidgetItem(f.name))
            self.table.setItem(i, 2, QTableWidgetItem(f"{f.area_mu:.1f}"))
            self.table.setItem(i, 3, QTableWidgetItem(f.location or "—"))
            self.table.setItem(i, 4, QTableWidgetItem(f.soil_type or "—"))
            self.table.setItem(i, 5, QTableWidgetItem(f.current_crop or "—"))
            
            status_text = f.status.value if f.status else ""
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            color_map = {
                FieldStatus.IDLE: (COLORS['success_light'], COLORS['success']),
                FieldStatus.PLANTED: (COLORS['warning_light'], COLORS['warning']),
                FieldStatus.IRRIGATING: (COLORS['info_light'], COLORS['info']),
                FieldStatus.HARVESTING: (COLORS['danger_light'], COLORS['danger']),
            }
            if f.status in color_map:
                bg, fg = color_map[f.status]
                status_item.setBackground(QBrush(QColor(bg)))
                status_item.setForeground(QBrush(QColor(fg)))
            
            self.table.setItem(i, 6, status_item)
            self.table.setItem(i, 7, QTableWidgetItem(str(f.plant_date) if f.plant_date else "—"))

            if f.status == FieldStatus.IDLE:
                stats["idle"] += 1
            elif f.status == FieldStatus.PLANTED:
                stats["planted"] += 1
            elif f.status == FieldStatus.HARVESTING:
                stats["harvest"] += 1
            stats["total"] += 1

        self._update_card(self.total_card, str(stats["total"]))
        self._update_card(self.idle_card, str(stats["idle"]))
        self._update_card(self.planted_card, str(stats["planted"]))
        self._update_card(self.harvest_card, str(stats["harvest"]))

    def apply_filter(self):
        text = self.search_edit.text().strip().lower()
        status_filter = self.status_filter.currentText()
        for row in range(self.table.rowCount()):
            show = True
            if text:
                name = (self.table.item(row, 1).text() or "").lower()
                loc = (self.table.item(row, 3).text() or "").lower()
                if text not in name and text not in loc:
                    show = False
            if status_filter != "全部状态":
                if (self.table.item(row, 6).text() or "") != status_filter:
                    show = False
            self.table.setRowHidden(row, not show)

    def show_context_menu(self, pos: QPoint):
        row = self.table.rowAt(pos.y())
        if row < 0:
            return
        self.table.selectRow(row)
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{ background: white; border: 1px solid {COLORS['border']}; border-radius: 10px; padding: 6px; }}
            QMenu::item {{ padding: 10px 30px 10px 20px; border-radius: 6px; }}
            QMenu::item:selected {{ background: {COLORS['success_light']}; color: {COLORS['primary_light']}; }}
        """)
        
        edit_action = QAction("✏️ 编辑农田", self)
        edit_action.triggered.connect(lambda: self.open_edit_dialog(row, 0))
        menu.addAction(edit_action)
        
        rec_action = QAction("🌱 推荐作物", self)
        rec_action.triggered.connect(self.recommend_crop)
        menu.addAction(rec_action)
        
        status_action = QAction("🔄 变更状态", self)
        status_action.triggered.connect(self.change_status)
        menu.addAction(status_action)
        
        menu.addSeparator()
        
        del_action = QAction("🗑 删除", self)
        del_action.triggered.connect(self.delete_selected)
        menu.addAction(del_action)
        
        menu.exec(self.table.viewport().mapToGlobal(pos))

    def open_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("添加农田")
        dialog.setFixedSize(420, 320)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)

        name_edit = QLineEdit()
        name_edit.setStyleSheet(INPUT_STYLE)
        area_edit = QLineEdit()
        area_edit.setStyleSheet(INPUT_STYLE)
        loc_edit = QLineEdit()
        loc_edit.setStyleSheet(INPUT_STYLE)
        soil_combo = QComboBox()
        soil_combo.addItems(["壤土", "沙土", "黏土", "黑土", "红土", "黄土"])
        soil_combo.setStyleSheet(INPUT_STYLE)

        form.addRow(QLabel("名称"), name_edit)
        form.addRow(QLabel("面积(亩)"), area_edit)
        form.addRow(QLabel("位置"), loc_edit)
        form.addRow(QLabel("土壤类型"), soil_combo)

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
                area = float(area_edit.text().strip())
            except:
                QMessageBox.warning(dialog, "错误", "面积格式错误")
                return
            ok, msg = FieldService.add_field(self.team_id, name_edit.text().strip(),
                                             area, loc_edit.text().strip(), soil_combo.currentText())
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
        fid = int(self.table.item(row, 0).text())
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑农田")
        dialog.setFixedSize(420, 320)
        dialog.setStyleSheet(f"QDialog {{ background: white; border-radius: 14px; }}")
        form = QFormLayout(dialog)
        form.setContentsMargins(24, 20, 24, 20)
        form.setSpacing(12)

        name_edit = QLineEdit(self.table.item(row, 1).text())
        name_edit.setStyleSheet(INPUT_STYLE)
        area_edit = QLineEdit(self.table.item(row, 2).text())
        area_edit.setStyleSheet(INPUT_STYLE)
        loc_edit = QLineEdit(self.table.item(row, 3).text())
        loc_edit.setStyleSheet(INPUT_STYLE)
        soil_combo = QComboBox()
        soil_combo.addItems(["壤土", "沙土", "黏土", "黑土", "红土", "黄土"])
        current = self.table.item(row, 4).text()
        if current in [soil_combo.itemText(i) for i in range(soil_combo.count())]:
            soil_combo.setCurrentText(current)
        soil_combo.setStyleSheet(INPUT_STYLE)

        form.addRow(QLabel("名称"), name_edit)
        form.addRow(QLabel("面积"), area_edit)
        form.addRow(QLabel("位置"), loc_edit)
        form.addRow(QLabel("土壤"), soil_combo)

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
                area = float(area_edit.text().strip())
            except:
                QMessageBox.warning(dialog, "错误", "面积格式错误")
                return
            ok, msg = FieldService.update_field(fid, name=name_edit.text().strip(),
                                                area_mu=area, location=loc_edit.text().strip(),
                                                soil_type=soil_combo.currentText())
            if ok:
                QMessageBox.information(dialog, "成功", msg)
                self.refresh_table()
                dialog.accept()
            else:
                QMessageBox.warning(dialog, "失败", msg)
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def recommend_crop(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows:
            QMessageBox.warning(self, "提示", "请先选择农田")
            return
        results = []
        for row in rows:
            fid = int(self.table.item(row, 0).text())
            crop = FieldService.recommend_crop(fid)
            name = self.table.item(row, 1).text()
            results.append(f"🌾 {name} → 推荐种植：{crop}")
        QMessageBox.information(self, "作物推荐", "\n\n".join(results))

    def change_status(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows:
            QMessageBox.warning(self, "提示", "请选择农田")
            return
        status, ok = QInputDialog.getItem(self, "变更状态", "选择新状态:",
                                          [s.value for s in FieldStatus], 0, False)
        if ok and status:
            for row in rows:
                fid = int(self.table.item(row, 0).text())
                ok2, msg = FieldService.change_status(fid, FieldStatus(status))
                if not ok2:
                    QMessageBox.warning(self, "失败", msg)
            self.refresh_table()

    def delete_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if not rows:
            QMessageBox.warning(self, "提示", "请选择农田")
            return
        reply = QMessageBox.question(self, "确认删除",
            f"确定要删除选中的 {len(rows)} 块农田吗？\n\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in rows:
                fid = int(self.table.item(row, 0).text())
                FieldService.delete_field(fid)
            self.refresh_table()