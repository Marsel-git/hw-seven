import sys
import sqlite3
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLineEdit, QPushButton, QListWidget, QListWidgetItem
from PyQt6.QtCore import Qt

class App(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Список задач")
        self.resize(400, 400)

        self.conn = sqlite3.connect("tasks.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, is_done INTEGER DEFAULT 0)")
        self.conn.commit()

        self.layout = QVBoxLayout()

        self.input = QLineEdit()
        self.input.setPlaceholderText("Введите задачу")

        self.add_btn = QPushButton("Добавить")
        self.delete_btn = QPushButton("Удалить выбранную")

        self.list_widget = QListWidget()

        self.layout.addWidget(self.input)
        self.layout.addWidget(self.add_btn)
        self.layout.addWidget(self.delete_btn)
        self.layout.addWidget(self.list_widget)

        self.setLayout(self.layout)

        self.add_btn.clicked.connect(self.add_task)
        self.delete_btn.clicked.connect(self.delete_task)
        self.list_widget.itemChanged.connect(self.update_task)

        self.load_tasks()

    def load_tasks(self):
        self.list_widget.clear()
        self.cursor.execute("SELECT * FROM tasks")
        for task in self.cursor.fetchall():
            item = QListWidgetItem(task[1])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if task[2] == 1 else Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, task[0])
            self.list_widget.addItem(item)

    def add_task(self):
        title = self.input.text()
        if title:
            self.cursor.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
            self.conn.commit()
            self.input.clear()
            self.load_tasks()

    def delete_task(self):
        item = self.list_widget.currentItem()
        if item:
            task_id = item.data(Qt.ItemDataRole.UserRole)
            self.cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
            self.conn.commit()
            self.load_tasks()

    def update_task(self, item):
        task_id = item.data(Qt.ItemDataRole.UserRole)
        is_done = 1 if item.checkState() == Qt.CheckState.Checked else 0
        self.cursor.execute("UPDATE tasks SET is_done=? WHERE id=?", (is_done, task_id))
        self.conn.commit()

app = QApplication(sys.argv)
window = App()
window.show()
sys.exit(app.exec())