from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QFrame)
from PyQt6.QtGui import QFont, QBrush, QColor
from PyQt6.QtCore import Qt
from services.team_service import TeamService
from utils.style import COLORS, FONTS, BTN_PRIMARY, BTN_OUTLINE

class TeamView(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.team = TeamService.get_team(user.team_id)
        self.setStyleSheet(f"background: {COLORS['bg_main']};")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(16)

        # 团队标题
        title_frame = QFrame()
        title_frame.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['primary_light']}, stop:1 {COLORS['primary']});
                border-radius: 14px;
            }}
        """)
        title_layout = QHBoxLayout(title_frame)
        title_layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel(f"👥  {self.team.name}")
        title.setFont(QFont(FONTS['family'], 20, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addWidget(title_frame)

        # 邀请码区域
        code_frame = QFrame()
        code_frame.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-radius: 12px;
                border: 1px solid {COLORS['border_light']};
            }}
        """)
        code_layout = QHBoxLayout(code_frame)
        code_layout.setContentsMargins(20, 16, 20, 16)

        code_info = QVBoxLayout()
        code_label = QLabel("📨  团队邀请码")
        code_label.setFont(QFont(FONTS['family'], 12))
        code_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        code_info.addWidget(code_label)

        self.invite_label = QLabel(self.team.invite_code)
        self.invite_label.setFont(QFont("Courier New", 28, QFont.Weight.Bold))
        self.invite_label.setStyleSheet(f"""
            QLabel {{
                color: {COLORS['primary_light']};
                background: {COLORS['success_light']};
                border-radius: 8px;
                padding: 8px 20px;
            }}
        """)

        code_layout.addLayout(code_info)
        code_layout.addWidget(self.invite_label)
        code_layout.addStretch()

        reset_btn = QPushButton("🔄 重置邀请码")
        reset_btn.setStyleSheet(BTN_OUTLINE)
        reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        reset_btn.clicked.connect(self.reset_invite)
        code_layout.addWidget(reset_btn)
        layout.addWidget(code_frame)

        # 成员表格
        member_frame = QFrame()
        member_frame.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-radius: 12px;
                border: 1px solid {COLORS['border_light']};
            }}
        """)
        mv = QVBoxLayout(member_frame)
        mv.setContentsMargins(20, 16, 20, 16)

        member_title = QLabel("👤  团队成员")
        member_title.setFont(QFont(FONTS['family'], 16, QFont.Weight.Bold))
        member_title.setStyleSheet(f"color: {COLORS['text_primary']};")
        mv.addWidget(member_title)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["用户名", "身份", "角色", "状态"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background: white;
                border: 1px solid {COLORS['border_light']};
                border-radius: 8px;
                gridline-color: {COLORS['border_light']};
            }}
            QTableWidget::item {{ padding: 8px 12px; }}
            QHeaderView::section {{
                background: {COLORS['neutral_light']};
                color: {COLORS['text_secondary']};
                font-weight: bold;
                padding: 8px;
                border: none;
                border-bottom: 2px solid {COLORS['border']};
            }}
        """)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        mv.addWidget(self.table)
        layout.addWidget(member_frame, 1)

        self.load_members()

    def load_members(self):
        members = TeamService.get_team_members(self.user.team_id)
        self.table.setRowCount(len(members))
        for i, m in enumerate(members):
            self.table.setItem(i, 0, QTableWidgetItem(m.username))
            self.table.setItem(i, 1, QTableWidgetItem(m.identity.value if m.identity else ""))
            self.table.setItem(i, 2, QTableWidgetItem(m.role.value if m.role else ""))
            status_item = QTableWidgetItem("🟢 在线" if m.id == self.user.id else "⚫ 离线")
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, status_item)

    def reset_invite(self):
        reply = QMessageBox.question(self, "确认重置",
            "重置邀请码后，旧邀请码将立即失效。\n\n确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            new_code = TeamService.generate_new_invite_code(self.user.team_id)
            QMessageBox.information(self, "成功", f"新邀请码已生成:\n\n{new_code}")
            self.invite_label.setText(new_code)
