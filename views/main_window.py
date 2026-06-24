from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                             QStackedWidget, QListWidget, QListWidgetItem,
                             QLabel, QPushButton, QFrame, QMessageBox,
                             QStatusBar, QMenu, QFileDialog, QSizePolicy)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QFont, QAction, QIcon
from views.field_view import FieldView
from views.crop_view import CropView
from views.farm_record_view import FarmRecordView
from views.inventory_view import InventoryView
from views.sales_view import SalesView
from views.purchase_view import PurchaseView
from views.report_view import ReportView
from views.alert_view import AlertView
from views.equipment_view import EquipmentView
from views.irrigation_view import IrrigationView
from views.harvest_view import HarvestView
from views.personnel_view import PersonnelView
from views.team_view import TeamView
from views.join_team_view import JoinTeamView
from views.dashboard_view import DashboardView
from services.export_service import ExportService
from models import Identity, UserRole
from utils.style import COLORS, FONTS
import os

class MainWindow(QMainWindow):
    PERMISSIONS = {
        UserRole.ADMIN: [
            "农田管理", "作物管理", "农事记录", "库存管理",
            "销售管理", "采购管理", "报表统计", "预警管理",
            "设备管理", "灌溉管理", "收获管理", "人员管理"
        ],
        UserRole.OPERATOR: [
            "农田管理", "作物管理", "农事记录", "库存管理",
            "灌溉管理", "收获管理", "报表统计", "预警管理"
        ],
        UserRole.VIEWER: [
            "报表统计", "预警管理"
        ]
    }

    ICONS = {
        "农田管理": "🌾", "作物管理": "🌱", "农事记录": "📋",
        "库存管理": "📦", "销售管理": "💰", "采购管理": "🛒",
        "报表统计": "📊", "预警管理": "🔔", "设备管理": "⚙️",
        "灌溉管理": "💧", "收获管理": "🌽", "人员管理": "👤",
        "仪表盘": "🏠",
    }

    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle(f"智慧农业管理系统 · {user.username} · {user.identity.value}")
        self.resize(1400, 860)
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(f"background-color: {COLORS['bg_main']};")

        if user.identity == Identity.COMPANY_STAFF and not user.team_id:
            self.setup_no_team_ui()
        else:
            self.setup_main_ui()
            self.setup_status_bar()
            self.setup_menu_bar()

    def setup_no_team_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        join_view = JoinTeamView(self.user)
        layout.addWidget(join_view)

    def setup_main_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ======= 侧边栏 =======
        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #0a1f14, stop:0.3 #0e281a, stop:1 #0d2216);
                border-right: 1px solid #1a3a28;
            }}
            QLabel {{ color: {COLORS['text_white']}; background: transparent; }}
        """)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Logo区域
        logo_frame = QFrame()
        logo_frame.setStyleSheet("QFrame { background: rgba(0,0,0,0.2); border-bottom: 1px solid #1a3a28; }")
        logo_layout = QVBoxLayout(logo_frame)
        logo_layout.setContentsMargins(20, 22, 20, 18)
        
        logo_title = QLabel("🌾  智慧农业")
        logo_title.setFont(QFont(FONTS['family'], 18, QFont.Weight.Bold))
        logo_title.setStyleSheet(f"color: #ffd54f;")
        logo_layout.addWidget(logo_title)
        
        logo_sub = QLabel("高效种植 · 科学管理")
        logo_sub.setFont(QFont(FONTS['family'], 10))
        logo_sub.setStyleSheet(f"color: #6d9a7c;")
        logo_layout.addWidget(logo_sub)
        sidebar_layout.addWidget(logo_frame)

        # 用户区域
        user_frame = QFrame()
        user_frame.setStyleSheet("QFrame { background: transparent; border-bottom: 1px solid #1a3a28; }")
        user_layout = QVBoxLayout(user_frame)
        user_layout.setContentsMargins(20, 16, 20, 16)
        user_layout.setSpacing(4)
        
        user_row = QHBoxLayout()
        avatar = QLabel("🧑‍🌾")
        avatar.setFont(QFont(FONTS['icon_family'], 22))
        avatar.setFixedWidth(36)
        user_row.addWidget(avatar)
        
        user_info = QVBoxLayout()
        name_lbl = QLabel(self.user.username)
        name_lbl.setFont(QFont(FONTS['family'], 12, QFont.Weight.Bold))
        name_lbl.setStyleSheet(f"color: {COLORS['text_white']};")
        role_lbl = QLabel(f"{self.user.identity.value} · {self.user.role.value}")
        role_lbl.setFont(QFont(FONTS['family'], 9))
        role_lbl.setStyleSheet(f"color: #6d9a7c;")
        user_info.addWidget(name_lbl)
        user_info.addWidget(role_lbl)
        user_row.addLayout(user_info)
        user_row.addStretch()
        user_layout.addLayout(user_row)
        sidebar_layout.addWidget(user_frame)

        # 菜单列表
        self.menu_list = QListWidget()
        self.menu_list.setStyleSheet(f"""
            QListWidget {{
                background: transparent;
                border: none;
                color: #9dbaa8;
                font-size: 13px;
                padding: 8px 0;
            }}
            QListWidget::item {{
                padding: 12px 18px;
                border-radius: 8px;
                margin: 2px 10px;
            }}
            QListWidget::item:selected {{
                background-color: rgba(76,175,80,0.2);
                color: white;
                border-left: 3px solid {COLORS['accent']};
                padding-left: 15px;
            }}
            QListWidget::item:hover:!selected {{
                background-color: rgba(255,255,255,0.06);
                color: #d0e8d8;
            }}
        """)
        self.menu_list.setSpacing(0)
        sidebar_layout.addWidget(self.menu_list)
        sidebar_layout.addStretch()

        # 底部操作
        bottom_frame = QFrame()
        bottom_frame.setStyleSheet("QFrame { background: rgba(0,0,0,0.15); border-top: 1px solid #1a3a28; }")
        bottom_layout = QVBoxLayout(bottom_frame)
        bottom_layout.setContentsMargins(10, 8, 10, 12)
        bottom_layout.setSpacing(4)
        
        team_btn = QPushButton("👥  团队管理")
        team_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        team_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                border-radius: 8px;
                color: #9dbaa8;
                text-align: left;
                padding: 9px 10px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background: rgba(255,255,255,0.08);
                color: white;
            }}
        """)
        team_btn.clicked.connect(self.open_team_management)
        bottom_layout.addWidget(team_btn)

        export_btn = QPushButton("📥  导出数据")
        export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        export_btn.setStyleSheet(team_btn.styleSheet())
        export_btn.clicked.connect(self.export_data)
        bottom_layout.addWidget(export_btn)

        sidebar_layout.addWidget(bottom_frame)

        # ======= 内容区 =======
        content = QFrame()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

        # ======= 构建视图 =======
        self.views = {}
        
        # 仪表盘始终存在
        dashboard = DashboardView(self.user, self.switch_to_view)
        self.views["仪表盘"] = dashboard
        self.stack.addWidget(dashboard)
        
        allowed = self.PERMISSIONS.get(self.user.role, [])
        for name in allowed:
            view = self._create_view(name)
            if view:
                self.views[name] = view
                self.stack.addWidget(view)

        # 仪表盘作为第一个菜单项
        dash_item = QListWidgetItem(f"  {self.ICONS.get('仪表盘', '🏠')}  仪表盘")
        dash_item.setSizeHint(QSize(0, 44))
        self.menu_list.addItem(dash_item)

        for name in allowed:
            item = QListWidgetItem(f"  {self.ICONS.get(name, '📄')}  {name}")
            item.setSizeHint(QSize(0, 44))
            self.menu_list.addItem(item)

        self.menu_list.currentRowChanged.connect(self.switch_view)
        self.menu_list.setCurrentRow(0)

    def _create_view(self, name):
        factory = {
            "农田管理": lambda: FieldView(self.user.team_id),
            "作物管理": lambda: CropView(self.user.team_id),
            "农事记录": lambda: FarmRecordView(self.user.team_id),
            "库存管理": lambda: InventoryView(self.user.team_id),
            "销售管理": lambda: SalesView(self.user.team_id),
            "采购管理": lambda: PurchaseView(self.user.team_id),
            "报表统计": lambda: ReportView(self.user.team_id),
            "预警管理": lambda: AlertView(self.user.team_id),
            "设备管理": lambda: EquipmentView(self.user.team_id),
            "灌溉管理": lambda: IrrigationView(self.user.team_id),
            "收获管理": lambda: HarvestView(self.user.team_id),
            "人员管理": lambda: PersonnelView(self.user.team_id),
        }
        func = factory.get(name)
        return func() if func else None

    def switch_view(self, index):
        names = list(self.views.keys())
        if 0 <= index < len(names):
            name = names[index]
            view = self.views[name]
            if hasattr(view, 'refresh'):
                view.refresh()
            elif hasattr(view, 'refresh_table'):
                view.refresh_table()
            elif hasattr(view, 'load_initial'):
                view.load_initial()
            self.stack.setCurrentWidget(view)

    def switch_to_view(self, name):
        if name in self.views:
            names = list(self.views.keys())
            idx = names.index(name)
            self.menu_list.setCurrentRow(idx)

    def open_team_management(self):
        dlg = TeamView(self.user)
        self.stack.addWidget(dlg)
        self.stack.setCurrentWidget(dlg)

    def export_data(self):
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background: white;
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
                padding: 6px;
            }}
            QMenu::item {{
                padding: 10px 30px 10px 24px;
                border-radius: 6px;
            }}
            QMenu::item:selected {{
                background: {COLORS['success_light']};
                color: {COLORS['primary_light']};
            }}
        """)
        
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        
        actions = [
            ("🌾 导出农田数据", lambda: self._do_export(ExportService.export_fields)),
            ("📦 导出库存数据", lambda: self._do_export(ExportService.export_inventory)),
            ("💰 导出销售数据", lambda: self._do_export(ExportService.export_sales)),
            ("🛒 导出采购数据", lambda: self._do_export(ExportService.export_purchases)),
            ("🌽 导出收获数据", lambda: self._do_export(ExportService.export_harvests)),
        ]
        
        for text, handler in actions:
            action = QAction(text, self)
            action.triggered.connect(handler)
            menu.addAction(action)
        
        menu.exec(self.sender().mapToGlobal(self.sender().rect().bottomLeft()))

    def _do_export(self, export_func):
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        filepath = export_func(self.user.team_id, desktop)
        self.statusBar().showMessage(f"✅ 导出成功: {filepath}", 5000)
        QMessageBox.information(self, "导出成功", f"文件已保存到桌面:\n{filepath}")

    def setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet(f"""
            QStatusBar {{
                background: white;
                border-top: 1px solid {COLORS['border_light']};
                color: {COLORS['text_secondary']};
                font-size: 11px;
                padding: 2px 12px;
            }}
        """)
        self.status_bar.showMessage("✅ 系统就绪")
        self.setStatusBar(self.status_bar)

    def setup_menu_bar(self):
        menu_bar = self.menuBar()
        menu_bar.setStyleSheet(f"""
            QMenuBar {{
                background: white;
                border-bottom: 1px solid {COLORS['border_light']};
                padding: 4px 12px;
                font-size: 12px;
            }}
            QMenuBar::item:selected {{
                background: {COLORS['success_light']};
                border-radius: 6px;
            }}
        """)
        
        file_menu = menu_bar.addMenu("文件")
        refresh_action = QAction("🔄 刷新当前视图 (F5)", self)
        refresh_action.triggered.connect(self.refresh_current_view)
        file_menu.addAction(refresh_action)
        
        help_menu = menu_bar.addMenu("帮助")
        about_action = QAction("ℹ️ 关于系统", self)
        about_action.triggered.connect(lambda: QMessageBox.about(self, "关于",
            "智慧农业管理系统 v2.0\n\n高效种植 · 科学管理\n\n© 2024 AgriMgmt"))
        help_menu.addAction(about_action)

    def refresh_current_view(self):
        current = self.stack.currentWidget()
        if current and hasattr(current, 'refresh'):
            current.refresh()
        elif current and hasattr(current, 'refresh_table'):
            current.refresh_table()
        elif current and hasattr(current, 'load_initial'):
            current.load_initial()
        self.status_bar.showMessage("🔄 已刷新", 2000)
