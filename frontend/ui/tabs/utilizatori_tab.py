from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QComboBox,
    QMessageBox, QInputDialog
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu


class UtilizatoriTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        form = QHBoxLayout()
        self.nume_in = QLineEdit()
        self.nume_in.setPlaceholderText("Utilizator")
        self.parola_in = QLineEdit()
        self.parola_in.setPlaceholderText("Parola (min. 6)")
        self.parola_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.rol_in = QComboBox()
        self.rol_in.addItems(["OPERATOR", "INSPECTOR", "ADMINISTRATOR"])
        self.angajat_in = QComboBox()
        self.rol_in.currentTextChanged.connect(self.incarca_angajati)
        add_btn = QPushButton("Creeaza cont")
        add_btn.clicked.connect(self.creeaza)

        for w in (self.nume_in, self.parola_in, self.rol_in, self.angajat_in, add_btn):
            form.addWidget(w)
        layout.addLayout(form)

        self.table = tabel_simplu(["ID", "Utilizator", "Rol", "Angajat", "Activ"])
        layout.addWidget(self.table)

        butoane = QHBoxLayout()
        toggle_btn = QPushButton("Activeaza / Dezactiveaza")
        toggle_btn.clicked.connect(self.schimba_activ)
        reset_btn = QPushButton("Reseteaza parola")
        reset_btn.clicked.connect(self.reseteaza_parola)
        butoane.addWidget(toggle_btn)
        butoane.addWidget(reset_btn)
        butoane.addStretch()
        layout.addLayout(butoane)

        self.setLayout(layout)
        self.incarca_angajati(self.rol_in.currentText())
        self.incarca_utilizatori()

    def incarca_angajati(self, rol):
        """Combo-ul arata doar angajatii cu functia potrivita si fara cont."""
        self.angajat_in.clear()
        if rol == "ADMINISTRATOR":
            self.angajat_in.addItem("- fara angajat -", None)
            self.angajat_in.setEnabled(False)
            return
        self.angajat_in.setEnabled(True)
        try:
            lista = api.get("/admin/angajati", params={"functie": rol, "fara_cont": "true"})
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        for a in lista:
            self.angajat_in.addItem(a["nume"], a["id_angajat"])

    def incarca_utilizatori(self):
        try:
            lista = api.get("/admin/utilizatori")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        umple_tabel(self.table, [
            [u["id_utilizator"], u["nume_utilizator"], u["rol"],
             u["angajat_nume"] or "-", "Da" if u["activ"] else "Nu"]
            for u in lista
        ])

    def _selectat(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Atentie", "Selectati un utilizator din tabel")
            return None
        return int(self.table.item(row, 0).text()), self.table.item(row, 4).text() == "Da"

    def creeaza(self):
        payload = {
            "nume_utilizator": self.nume_in.text().strip(),
            "parola": self.parola_in.text(),
            "rol": self.rol_in.currentText(),
            "id_angajat": self.angajat_in.currentData(),
        }
        try:
            api.post("/admin/utilizatori", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        self.nume_in.clear()
        self.parola_in.clear()
        self.incarca_angajati(self.rol_in.currentText())
        self.incarca_utilizatori()

    def schimba_activ(self):
        sel = self._selectat()
        if not sel:
            return
        id_utilizator, activ = sel
        try:
            api.put(f"/admin/utilizatori/{id_utilizator}/activ", json={"activ": not activ})
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        self.incarca_utilizatori()

    def reseteaza_parola(self):
        sel = self._selectat()
        if not sel:
            return
        parola, ok = QInputDialog.getText(
            self, "Resetare parola", "Parola noua (min. 6 caractere):", QLineEdit.EchoMode.Password)
        if not ok:
            return
        try:
            api.put(f"/admin/utilizatori/{sel[0]}/parola", json={"parola": parola})
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        QMessageBox.information(self, "Succes", "Parola a fost schimbata")
