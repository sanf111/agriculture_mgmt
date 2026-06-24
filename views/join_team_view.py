from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit,
                             QPushButton, QMessageBox, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from services.team_service import TeamService
from utils.style import COLORS, FONTS, BTN_PRIMARY, INPUT_STYLE

class JoinTeamView(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setStyleSheet(f"background: {COLORS['bg_main']};")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        card = QFrame()
        card.setFixedSize(460, 320)
        card.setStyleSheet(f"""
            QFrame {{
                background: white;
                border-radius: 20px;
                border: 1px solid {COLORS['border_light']};
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.setSpacing(18)
        card_layout.setContentsMargins(40, 30, 40, 30)

        emoji = QLabel("🏢")
        emoji.setFont(QFont(FONTS['icon_family'], 48))
        emoji.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(emoji)

        title = QLabel("加入团队")
        title.setFont(QFont(FONTS['family'], 22, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {COLORS['text_primary']};")
        card_layout.addWidget(title)

        hint = QLabel("请输入管理员提供的邀请码以加入团队")
        hint.setWordWrap(True)
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setFont(QFont(FONTS['family'], 12))
        hint.setStyleSheet(f"color: {COLORS['text_secondary']};")
        card_layout.addWidget(hint)

        self.code_edit = QLineEdit()
        self.code_edit.setPlaceholderText("请输入8位邀请码")
        self.code_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.code_edit.setMaxLength(8)
        self.code_edit.setFixedWidth(260)
        self.code_edit.setStyleSheet(INPUT_STYLE + """
            QLineEdit {
                font-size: 18px;
                letter-spacing: 6px;
                text-transform: uppercase;
            }
        """)
        card_layout.addWidget(self.code_edit, alignment=Qt.AlignmentFlag.AlignCenter)

        join_btn = QPushButton("加入团队")
        join_btn.setFixedWidth(200)
        join_btn.setStyleSheet(BTN_PRIMARY + "QPushButton { font-size: 15px; padding: 12px; }")
        join_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        join_btn.clicked.connect(self.join)
        card_layout.addWidget(join_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)

    def join(self):
        code = self.code_edit.text().strip().upper()
        if not code:
            QMessageBox.warning(self, "提示", "请输入邀请码")
            return
        if len(code) != 8:
            QMessageBox.warning(self, "提示", "邀请码应为8位字符")
            return
        ok, msg = TeamService.join_team_with_code(self.user.id, code)
        if ok:
            QMessageBox.information(self, "成功", "✅ 已成功加入团队！\n\n请重新登录以加载团队数据。")
        else:
            QMessageBox.warning(self, "加入失败", msg)
