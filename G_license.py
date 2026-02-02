# %%
import sys
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QProgressBar
from PyQt6.QtCore import QTimer, Qt, QPoint

class GFinalMonitor(QWidget):
    def __init__(self):
        super().__init__()
        # --- 設定値 ---
        self.total_questions = 145     # 設問数
        self.total_minutes = 100       # 試験時間（分）
        self.total_seconds = self.total_minutes * 60
        self.seconds_per_question = self.total_seconds / self.total_questions
        self.elapsed_seconds = 0
        self.is_running = False
        
        self.initUI()
        self.oldPos = self.pos()

    def initUI(self):
        # ウィンドウ設定：最前面、枠なし、背景透過
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(260, 190)

        layout = QVBoxLayout()
        # メインコンテナ（ここが背景になります）
        self.container = QLabel(self)
        self.container.setStyleSheet("""
            background-color: rgba(255, 255, 255, 230); 
            border: 2px solid #999999;
            border-radius: 15px;
        """)
        
        inner_layout = QVBoxLayout(self.container)
        inner_layout.setContentsMargins(15, 15, 15, 15)
        inner_layout.setSpacing(8)

        # 経過時間ラベル
        self.time_label = QLabel("00:00", self)
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setStyleSheet("""
            font-size: 34px; 
            font-weight: bold; 
            color: #222222; 
            background: transparent;
        """)
        inner_layout.addWidget(self.time_label)

        # 目標問題番号ラベル
        self.target_label = QLabel("待機中...", self)
        self.target_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.target_label.setStyleSheet("""
            font-size: 18px; 
            font-weight: bold; 
            color: #1976D2; 
            background: transparent;
        """)
        inner_layout.addWidget(self.target_label)

        # 物理進捗バー
        self.pbar = QProgressBar(self)
        self.pbar.setMaximum(self.total_seconds)
        self.pbar.setValue(0)
        self.pbar.setTextVisible(False)
        self.pbar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #bbb;
                border-radius: 5px;
                background-color: #eee;
                height: 12px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 5px;
            }
        """)
        inner_layout.addWidget(self.pbar)

        # スタート/ストップボタン
        self.start_btn = QPushButton("START", self)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.clicked.connect(self.toggle_timer)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                padding: 10px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #1976D2; }
        """)
        inner_layout.addWidget(self.start_btn)

        layout.addWidget(self.container)
        self.setLayout(layout)

        # タイマーの初期化
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_display)

    def toggle_timer(self):
        """タイマーの開始・停止を切り替える"""
        if not self.is_running:
            self.is_running = True
            self.timer.start(1000)
            self.start_btn.setText("STOP / PAUSE")
            self.start_btn.setStyleSheet("background-color: #f44336; color: white; border-radius: 10px; padding: 10px; font-weight: bold;")
        else:
            self.is_running = False
            self.timer.stop()
            self.start_btn.setText("RESUME")
            self.start_btn.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 10px; padding: 10px; font-weight: bold;")

    def update_display(self):
        """1秒ごとに実行される更新処理"""
        self.elapsed_seconds += 1
        m, s = divmod(self.elapsed_seconds, 60)
        self.time_label.setText(f"{m:02d}:{s:02d}")
        
        # バーの更新
        self.pbar.setValue(self.elapsed_seconds)
        
        # 残り時間に応じたカラーアラート（背景色の変更）
        remaining_seconds = self.total_seconds - self.elapsed_seconds
        
        if remaining_seconds <= 300: # 残り5分：薄い赤
            bg_style = "background-color: rgba(255, 200, 200, 240); border: 2px solid #FF0000;"
        elif remaining_seconds <= 900: # 残り15分：薄い黄
            bg_style = "background-color: rgba(255, 255, 200, 240); border: 2px solid #FFD700;"
        else: # 通常時：白
            bg_style = "background-color: rgba(255, 255, 255, 230); border: 2px solid #999999;"
        
        self.container.setStyleSheet(bg_style + "border-radius: 15px;")

        # 目標番号の計算（小数点表示で細かなペースを把握）
        target_q = self.elapsed_seconds / self.seconds_per_question
        if self.elapsed_seconds <= self.total_seconds:
            self.target_label.setText(f"目標: 第 {target_q:.1f} 問")
        else:
            self.target_label.setText("試験終了！")
            self.timer.stop()

    # ドラッグ移動を可能にするためのイベント定義
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            delta = QPoint(event.globalPosition().toPoint() - self.oldPos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPosition().toPoint()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = GFinalMonitor()
    ex.show()
    sys.exit(app.exec())


