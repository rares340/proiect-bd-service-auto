from PyQt6.QtCore import Qt, QDate
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QDateEdit, QSpinBox, QMessageBox
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu


# Fiecare raport: adresa din API, ce controale are (perioada sau luni) si coloanele afisate
RAPOARTE = {
    "Productivitate mecanici": {
        "url": "/rapoarte/productivitate", "perioada": True,
        "coloane": [("Loc", "loc_clasament"), ("Mecanic", "mecanic_nume"), ("Comenzi", "nr_comenzi"),
                    ("Ore lucrate", "total_ore"), ("Venit manopera", "venit_manopera"),
                    ("Ore medii / comanda", "ore_medii_pe_comanda")],
    },
    "Profitabilitate pe lucrare": {
        "url": "/rapoarte/profitabilitate", "perioada": True,
        "coloane": [("Lucrare", "lucrare_denumire"), ("Nr. lucrari", "nr_lucrari"),
                    ("Ore reale", "ore_reale"), ("Ore standard", "ore_standard"),
                    ("Abatere (%)", "abatere_procent"), ("Venit manopera", "venit_manopera"),
                    ("Venit / ora", "venit_pe_ora")],
    },
    "Piese fara rulaj": {
        "url": "/rapoarte/piese-fara-rulaj", "luni": True,
        "coloane": [("Cod", "cod_piesa"), ("Piesa", "piesa_denumire"), ("Categorie", "categorie_piesa"),
                    ("Stoc", "stoc"), ("Valoare stoc", "valoare_stoc"), ("Furnizor", "furnizor"),
                    ("Ultima utilizare", "ultima_utilizare")],
    },
    "Rata de respingere ITP": {
        "url": "/rapoarte/respingere-itp", "perioada": True,
        "coloane": [("Marca", "marca"), ("Combustibil", "combustibil"), ("Inspectii", "inspectii"),
                    ("Respinse", "respinse"), ("Rata respingere (%)", "rata_respingere"),
                    ("Franare medie (%)", "franare_medie")],
    },
}


class RapoarteTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        rand = QHBoxLayout()
        self.raport_in = QComboBox()
        self.raport_in.addItems(list(RAPOARTE))
        self.raport_in.currentTextChanged.connect(self.actualizeaza_controale)

        self.start_lbl = QLabel("De la:")
        self.start_in = QDateEdit(QDate.currentDate().addDays(-365))
        self.end_lbl = QLabel("Pana la:")
        self.end_in = QDateEdit(QDate.currentDate())
        for d in (self.start_in, self.end_in):
            d.setCalendarPopup(True)
            d.setDisplayFormat("dd.MM.yyyy")

        self.luni_lbl = QLabel("Nefolosite in ultimele:")
        self.luni_in = QSpinBox()
        self.luni_in.setRange(1, 120)
        self.luni_in.setValue(12)
        self.luni_in.setSuffix(" luni")

        genereaza_btn = QPushButton("Genereaza")
        genereaza_btn.setStyleSheet("background-color: #2b5797; color: white; font-weight: bold;")
        genereaza_btn.clicked.connect(self.genereaza)

        rand.addWidget(self.raport_in)
        for w in (self.start_lbl, self.start_in, self.end_lbl, self.end_in, self.luni_lbl, self.luni_in):
            rand.addWidget(w)
        rand.addWidget(genereaza_btn)
        rand.addStretch()
        layout.addLayout(rand)

        self.rezumat_lbl = QLabel("")
        layout.addWidget(self.rezumat_lbl)

        self.table = tabel_simplu([])
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.actualizeaza_controale(self.raport_in.currentText())

    def actualizeaza_controale(self, nume):
        """Arata doar controalele de care are nevoie raportul ales."""
        cfg = RAPOARTE[nume]
        perioada = cfg.get("perioada", False)
        luni = cfg.get("luni", False)
        for w in (self.start_lbl, self.start_in, self.end_lbl, self.end_in):
            w.setVisible(perioada)
        for w in (self.luni_lbl, self.luni_in):
            w.setVisible(luni)
        self.table.setRowCount(0)
        self.rezumat_lbl.setText("")

    def genereaza(self):
        cfg = RAPOARTE[self.raport_in.currentText()]
        params = {}
        if cfg.get("perioada"):
            params = {"start": self.start_in.date().toString(Qt.DateFormat.ISODate),
                      "end": self.end_in.date().toString(Qt.DateFormat.ISODate)}
        if cfg.get("luni"):
            params = {"luni": self.luni_in.value()}

        try:
            randuri = api.get(cfg["url"], params=params)
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return

        coloane = cfg["coloane"]
        self.table.setColumnCount(len(coloane))
        self.table.setHorizontalHeaderLabels([titlu for titlu, _ in coloane])
        umple_tabel(self.table, [[r[cheie] for _, cheie in coloane] for r in randuri])
        self.rezumat_lbl.setText(f"{len(randuri)} rezultate" if randuri
                                 else "Niciun rezultat pentru criteriile alese")
