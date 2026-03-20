import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QLabel
)

class ContactsApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Контакты")
        self.resize(600, 400)

        self.conn = sqlite3.connect("contacts.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT
        )
        """)
        self.conn.commit()

        self.layout = QVBoxLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Имя")
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Телефон")
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")

        self.layout.addWidget(self.name_input)
        self.layout.addWidget(self.phone_input)
        self.layout.addWidget(self.email_input)

        btn_layout = QHBoxLayout()

        self.add_btn = QPushButton("Добавить")
        self.edit_btn = QPushButton("Изменить")
        self.delete_btn = QPushButton("Удалить")

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)

        self.layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Имя", "Телефон", "Email"])
        self.layout.addWidget(self.table)

        self.count_label = QLabel("Контактов: 0")
        self.layout.addWidget(self.count_label)

        self.setLayout(self.layout)

        self.add_btn.clicked.connect(self.add_contact)
        self.edit_btn.clicked.connect(self.edit_contact)
        self.delete_btn.clicked.connect(self.delete_contact)
        self.table.cellClicked.connect(self.load_selected)

        self.load_contacts()

    def load_contacts(self):
        self.cursor.execute("SELECT * FROM contacts")
        data = self.cursor.fetchall()

        self.table.setRowCount(len(data))
        for row_index, row_data in enumerate(data):
            for col_index, col_data in enumerate(row_data):
                self.table.setItem(row_index, col_index, QTableWidgetItem(str(col_data)))

        self.count_label.setText(f"Контактов: {len(data)}")

    def add_contact(self):
        name = self.name_input.text()
        phone = self.phone_input.text()
        email = self.email_input.text()

        if not name:
            return

        self.cursor.execute(
            "INSERT INTO contacts (name, phone, email) VALUES (?, ?, ?)",
            (name, phone, email)
        )
        self.conn.commit()
        self.load_contacts()
        self.clear_inputs()

    def edit_contact(self):
        selected = self.table.currentRow()
        if selected == -1:
            return

        id_item = self.table.item(selected, 0)
        contact_id = id_item.text()

        name = self.name_input.text()
        phone = self.phone_input.text()
        email = self.email_input.text()

        self.cursor.execute(
            "UPDATE contacts SET name=?, phone=?, email=? WHERE id=?",
            (name, phone, email, contact_id)
        )
        self.conn.commit()
        self.load_contacts()

    def delete_contact(self):
        selected = self.table.currentRow()
        if selected == -1:
            return

        reply = QMessageBox.question(
            self, "Удаление", "Удалить контакт?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            contact_id = self.table.item(selected, 0).text()
            self.cursor.execute("DELETE FROM contacts WHERE id=?", (contact_id,))
            self.conn.commit()
            self.load_contacts()
            self.clear_inputs()

    def load_selected(self):
        row = self.table.currentRow()
        self.name_input.setText(self.table.item(row, 1).text())
        self.phone_input.setText(self.table.item(row, 2).text())
        self.email_input.setText(self.table.item(row, 3).text())

    def clear_inputs(self):
        self.name_input.clear()
        self.phone_input.clear()
        self.email_input.clear()

app = QApplication(sys.argv)
window = ContactsApp()
window.show()
sys.exit(app.exec())