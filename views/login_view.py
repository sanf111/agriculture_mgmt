from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QFrame, QMessageBox,
                             QGraphicsDropShadowEffect, QDialog, QComboBox,
                             QCheckBox)
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QFont, QColor
from services.auth_service import AuthService
from models import Identity, UserRole
from utils.style import COLORS, FONTS

class LoginView(QWidget):
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.setWindowTitle("智慧农业管理系统 - 登录")
        self.setFixedSize(920, 600)
        self.setStyleSheet(f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #e8f5e9, stop:0.5 #f0f7f0, stop:1 #dcedc8);")
        self.settings = QSettings("AgriMgmt", "Login")
        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        card = QFrame(self)
        card.setFixedSize(760, 480)
        card.move(80, 60)
        card.setStyleSheet("QFrame { background-color: #ffffff; border-radius: 24px; }")
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setOffset(0, 12)
        shadow.setColor(QColor(0, 0, 0, 35))
        card.setGraphicsEffect(shadow)

        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(0)

        # 左侧品牌区
        left = QFrame()
        left.setFixedWidth(300)
        left.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 {COLORS['primary_light']}, stop:0.6 {COLORS['primary']}, stop:1 {COLORS['primary_dark']});
                border-top-left-radius: 24px;
                border-bottom-left-radius: 24px;
            }}
        """)
        l_layout = QVBoxLayout(left)
        l_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l_layout.setSpacing(18)

        icon = QLabel("🌾")
        icon.setFont(QFont(FONTS['icon_family'], 56))
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("color: #ffd54f; background: transparent;")
        l_layout.addWidget(icon)

        title = QLabel("智慧农业")
        title.setFont(QFont(FONTS['family'], 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #ffffff; background: transparent;")
        l_layout.addWidget(title)

        sub = QLabel("高效种植 · 科学管理\n数据驱动决策")
        sub.setFont(QFont(FONTS['family'], 12))
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setStyleSheet("color: #a5d6a7; background: transparent;")
        sub.setWordWrap(True)
        l_layout.addWidget(sub)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setFixedWidth(180)
        divider.setStyleSheet("background: rgba(255,255,255,0.2); border: none;")
        l_layout.addWidget(divider)

        features = ["📊 数据可视化", "🌱 作物周期管理", "📦 智能库存预警"]
        for feat in features:
            fl = QLabel(feat)
            fl.setFont(QFont(FONTS['family'], 11))
            fl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            fl.setStyleSheet("color: #c8e6c9; background: transparent;")
            l_layout.addWidget(fl)

        card_layout.addWidget(left)

        # 右侧表单区
        right = QFrame()
        r_layout = QVBoxLayout(right)
        r_layout.setContentsMargins(50, 40, 50, 40)
        r_layout.setSpacing(14)

        welcome = QLabel("👋 欢迎回来")
        welcome.setFont(QFont(FONTS['family'], 24, QFont.Weight.Bold))
        welcome.setStyleSheet(f"color: {COLORS['text_primary']};")
        r_layout.addWidget(welcome)

        desc = QLabel("登录您的账号以继续使用系统")
        desc.setFont(QFont(FONTS['family'], 12))
        desc.setStyleSheet(f"color: {COLORS['text_secondary']};")
        r_layout.addWidget(desc)

        r_layout.addSpacing(8)

        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("👤  请输入用户名")
        self.username_edit.setMinimumHeight(46)
        self.username_edit.setStyleSheet(f"""
            QLineEdit {{
                border: 1.5px solid {COLORS['border']};
                border-radius: 10px;
                padding: 10px 16px;
                background: {COLORS['neutral_light']};
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border-color: {COLORS['primary_light']};
                background: #f9fdf9;
            }}
        """)
        r_layout.addWidget(self.username_edit)

        pwd_container = QFrame()
        pwd_container.setStyleSheet("QFrame { background: transparent; border: none; }")
        pwd_layout = QHBoxLayout(pwd_container)
        pwd_layout.setContentsMargins(0, 0, 0, 0)
        pwd_layout.setSpacing(0)

        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("🔒  请输入密码")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setMinimumHeight(46)
        self.password_edit.setStyleSheet(f"""
            QLineEdit {{
                border: 1.5px solid {COLORS['border']};
                border-top-right-radius: 0;
                border-bottom-right-radius: 0;
                border-top-left-radius: 10px;
                border-bottom-left-radius: 10px;
                padding: 10px 16px;
                background: {COLORS['neutral_light']};
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border-color: {COLORS['primary_light']};
                background: #f9fdf9;
            }}
        """)

        self.toggle_pwd = QPushButton("👁")
        self.toggle_pwd.setFixedSize(48, 46)
        self.toggle_pwd.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_pwd.setStyleSheet(f"""
            QPushButton {{
                border: 1.5px solid {COLORS['border']};
                border-left: none;
                border-top-right-radius: 10px;
                border-bottom-right-radius: 10px;
                background: {COLORS['neutral_light']};
                font-size: 16px;
            }}
            QPushButton:hover {{
                background: {COLORS['success_light']};
            }}
        """)
        self.toggle_pwd.clicked.connect(self.toggle_password)
        pwd_layout.addWidget(self.password_edit)
        pwd_layout.addWidget(self.toggle_pwd)
        r_layout.addWidget(pwd_container)

        extra_layout = QHBoxLayout()
        self.remember_cb = QCheckBox("记住用户名")
        self.remember_cb.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        extra_layout.addWidget(self.remember_cb)
        extra_layout.addStretch()
        forgot = QPushButton("忘记密码？")
        forgot.setCursor(Qt.CursorShape.PointingHandCursor)
        forgot.setStyleSheet(f"""
            QPushButton {{ 
                background: transparent; 
                border: none; 
                color: {COLORS['primary_light']}; 
                font-size: 12px;
                text-decoration: underline;
            }}
            QPushButton:hover {{ color: {COLORS['accent']}; }}
        """)
        forgot.clicked.connect(self.forgot_password)
        extra_layout.addWidget(forgot)
        r_layout.addLayout(extra_layout)

        r_layout.addSpacing(4)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.login_btn = QPushButton("登  录")
        self.login_btn.setMinimumHeight(46)
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {COLORS['primary_light']}, stop:1 {COLORS['primary']});
                color: white;
                border-radius: 10px;
                font-weight: bold;
                font-size: 15px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #3b8c40, stop:1 {COLORS['primary_light']});
            }}
            QPushButton:pressed {{
                background: {COLORS['primary_dark']};
            }}
        """)

        self.register_btn = QPushButton("注  册")
        self.register_btn.setMinimumHeight(46)
        self.register_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.register_btn.setStyleSheet(f"""
            QPushButton {{
                background: white;
                color: {COLORS['primary_light']};
                border: 2px solid {COLORS['primary_light']};
                border-radius: 10px;
                font-weight: bold;
                font-size: 15px;
            }}
            QPushButton:hover {{
                background: {COLORS['success_light']};
            }}
        """)

        btn_layout.addWidget(self.login_btn, 2)
        btn_layout.addWidget(self.register_btn, 1)
        r_layout.addLayout(btn_layout)

        r_layout.addStretch()

        version = QLabel("v2.0 · 高效种植 · 科学管理")
        version.setFont(QFont(FONTS['family'], 9))
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet(f"color: {COLORS['text_light']};")
        r_layout.addWidget(version)

        card_layout.addWidget(right)

        self.login_btn.clicked.connect(self.handle_login)
        self.register_btn.clicked.connect(self.handle_register)
        self.password_edit.returnPressed.connect(self.handle_login)
        self.username_edit.returnPressed.connect(lambda: self.password_edit.setFocus())

    def load_settings(self):
        saved = self.settings.value("username", "")
        if saved:
            self.username_edit.setText(saved)
            self.remember_cb.setChecked(True)

    def save_settings(self):
        if self.remember_cb.isChecked():
            self.settings.setValue("username", self.username_edit.text().strip())
        else:
            self.settings.remove("username")

    def toggle_password(self):
        if self.password_edit.echoMode() == QLineEdit.EchoMode.Password:
            self.password_edit.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_pwd.setText("🙈")
        else:
            self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_pwd.setText("👁")

    def handle_login(self):
        username = self.username_edit.text().strip()
        pwd = self.password_edit.text().strip()
        if not username or not pwd:
            QMessageBox.warning(self, "提示", "请输入用户名和密码")
            return
        user, msg = AuthService.login(username, pwd)
        if user:
            self.save_settings()
            self.on_login_success(user)
        else:
            QMessageBox.warning(self, "登录失败", msg)

    def handle_register(self):
        username = self.username_edit.text().strip()
        pwd = self.password_edit.text().strip()
        if not username or not pwd:
            QMessageBox.warning(self, "提示", "请输入用户名和密码")
            return
        if len(pwd) < 4:
            QMessageBox.warning(self, "提示", "密码长度至少4位")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("选择身份")
        dialog.setFixedSize(340, 180)
        dialog.setStyleSheet(f"""
            QDialog {{ background: white; border-radius: 14px; }}
            QLabel {{ color: {COLORS['text_primary']}; font-size: 13px; }}
            QComboBox {{
                border: 1.5px solid {COLORS['border']};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
            }}
            QPushButton {{
                border-radius: 8px;
                padding: 8px 20px;
                font-size: 13px;
            }}
        """)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(24, 20, 24, 20)
        combo = QComboBox()
        combo.addItems([item.value for item in Identity])
        layout.addWidget(QLabel("请选择您的身份类型:"))
        layout.addWidget(combo)
        layout.addSpacing(8)

        btn_box = QHBoxLayout()
        ok_btn = QPushButton("确定")
        ok_btn.setStyleSheet(f"background: {COLORS['primary_light']}; color: white; font-weight: bold;")
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(f"background: white; color: {COLORS['text_secondary']}; border: 1px solid {COLORS['border']};")
        btn_box.addWidget(ok_btn)
        btn_box.addWidget(cancel_btn)
        layout.addLayout(btn_box)

        def on_ok():
            identity = Identity(combo.currentText())
            role = UserRole.ADMIN if identity != Identity.COMPANY_STAFF else UserRole.VIEWER
            ok, msg = AuthService.register(username, pwd, identity, role)
            if ok:
                QMessageBox.information(self, "注册成功", msg)
                dialog.accept()
            else:
                QMessageBox.warning(self, "注册失败", msg)

        ok_btn.clicked.connect(on_ok)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def forgot_password(self):
        username = self.username_edit.text().strip()
        if not username:
            QMessageBox.warning(self, "提示", "请先输入用户名")
            return
        ok, pwd = AuthService.reset_password(username)
        if ok:
            QMessageBox.information(self, "临时密码", f"您的新密码为:\n\n{pwd}\n\n请登录后及时修改密码")
        else:
            QMessageBox.warning(self, "错误", pwd)