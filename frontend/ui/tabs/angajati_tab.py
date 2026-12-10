from PyQt6.QtCore import Qt, QDate
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox,
    QDateEdit, QMessageBox
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu


class AngajatiTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        form = QHBoxLayout()
        self.nume_in = QLineEdit()
        self.nume_in.setPlaceholderText("Nume angajat")
        self.functie_in = QComboBox()
        self.functie_in.addItems(["MECANIC", "OPERATOR", "INSPECTOR"])
        self.tarif_in = QLineEdit()
        self.tarif_in.setPlaceholderText("Tarif orar (doar mecanici)")
        add_btn = QPushButton("Adauga angajat")
        add_btn.clicked.connect(self.adauga)
        for w in (self.nume_in, self.functie_in, self.tarif_in, add_btn):
            form.addWidget(w)
        layout.addLayout(form)

        self.table = tabel_simplu(["ID", "Nume", "Functie", "Tarif orar"])
        layout.addWidget(self.table)

        layout.addWidget(QLabel("<b>Statistici activitate</b>"))
        perioada = QHBoxLayout()
        self.start_in = QDateEdit(QDate.currentDate().addDays(-30))
        self.end_in = QDateEdit(QDate.currentDate())
        for d in (self.start_in, self.end_in):
            d.setCalendarPopup(True)
            d.setDisplayFormat("dd.MM.yyyy")
        stat_btn = QPushButton("Afiseaza statistici")
        stat_btn.clicked.connect(self.incarca_statistici)
        perioada.addWidget(QLabel("De la:"))
        perioada.addWidget(self.start_in)
        perioada.addWidget(QLabel("Pana la:"))
        perioada.addWidget(self.end_in)
        perioada.addWidget(stat_btn)
        perioada.addStretch()
        layout.addLayout(perioada)

        self.stat_table = tabel_simplu([
            "Nume", "Functie", "Comenzi deschise", "Comenzi lucrate",
            "Ore lucrate", "Venit manopera", "Inspectii", "Respinse"])
        layout.addWidget(self.stat_table)

        self.setLayout(layout)
        self.incarca_angajati()
        self.incarca_statistici()

    def incarca_angajati(self):
        try:
            lista = api.get("/admin/angajati")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        umple_tabel(self.table, [[a["id_angajat"], a["nume"], a["functie"], a["tarif_orar"]] for a in lista])

    def adauga(self):
        tarif_text = self.tarif_in.text().strip()
        try:
            tarif = float(tarif_text) if tarif_text else None
        except ValueError:
            QMessageBox.warning(self, "Eroare", "Tariful trebuie sa fie un numar")
            return
        payload = {"nume": self.nume_in.text().strip(),
                   "functie": self.functie_in.currentText(),
                   "tarif_orar": tarif}
        try:
            api.post("/admin/angajati", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        self.nume_in.clear()
        self.tarif_in.clear()
        self.incarca_angajati()
        self.incarca_statistici()

    def incarca_statistici(self):
        params = {"start": self.start_in.date().toString(Qt.DateFormat.ISODate),
                  "end": self.end_in.date().toString(Qt.DateFormat.ISODate)}
        try:
            lista = api.get("/admin/statistici", params=params)
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        umple_tabel(self.stat_table, [
            [s["nume"], s["functie"], s["nr_comenzi_deschise"], s["nr_comenzi_lucrate"],
             s["ore_lucrate"], s["venit_manopera"], s["nr_inspectii"], s["nr_respinse"]]
            for s in lista
        ])
