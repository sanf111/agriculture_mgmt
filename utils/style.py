# 全局色彩系统
COLORS = {
    "primary": "#1a5632",
    "primary_light": "#2e7d32",
    "primary_dark": "#0d3320",
    "accent": "#4caf50",
    "bg_main": "#f0f4f0",
    "bg_card": "#ffffff",
    "bg_sidebar": "#0f2218",
    "bg_sidebar_hover": "#1a3528",
    "text_primary": "#1e293b",
    "text_secondary": "#64748b",
    "text_light": "#94a3b8",
    "text_white": "#e8f5e9",
    "border": "#dce2ea",
    "border_light": "#e8ecf1",
    "danger": "#d32f2f",
    "danger_light": "#ffebee",
    "warning": "#ed6c02",
    "warning_light": "#fff3e0",
    "info": "#1565c0",
    "info_light": "#e3f2fd",
    "success": "#2e7d32",
    "success_light": "#e8f5e9",
    "neutral_light": "#f8fafc",
}

# 全局字体
FONTS = {
    "family": "Microsoft YaHei",
    "icon_family": "Segoe UI",
}

# 卡片的统一样式
CARD_STYLE = f"""
    QFrame#card {{
        background: {COLORS['bg_card']};
        border-radius: 12px;
        border: 1px solid {COLORS['border_light']};
    }}
"""

# 主按钮样式
BTN_PRIMARY = f"""
    QPushButton {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {COLORS['primary_light']}, stop:1 {COLORS['primary']});
        color: white;
        border: none;
        border-radius: 8px;
        padding: 9px 20px;
        font-weight: bold;
        font-size: 13px;
    }}
    QPushButton:hover {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3b8c40, stop:1 {COLORS['primary_light']});
    }}
    QPushButton:pressed {{
        background: {COLORS['primary_dark']};
    }}
"""

BTN_OUTLINE = f"""
    QPushButton {{
        background: white;
        color: {COLORS['primary_light']};
        border: 1.5px solid {COLORS['primary_light']};
        border-radius: 8px;
        padding: 8px 18px;
        font-size: 13px;
    }}
    QPushButton:hover {{
        background: {COLORS['success_light']};
    }}
"""

BTN_DANGER = f"""
    QPushButton {{
        background: white;
        color: {COLORS['danger']};
        border: 1.5px solid {COLORS['danger']};
        border-radius: 8px;
        padding: 8px 18px;
        font-size: 13px;
    }}
    QPushButton:hover {{
        background: {COLORS['danger_light']};
    }}
"""

# 表格样式
TABLE_STYLE = f"""
    QTableWidget {{
        background: {COLORS['bg_card']};
        border: 1px solid {COLORS['border']};
        border-radius: 12px;
        gridline-color: {COLORS['border_light']};
        font-size: 13px;
    }}
    QTableWidget::item {{
        padding: 8px 12px;
    }}
    QTableWidget::item:selected {{
        background: rgba(46,125,50,0.12);
        color: {COLORS['text_primary']};
    }}
    QHeaderView::section {{
        background: {COLORS['neutral_light']};
        color: {COLORS['text_secondary']};
        font-weight: bold;
        font-size: 12px;
        padding: 10px 8px;
        border: none;
        border-bottom: 2px solid {COLORS['border']};
    }}
    QTableWidget::item:alternate {{
        background: #fafbfc;
    }}
"""

# 输入框样式
INPUT_STYLE = f"""
    QLineEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {{
        border: 1.5px solid {COLORS['border']};
        border-radius: 8px;
        padding: 9px 14px;
        background: {COLORS['bg_card']};
        font-size: 13px;
        color: {COLORS['text_primary']};
    }}
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus {{
        border-color: {COLORS['primary_light']};
        background: #f9fdf9;
    }}
    QComboBox::drop-down {{
        border: none;
        padding-right: 8px;
    }}
    QComboBox QAbstractItemView {{
        background: white;
        border: 1px solid {COLORS['border']};
        border-radius: 8px;
        selection-background-color: {COLORS['success_light']};
        padding: 4px;
    }}
"""

TABLE_STYLE_CLEAN = f"""
    QTableWidget {{
        background: {COLORS['bg_card']};
        border: 1px solid {COLORS['border']};
        border-radius: 10px;
        gridline-color: {COLORS['border_light']};
        font-size: 12px;
        selection-background-color: rgba(46,125,50,0.1);
    }}
    QTableWidget::item {{
        padding: 6px 10px;
    }}
    QTableWidget::item:selected {{
        background: rgba(46,125,50,0.1);
        color: {COLORS['text_primary']};
    }}
    QHeaderView::section {{
        background: {COLORS['neutral_light']};
        color: {COLORS['text_secondary']};
        font-weight: bold;
        font-size: 11px;
        padding: 8px 6px;
        border: none;
        border-bottom: 2px solid {COLORS['border']};
    }}
"""

# 操作栏样式
ACTION_BAR_STYLE = f"""
    QFrame#actionBar {{
        background: {COLORS['bg_card']};
        border-radius: 12px;
        border: 1px solid {COLORS['border_light']};
    }}
"""

def make_card_style(bg="#ffffff", border_color="#e8ecf1"):
    return f"""
        QFrame {{
            background: {bg};
            border-radius: 12px;
            border: 1px solid {border_color};
        }}
    """
