from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QFrame,
                             QHeaderView, QAbstractItemView, QComboBox,
                             QProgressBar, QSizePolicy)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from services.report_service import ReportService
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE_CLEAN, BTN_PRIMARY, INPUT_STYLE

class ReportView(QWidget):
    def __init__(self, team_id):
        super().__init__()
        self.team_id = team_id
        self.setStyleSheet(f"background: {COLORS['bg_main']};")
        self.setup_ui()
        self.load_initial()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 16, 20, 16)
        main_layout.setSpacing(16)

        # ---- 统计卡片 ----
        stats_row = QHBoxLayout()
        stats_row.setSpacing(14)
        self.sales_card = self._stat_card("💰", "本月销售额", "¥0.00", COLORS['primary_light'])
        self.purchase_card = self._stat_card("🛒", "本月采购额", "¥0.00", COLORS['warning'])
        self.low_card = self._stat_card("⚠️", "低库存预警", "0 种", COLORS['danger'])
        self.profit_card = self._stat_card("📈", "本月毛利", "¥0.00", "#059669")
        stats_row.addWidget(self.sales_card)
        stats_row.addWidget(self.purchase_card)
        stats_row.addWidget(self.profit_card)
        stats_row.addWidget(self.low_card)
        main_layout.addLayout(stats_row)

        # ---- 年月选择 ----
        action_bar = QFrame()
        action_bar.setObjectName("card")
        action_bar.setStyleSheet(CARD_STYLE)
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(16, 12, 16, 12)

        self.year_combo = QComboBox()
        self.year_combo.addItems([str(y) for y in range(QDate.currentDate().year() - 5, QDate.currentDate().year() + 1)])
        self.year_combo.setCurrentText(str(QDate.currentDate().year()))
        self.year_combo.setStyleSheet(INPUT_STYLE)
        self.year_combo.setFixedWidth(100)

        self.month_combo = QComboBox()
        self.month_combo.addItems([str(m) for m in range(1, 13)])
        self.month_combo.setCurrentText(str(QDate.currentDate().month()))
        self.month_combo.setStyleSheet(INPUT_STYLE)
        self.month_combo.setFixedWidth(80)

        query_btn = QPushButton("🔍 查询统计")
        query_btn.setStyleSheet(BTN_PRIMARY)
        query_btn.clicked.connect(self.load_reports)

        action_layout.addWidget(QLabel("📅"))
        action_layout.addWidget(self.year_combo)
        action_layout.addWidget(QLabel("年"))
        action_layout.addWidget(self.month_combo)
        action_layout.addWidget(QLabel("月"))
        action_layout.addWidget(query_btn)
        action_layout.addStretch()
        main_layout.addWidget(action_bar)

        # 双表格布局
        tables_layout = QHBoxLayout()
        tables_layout.setSpacing(14)

        # 销售表格
        sales_panel = self._make_panel("📈  月度销售统计")
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(3)
        self.sales_table.setHorizontalHeaderLabels(["指标", "数值", "趋势"])
        self.sales_table.setStyleSheet(TABLE_STYLE_CLEAN)
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.sales_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.sales_table.verticalHeader().setVisible(False)
        sales_panel.layout().addWidget(self.sales_table)
        tables_layout.addWidget(sales_panel)

        # 采购表格
        purchase_panel = self._make_panel("🛒  月度采购统计")
        self.purchase_table = QTableWidget()
        self.purchase_table.setColumnCount(3)
        self.purchase_table.setHorizontalHeaderLabels(["指标", "数值", "趋势"])
        self.purchase_table.setStyleSheet(TABLE_STYLE_CLEAN)
        self.purchase_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.purchase_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.purchase_table.verticalHeader().setVisible(False)
        purchase_panel.layout().addWidget(self.purchase_table)
        tables_layout.addWidget(purchase_panel)
        main_layout.addLayout(tables_layout)

        # 产量统计
        yield_panel = self._make_panel("🌽  作物产量明细")
        self.yield_table = QTableWidget()
        self.yield_table.setColumnCount(3)
        self.yield_table.setHorizontalHeaderLabels(["作物名称", "总产量(kg)", "占比"])
        self.yield_table.setStyleSheet(TABLE_STYLE_CLEAN)
        self.yield_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.yield_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.yield_table.verticalHeader().setVisible(False)
        yield_panel.layout().addWidget(self.yield_table)
        main_layout.addWidget(yield_panel, 1)

    def _stat_card(self, icon, title, value, accent):
        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet(f"""
            QFrame#card {{
                background: white;
                border-radius: 14px;
                border: 1px solid {COLORS['border_light']};
                border-top: 3px solid {accent};
            }}
        """)
        card.setMinimumHeight(100)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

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

    def _make_panel(self, title):
        panel = QFrame()
        panel.setObjectName("card")
        panel.setStyleSheet(CARD_STYLE)
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(16, 12, 16, 12)
        title_lbl = QLabel(title)
        title_lbl.setFont(QFont(FONTS['family'], 14, QFont.Weight.Bold))
        title_lbl.setStyleSheet(f"color: {COLORS['text_primary']};")
        pv.addWidget(title_lbl)
        return panel

    def _update_stat(self, card, value):
        lbl = card.findChild(QLabel, "val")
        if lbl:
            lbl.setText(value)

    def load_initial(self):
        year = int(self.year_combo.currentText())
        month = int(self.month_combo.currentText())
        self.load_sales(year, month)
        self.load_purchases(year, month)
        self.load_yield()
        self.load_inventory_warnings()

    def load_reports(self):
        year = int(self.year_combo.currentText())
        month = int(self.month_combo.currentText())
        self.load_sales(year, month)
        self.load_purchases(year, month)

    def load_sales(self, year, month):
        result = ReportService.monthly_sales_summary(self.team_id, year, month)
        self.sales_table.setRowCount(3)
        sales_total = result.total if result and result.total else 0
        sales_count = result.count if result and result.count else 0
        avg_order = round(sales_total / sales_count, 2) if sales_count else 0

        items = [
            ("总销售额", f"¥{sales_total:,.2f}", "📊"),
            ("订单数量", f"{sales_count} 单", "📋"),
            ("平均单价", f"¥{avg_order:,.2f}", "💵"),
        ]
        for i, (k, v, icon) in enumerate(items):
            self.sales_table.setItem(i, 0, QTableWidgetItem(k))
            self.sales_table.setItem(i, 1, QTableWidgetItem(v))
            self.sales_table.setItem(i, 2, QTableWidgetItem(icon))
        self._update_stat(self.sales_card, f"¥{sales_total:,.2f}")

    def load_purchases(self, year, month):
        result = ReportService.monthly_purchase_summary(self.team_id, year, month)
        self.purchase_table.setRowCount(3)
        pur_total = result.total if result and result.total else 0
        pur_count = result.count if result and result.count else 0
        avg_pur = round(pur_total / pur_count, 2) if pur_count else 0

        items = [
            ("总采购额", f"¥{pur_total:,.2f}", "📊"),
            ("采购单数", f"{pur_count} 单", "📋"),
            ("平均单价", f"¥{avg_pur:,.2f}", "💵"),
        ]
        for i, (k, v, icon) in enumerate(items):
            self.purchase_table.setItem(i, 0, QTableWidgetItem(k))
            self.purchase_table.setItem(i, 1, QTableWidgetItem(v))
            self.purchase_table.setItem(i, 2, QTableWidgetItem(icon))
        self._update_stat(self.purchase_card, f"¥{pur_total:,.2f}")

        # 毛利 = 销售额 - 采购额
        sales_result = ReportService.monthly_sales_summary(self.team_id, year, month)
        sales_t = sales_result.total if sales_result and sales_result.total else 0
        profit = sales_t - pur_total
        self._update_stat(self.profit_card, f"¥{profit:,.2f}")

    def load_yield(self):
        results = ReportService.yield_by_crop(self.team_id)
        self.yield_table.setRowCount(len(results))
        total_yield = sum(y for _, y in results)
        for i, (crop, total) in enumerate(results):
            self.yield_table.setItem(i, 0, QTableWidgetItem(crop))
            self.yield_table.setItem(i, 1, QTableWidgetItem(f"{total:,.1f}"))
            pct = f"{total / total_yield * 100:.1f}%" if total_yield > 0 else "0%"
            pct_item = QTableWidgetItem(pct)
            pct_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.yield_table.setItem(i, 2, pct_item)

    def load_inventory_warnings(self):
        _, low = ReportService.inventory_summary(self.team_id)
        self._update_stat(self.low_card, f"{low} 种")
