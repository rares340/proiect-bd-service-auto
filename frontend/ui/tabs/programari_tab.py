from PyQt6.QtCore import Qt, QDate, QDateTime, QTime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox,
    QDateEdit, QDateTimeEdit, QMessageBox, QInputDialog
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu


class ProgramariTab(QWidget):
    def __init__(self):
        super().__init__()
        self._durate = {}   # id lucrare -> durata standard (pentru completare automata)
        layout = QVBoxLayout()

        # ---- programare noua
        rand1 = QHBoxLayout()
        self.vehicul_in = QComboBox()
        self.vehicul_in.setEditable(True)
        self.vehicul_in.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.vehicul_in.setMinimumWidth(240)
        self.vehicul_in.lineEdit().setPlaceholderText("Vehicul (scrieti nr. inmatriculare)")
        self.lucrare_in = QComboBox()
        self.lucrare_in.currentIndexChanged.connect(self.completeaza_durata)
        rand1.addWidget(self.vehicul_in)
        rand1.addWidget(self.lucrare_in, 1)
        layout.addLayout(rand1)

        rand2 = QHBoxLayout()
        maine_la_9 = QDateTime(QDate.currentDate().addDays(1), QTime(9, 0))
        self.dt_in = QDateTimeEdit(maine_la_9)
        self.dt_in.setCalendarPopup(True)
        self.dt_in.setDisplayFormat("dd.MM.yyyy HH:mm")
        self.durata_in = QLineEdit()
        self.durata_in.setPlaceholderText("Durata (ore)")
        self.durata_in.setMaximumWidth(100)
        self.problema_in = QLineEdit()
        self.problema_in.setPlaceholderText("Problema")
        adauga_btn = QPushButton("Adauga programare")
        adauga_btn.setStyleSheet("background-color: #2b5797; color: white; font-weight: bold;")
        adauga_btn.clicked.connect(self.adauga)
        rand2.addWidget(self.dt_in)
        rand2.addWidget(self.durata_in)
        rand2.addWidget(self.problema_in, 1)
        rand2.addWidget(adauga_btn)
        layout.addLayout(rand2)

        # ---- filtru pe zi + ocupare
        filtru = QHBoxLayout()
        filtru.addWidget(QLabel("Ziua:"))
        self.zi_in = QDateEdit(QDate.currentDate())
        self.zi_in.setCalendarPopup(True)
        self.zi_in.setDisplayFormat("dd.MM.yyyy")
        zi_btn = QPushButton("Arata ziua")
        zi_btn.clicked.connect(lambda: self.incarca())
        toate_btn = QPushButton("Toate")
        toate_btn.clicked.connect(lambda: self.incarca(toate=True))
        reincarca_btn = QPushButton("Reincarca liste")
        reincarca_btn.clicked.connect(self.incarca_referinte)
        for w in (self.zi_in, zi_btn, toate_btn, reincarca_btn):
            filtru.addWidget(w)
        filtru.addStretch()
        layout.addLayout(filtru)

        self.ocupare_lbl = QLabel("")
        self.ocupare_lbl.setWordWrap(True)
        layout.addWidget(self.ocupare_lbl)

        self.table = tabel_simplu(["ID", "Data si ora", "Vehicul", "Client", "Lucrare",
                                   "Durata (h)", "Status", "Comanda"])
        layout.addWidget(self.table)

        # ---- actiuni pe programarea selectata
        butoane = QHBoxLayout()
        anuleaza_btn = QPushButton("Anuleaza")
        anuleaza_btn.clicked.connect(lambda: self.schimba_status("ANULATA"))
        neprezentat_btn = QPushButton("Neprezentat")
        neprezentat_btn.clicked.connect(lambda: self.schimba_status("NEPREZENTAT"))
        comanda_btn = QPushButton("Deschide comanda")
        comanda_btn.setStyleSheet("background-color: #008a00; color: white; font-weight: bold;")
        comanda_btn.clicked.connect(self.deschide_comanda)
        butoane.addWidget(anuleaza_btn)
        butoane.addWidget(neprezentat_btn)
        butoane.addStretch()
        butoane.addWidget(comanda_btn)
        layout.addLayout(butoane)

        self.setLayout(layout)
        self.incarca_referinte()
        self.incarca()

    # ------------------------------------------------------------ incarcari
    def incarca_referinte(self):
        try:
            vehicule = api.get("/vehicule")
            lucrari = api.get("/lucrari-catalog")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return

        self.vehicul_in.clear()
        for v in vehicule:
            self.vehicul_in.addItem(f"{v['nr_inmatriculare']} - {v['marca']} {v['model']}", v["id_vehicul"])
        self.vehicul_in.setCurrentIndex(-1)

        self._durate = {l["id_lucrare_catalog"]: l["durata_ore"] for l in lucrari}
        self.lucrare_in.clear()
        for l in lucrari:
            self.lucrare_in.addItem(l["denumire"], l["id_lucrare_catalog"])

    def completeaza_durata(self):
        durata = self._durate.get(self.lucrare_in.currentData())
        if durata is not None:
            self.durata_in.setText(str(durata))

    def incarca(self, toate=False):
        zi = self.zi_in.date().toString(Qt.DateFormat.ISODate)
        try:
            programari = api.get("/programari", params=None if toate else {"data": zi})
            ocupare = [] if toate else api.get("/programari/ocupare", params={"data": zi})
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return

        umple_tabel(self.table, [
            [p["id_programare"], QDateTime.fromString(p["data_programare"], Qt.DateFormat.ISODate).toString("dd.MM.yyyy HH:mm"), p["nr_inmatriculare"],
             p["client_nume"], p["lucrare"], p["durata_estimata_ore"], p["status"], p["id_comanda"] or "-"]
            for p in programari
        ])
        if ocupare:
            self.ocupare_lbl.setText(
                "Elevatoare libere pe ore:  " +
                "   ".join(f"{o['ora']} -> {o['elevatoare_libere']}" for o in ocupare))
        else:
            self.ocupare_lbl.setText("")

    # -------------------------------------------------------------- actiuni
    def adauga(self):
        idx = self.vehicul_in.findText(self.vehicul_in.currentText(), Qt.MatchFlag.MatchFixedString)
        if idx < 0:
            QMessageBox.warning(self, "Atentie", "Alegeti un vehicul din lista")
            return
        try:
            durata = float(self.durata_in.text().strip().replace(",", "."))
        except ValueError:
            QMessageBox.warning(self, "Atentie", "Durata trebuie sa fie un numar")
            return

        payload = {
            "data_programare": self.dt_in.dateTime().toString(Qt.DateFormat.ISODate),
            "durata_estimata_ore": durata,
            "descriere_problema": self.problema_in.text().strip() or None,
            "id_vehicul": self.vehicul_in.itemData(idx),
            "id_lucrare_catalog": self.lucrare_in.currentData(),
        }
        try:
            api.post("/programari", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Programare refuzata", str(e))
            return

        self.problema_in.clear()
        self.vehicul_in.setCurrentIndex(-1)
        self.zi_in.setDate(self.dt_in.date())   # arata ziua programarii nou create
        self.incarca()

    def _selectata(self):
        randuri = self.table.selectionModel().selectedRows()
        if not randuri:
            QMessageBox.warning(self, "Atentie", "Selectati o programare din tabel")
            return None
        r = randuri[0].row()
        return int(self.table.item(r, 0).text()), self.table.item(r, 6).text()

    def schimba_status(self, nou):
        sel = self._selectata()
        if not sel:
            return
        try:
            api.put(f"/programari/{sel[0]}/status", json={"status": nou})
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        self.incarca()

    def deschide_comanda(self):
        sel = self._selectata()
        if not sel:
            return
        if sel[1] != "PROGRAMATA":
            QMessageBox.information(self, "Info", "Doar o programare activa poate deschide o comanda")
            return
        km, ok = QInputDialog.getInt(self, "Deschide comanda", "Kilometraj la intrare:", 0, 0, 2000000)
        if not ok:
            return
        try:
            r = api.post(f"/programari/{sel[0]}/comanda", json={"km_intrare": km})
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        QMessageBox.information(self, "Succes",
                                f"Comanda #{r['id_comanda']} a fost deschisa. O gasiti in tab-ul Comenzi.")
        self.incarca()
