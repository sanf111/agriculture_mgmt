from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QFrame, QGridLayout, QPushButton, QScrollArea,
                             QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QColor
from services.dashboard_service import DashboardService
from utils.style import COLORS, FONTS, CARD_STYLE, TABLE_STYLE_CLEAN

class DashboardView(QWidget):
    def __init__(self, user, switch_view_handler):
        super().__init__()
        self.user = user
        self.switch_view = switch_view_handler
        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        self.setStyleSheet(f"background: {COLORS['bg_main']};")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 20)
        outer.setSpacing(20)

        # ---- 头部 ----
        header = QFrame()
        header.setObjectName("card")
        header.setStyleSheet(CARD_STYLE)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(28, 22, 28, 22)

        left = QVBoxLayout()
        welcome = QLabel(f"👋 欢迎回来，{self.user.username}")
        welcome.setFont(QFont(FONTS['family'], 22, QFont.Weight.Bold))
        welcome.setStyleSheet(f"color: {COLORS['text_primary']};")
        left.addWidget(welcome)

        today = QDate.currentDate()
        sub = QLabel(f"📅 {today.toString('yyyy年MM月dd日 dddd')}  ·  {self.user.identity.value}")
        sub.setFont(QFont(FONTS['family'], 12))
        sub.setStyleSheet(f"color: {COLORS['text_secondary']};")
        left.addWidget(sub)
        header_layout.addLayout(left)
        header_layout.addStretch()

        quick_layout = QHBoxLayout()
        quick_layout.setSpacing(10)
        for text, target in [("🌾 农田", "农田管理"), ("📦 库存", "库存管理"),
                              ("💰 销售", "销售管理"), ("📊 报表", "报表统计")]:
            btn = QPushButton(text)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {COLORS['success_light']};
                    color: {COLORS['primary_light']};
                    border: none;
                    border-radius: 8px;
                    padding: 10px 18px;
                    font-size: 13px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background: {COLORS['primary_light']};
                    color: white;
                }}
            """)
            btn.clicked.connect(lambda checked, t=target: self.switch_view(t))
            quick_layout.addWidget(btn)
        header_layout.addLayout(quick_layout)
        outer.addWidget(header)

        # ---- 指标卡片 ----
        cards_grid = QGridLayout()
        cards_grid.setSpacing(14)

        self.cards = {}
        metrics = [
            ("field", "🌾", "农田总数", "0 块", COLORS['primary_light']),
            ("crop", "🌱", "作物品种", "0 种", COLORS['warning']),
            ("inventory", "📦", "库存物品", "0 种", COLORS['info']),
            ("equip", "⚙️", "设备数量", "0 台", "#7c3aed"),
            ("alert", "🔔", "活跃预警", "0 条", COLORS['danger']),
            ("sales", "💰", "本月销售额", "¥0.00", COLORS['primary_light']),
            ("purchase", "🛒", "本月采购额", "¥0.00", COLORS['warning']),
            ("harvest", "🌽", "累计产量", "0 kg", "#059669"),
        ]

        for idx, (key, icon, title, val, accent) in enumerate(metrics):
            card = self._stat_card(icon, title, val, accent)
            self.cards[key] = card
            cards_grid.addWidget(card, idx // 4, idx % 4)

        outer.addLayout(cards_grid)

        # ---- 底部双栏 ----
        bottom = QHBoxLayout()
        bottom.setSpacing(16)

        # 近期操作
        recent_frame = QFrame()
        recent_frame.setObjectName("card")
        recent_frame.setStyleSheet(CARD_STYLE)
        recent_layout = QVBoxLayout(recent_frame)
        recent_layout.setContentsMargins(20, 16, 20, 16)
        recent_title = QLabel("📋 近期农事记录")
        recent_title.setFont(QFont(FONTS['family'], 15, QFont.Weight.Bold))
        recent_title.setStyleSheet(f"color: {COLORS['text_primary']};")
        recent_layout.addWidget(recent_title)

        self.recent_table = QTableWidget()
        self.recent_table.setColumnCount(4)
        self.recent_table.setHorizontalHeaderLabels(["操作", "操作人", "日期", "状态"])
        self.recent_table.setStyleSheet(TABLE_STYLE_CLEAN)
        self.recent_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.recent_table.setMaximumHeight(260)
        self.recent_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.recent_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.recent_table.verticalHeader().setVisible(False)
        recent_layout.addWidget(self.recent_table)
        bottom.addWidget(recent_frame, 3)

        # 快捷信息
        info_frame = QFrame()
        info_frame.setObjectName("card")
        info_frame.setStyleSheet(CARD_STYLE)
        info_layout = QVBoxLayout(info_frame)
        info_layout.setContentsMargins(20, 16, 20, 16)
        info_title = QLabel("💡 系统提示")
        info_title.setFont(QFont(FONTS['family'], 15, QFont.Weight.Bold))
        info_title.setStyleSheet(f"color: {COLORS['text_primary']};")
        info_layout.addWidget(info_title)

        self.info_label = QLabel("加载中...")
        self.info_label.setWordWrap(True)
        self.info_label.setFont(QFont(FONTS['family'], 12))
        self.info_label.setStyleSheet(f"color: {COLORS['text_secondary']}; line-height: 1.8; padding: 10px;")
        info_layout.addWidget(self.info_label)
        info_layout.addStretch()
        bottom.addWidget(info_frame, 2)

        outer.addLayout(bottom, 1)

    def _stat_card(self, icon, title, value, accent_color):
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
        card.setMinimumHeight(100)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(6)

        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont(FONTS['icon_family'], 22))
        layout.addWidget(icon_lbl)

        self.__dict__[f"_{title}_val"] = value
        val_lbl = QLabel(value)
        val_lbl.setFont(QFont(FONTS['family'], 20, QFont.Weight.Bold))
        val_lbl.setStyleSheet(f"color: {COLORS['text_primary']};")
        val_lbl.setObjectName("valLabel")
        layout.addWidget(val_lbl)

        title_lbl = QLabel(title)
        title_lbl.setFont(QFont(FONTS['family'], 11))
        title_lbl.setStyleSheet(f"color: {COLORS['text_secondary']};")
        layout.addWidget(title_lbl)

        return card

    def refresh(self):
        data = DashboardService.get_overview(self.user.team_id)

        card_values = {
            "field": f"{data['field_count']} 块",
            "crop": f"{data['crop_count']} 种",
            "inventory": f"{data['inventory_count']} 种",
            "equip": f"{data['equip_count']} 台",
            "alert": f"{data['active_alerts']} 条",
            "sales": f"¥{data['month_sales']:,.2f}",
            "purchase": f"¥{data['month_purchases']:,.2f}",
            "harvest": f"{data['total_harvest']:,.1f} kg",
        }

        for key, card in self.cards.items():
            lbl = card.findChild(QLabel, "valLabel")
            if lbl:
                lbl.setText(card_values[key])

        # 近期记录
        records = data['recent_records']
        self.recent_table.setRowCount(len(records))
        for i, r in enumerate(records):
            self.recent_table.setItem(i, 0, QTableWidgetItem(r.operation))
            self.recent_table.setItem(i, 1, QTableWidgetItem(r.operator))
            self.recent_table.setItem(i, 2, QTableWidgetItem(str(r.record_date)))
            status_text = r.status.value if r.status else ""
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.recent_table.setItem(i, 3, status_item)

        # 智能提示
        tips = []
        if data['low_stock'] > 0:
            tips.append(f"⚠️ 有 <b style='color:#d32f2f'>{data['low_stock']}</b> 种物品库存低于安全线，建议尽快补货。")
        if data['active_alerts'] > 0:
            tips.append(f"🔔 当前有 <b style='color:#ed6c02'>{data['active_alerts']}</b> 条活跃预警待处理。")
        if data['field_count'] == 0:
            tips.append("🌾 您还没有添加农田，点击「农田管理」开始吧。")
        if data['crop_count'] == 0:
            tips.append("🌱 作物目录为空，建议先添加常用作物品种。")
        if data['month_sales_count'] == 0:
            tips.append("💡 本月暂无销售记录。")
        if not tips:
            tips.append("✅ 一切运行正常，祝您丰收！")

        self.info_label.setText("<br>".join(f"• {t}" for t in tips))
