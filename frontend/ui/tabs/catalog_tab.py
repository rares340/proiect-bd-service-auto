from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu


class CatalogTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Lucrarile din catalog sunt folosite la programari si la comenzi."))

        form = QHBoxLayout()
        self.den_in = QLineEdit()
        self.den_in.setPlaceholderText("Denumire lucrare")
        self.durata_in = QLineEdit()
        self.durata_in.setPlaceholderText("Durata standard (ore)")
        self.durata_in.setMaximumWidth(170)
        adauga_btn = QPushButton("Adauga lucrare")
        adauga_btn.clicked.connect(self.adauga)
        form.addWidget(self.den_in, 1)
        form.addWidget(self.durata_in)
        form.addWidget(adauga_btn)
        layout.addLayout(form)

        self.table = tabel_simplu(["ID", "Denumire", "Durata standard (h)"])
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.incarca()

    def incarca(self):
        try:
            lista = api.get("/admin/catalog")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        umple_tabel(self.table, [[l["id_lucrare_catalog"], l["denumire"], l["durata_ore"]] for l in lista])

    def adauga(self):
        try:
            durata = float(self.durata_in.text().strip().replace(",", "."))
        except ValueError:
            QMessageBox.warning(self, "Atentie", "Durata trebuie sa fie un numar")
            return
        try:
            api.post("/admin/catalog", json={"denumire": self.den_in.text().strip(), "durata_ore": durata})
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        self.den_in.clear()
        self.durata_in.clear()
        self.incarca()
