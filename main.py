import sys
from PyQt6.QtWidgets import QApplication
from database import init_db
from views.login_view import LoginView
from views.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet("""
        QWidget {
            color: #1f2937;
            font-family: "Microsoft YaHei";
        }
        QLabel {
            color: #1f2937;
        }
        QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox, QTextEdit, QPlainTextEdit {
            color: #1f2937;
            background-color: #ffffff;
        }
        QComboBox QAbstractItemView {
            color: #1f2937;
            background-color: #ffffff;
        }
        QPushButton {
            color: #1f2937;
        }
    """)
    app.setOrganizationName("AgriMgmt")
    app.setApplicationName("AgricultureManagement")

    # 加载全局样式（如果有）
    # try:
    #     with open("style.qss", "r", encoding="utf-8") as f:
    #         app.setStyleSheet(f.read())
    # except FileNotFoundError:
    #     pass

    init_db()
    login = None
    main_win = None

    def on_login(user):
        nonlocal main_win
        main_win = MainWindow(user)
        main_win.show()
        login.close()

    login = LoginView(on_login)
    login.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()