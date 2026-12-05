import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel,
    QRadioButton, QButtonGroup, QPushButton, QMessageBox,
)

# 題目資料：(題目, [A, B, C, D], 正確答案索引 0~3)
QUESTIONS = [
    ("Python 串列的第一個元素索引是多少？", ["1", "0", "2", "-1"], 1),
    ("下列哪一個函式可用來在螢幕上輸出文字？", ["echo()", "printf()", "print()", "console.log()"], 2),
    ("len('Python') 的結果是多少？", ["5", "6", "7", "4"], 1),
    ("下列哪一種資料型態是不可變的 (immutable)？", ["list", "dict", "set", "tuple"], 3),
    ("答對這題的機率是幾%？", ["50%", "0%", "25%", "100%"], 1),
]
POINTS_PER_QUESTION = 20
LABELS = ["A", "B", "C", "D"]


class QuizApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Python 選擇題測驗")
        self.resize(480, 320)

        self.current = 0
        self.correct_count = 0

        layout = QVBoxLayout(self)

        # 題目區
        self.progress_label = QLabel()
        self.question_label = QLabel()
        self.question_label.setWordWrap(True)
        layout.addWidget(self.progress_label)
        layout.addWidget(self.question_label)

        # 選項區
        self.group = QButtonGroup(self)
        self.options = []
        for i in range(4):
            rb = QRadioButton()
            self.group.addButton(rb, i)
            self.options.append(rb)
            layout.addWidget(rb)

        # 結果區（測驗完成後才顯示）
        self.result_label = QLabel()
        layout.addWidget(self.result_label)

        # 按鈕區
        self.next_btn = QPushButton("下一題")
        self.next_btn.clicked.connect(self.next_question)
        self.restart_btn = QPushButton("重新開始")
        self.restart_btn.clicked.connect(self.restart)
        layout.addWidget(self.next_btn)
        layout.addWidget(self.restart_btn)

        self.restart()

    # 顯示目前題目
    def show_question(self):
        question, choices, _ = QUESTIONS[self.current]
        self.progress_label.setText(f"第 {self.current + 1} 題 / 共 {len(QUESTIONS)} 題")
        self.question_label.setText(question)

        # 清除上一題的選擇（需暫時關閉互斥才能取消全部勾選）
        self.group.setExclusive(False)
        for i, rb in enumerate(self.options):
            rb.setChecked(False)
            rb.setText(f"{LABELS[i]}. {choices[i]}")
        self.group.setExclusive(True)

        # 最後一題按鈕改為「完成」
        is_last = self.current == len(QUESTIONS) - 1
        self.next_btn.setText("完成" if is_last else "下一題")

    def next_question(self):
        selected = self.group.checkedId()
        if selected == -1:
            QMessageBox.warning(self, "提示", "請先選擇一個答案才能進入下一題！")
            return

        if selected == QUESTIONS[self.current][2]:
            self.correct_count += 1

        self.current += 1
        if self.current < len(QUESTIONS):
            self.show_question()
        else:
            self.show_result()

    def show_result(self):
        # 隱藏題目與選項，顯示成績
        self.progress_label.hide()
        self.question_label.setText("測驗完成！")
        for rb in self.options:
            rb.hide()
        self.next_btn.hide()

        total = len(QUESTIONS)
        score = self.correct_count * POINTS_PER_QUESTION
        wrong = total - self.correct_count
        self.result_label.setText(
            f"總分：{score} / {total * POINTS_PER_QUESTION}\n"
            f"答對題數：{self.correct_count}\n"
            f"答錯題數：{wrong}"
        )
        self.result_label.show()

    def restart(self):
        self.current = 0
        self.correct_count = 0

        self.result_label.hide()
        self.progress_label.show()
        for rb in self.options:
            rb.show()
        self.next_btn.show()

        self.show_question()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QuizApp()
    window.show()
    sys.exit(app.exec())