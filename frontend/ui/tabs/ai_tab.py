from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit, QMessageBox
)

import api
from api import ApiError


class AiTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.addWidget(QLabel("<b>Diagnoza & Predictie Mentenanta</b>"))

        form = QHBoxLayout()
        self.vid_ai = QLineEdit()
        self.vid_ai.setPlaceholderText("ID Vehicul")
        btn = QPushButton("Ruleaza Diagnoza AI")
        btn.setStyleSheet("background-color: #68217a; color: white; font-weight: bold;")
        btn.clicked.connect(self.ruleaza_ai)

        form.addWidget(self.vid_ai)
        form.addWidget(btn)
        layout.addLayout(form)

        self.rezultat_box = QTextEdit()
        self.rezultat_box.setReadOnly(True)
        layout.addWidget(self.rezultat_box)

        self.setLayout(layout)

    def ruleaza_ai(self):
        try:
            vid = int(self.vid_ai.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Eroare", "ID vehicul invalid")
            return

        try:
            data = api.post(f"/diagnoza/{vid}")
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return

        rec = data["recomandare"]
        self.rezultat_box.setText(
            f"RECOMANDARE\n"
            f"Categorie recomandata: {rec['categorie']}\n"
            f"Scor risc: {rec['scor_risc']:.2f}\n"
            f"Algoritm: {rec['algoritm']}\n"
            f"Data generare: {rec['data_generare']}\n"
        )
