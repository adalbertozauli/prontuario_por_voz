APP_STYLE = """
QMainWindow {
    background: #aeb8c2;
}

QWidget {
    color: #101723;
    font-family: Segoe UI, Arial, sans-serif;
    font-size: 16px;
}

QLabel#titleLabel {
    font-size: 24px;
    font-weight: 700;
    color: #101723;
}

QLabel#subtitleLabel {
    font-size: 14px;
    color: #344252;
}

QLabel#sectionLabel {
    font-size: 17px;
    font-weight: 700;
}

QLabel#reviewTitle {
    font-size: 24px;
    font-weight: 700;
    color: #101723;
}

QLabel#hintLabel {
    font-size: 13px;
    color: #536170;
}

QLabel#noticeLabel {
    font-size: 13px;
    color: #5d4320;
    font-weight: 650;
}

QLabel#loadingLabel {
    color: #101723;
    font-size: 14px;
    font-weight: 700;
}

QFrame#card {
    background: #eef2f4;
    border: 1px solid #cad3dc;
    border-radius: 14px;
}

QFrame#reviewCard {
    background: #eef2f4;
    border: 1px solid #cad3dc;
    border-radius: 16px;
}

QFrame#sectionCard {
    background: #f9fbfc;
    border: 1px solid #cbd4dd;
    border-radius: 12px;
}

QLabel#blockTitle {
    color: #101723;
    font-size: 15px;
    font-weight: 750;
}

QProgressBar {
    background: #d9e0e7;
    border: 0;
    border-radius: 6px;
}

QProgressBar::chunk {
    background: #fff200;
    border-radius: 6px;
}

QPushButton {
    background: #e8edf1;
    border: 1px solid #c5ced7;
    border-radius: 12px;
    padding: 9px 12px;
    font-size: 14px;
    font-weight: 650;
    min-height: 22px;
}

QPushButton:hover {
    background: #f4f7f9;
}

QPushButton:pressed {
    background: #d9e0e7;
}

QPushButton:disabled {
    color: #7c8792;
    background: #d6dde4;
}

QPushButton#startButton {
    background: #13857c;
    border-color: #13857c;
    color: white;
}

QPushButton#startButton:hover {
    background: #0f6f68;
}

QPushButton#stopButton {
    background: #bf1d2d;
    border-color: #bf1d2d;
    color: white;
}

QPushButton#stopButton:hover {
    background: #991b1b;
}

QPushButton#generateButton {
    background: #fff200;
    border-color: #e1d600;
    color: #101723;
}

QPushButton#generateButton:hover {
    background: #f2e600;
}

QPushButton#secondaryButton {
    color: #1e2a36;
}

QPushButton#copyInlineButton {
    background: #26313d;
    border-color: #26313d;
    color: white;
}

QPushButton#copyInlineButton:hover {
    background: #1b242e;
}

QPushButton#smallCopyButton {
    padding: 5px 10px;
    min-height: 18px;
    font-size: 12px;
    border-radius: 9px;
    color: #1e2a36;
}

QTextEdit {
    background: #f9fbfc;
    border: 1px solid #c5ced7;
    border-radius: 12px;
    padding: 10px;
    font-size: 15px;
    line-height: 1.35;
    selection-background-color: #fff200;
    selection-color: #101723;
}

QTextEdit#transcriptionBox {
    font-family: Segoe UI, Arial, sans-serif;
    font-size: 14px;
}

QTextEdit#finalBox {
    font-family: Consolas, Courier New, monospace;
    font-size: 15px;
    line-height: 1.45;
}

QTextEdit#reviewEditor {
    font-family: Consolas, Courier New, monospace;
    font-size: 16px;
    line-height: 1.5;
    padding: 16px;
}

QTextEdit#sectionEditor {
    font-family: Consolas, Courier New, monospace;
    font-size: 14px;
    line-height: 1.4;
    padding: 8px;
}

QScrollArea#sectionsScroll {
    background: transparent;
    border: 0;
}

QScrollArea#sectionsScroll > QWidget > QWidget {
    background: transparent;
}

QSplitter::handle {
    background: #aeb8c2;
}

QSplitter::handle:horizontal {
    width: 8px;
}

QSplitter::handle:vertical {
    height: 8px;
}

QStatusBar {
    background: #26313d;
    color: #eef2f4;
    font-size: 14px;
}
"""
