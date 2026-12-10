from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox,
    QTextEdit, QMessageBox
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu, lei


STATUS_URMATOR = {"DESCHISA": "IN_LUCRU", "IN_LUCRU": "FINALIZATA", "FINALIZATA": "PREDATA"}


class ComenziTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        # ---- comanda noua
        noua = QHBoxLayout()
        self.vehicul_in = QComboBox()
        self.vehicul_in.setEditable(True)
        self.vehicul_in.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.vehicul_in.setMinimumWidth(240)
        self.vehicul_in.lineEdit().setPlaceholderText("Vehicul (scrieti nr. inmatriculare)")
        self.km_in = QLineEdit()
        self.km_in.setPlaceholderText("Km intrare")
        self.reclamatie_in = QLineEdit()
        self.reclamatie_in.setPlaceholderText("Reclamatie")
        deschide_btn = QPushButton("Deschide comanda")
        deschide_btn.setStyleSheet("background-color: #2b5797; color: white; font-weight: bold;")
        deschide_btn.clicked.connect(self.creeaza_comanda)
        noua.addWidget(self.vehicul_in)
        noua.addWidget(self.km_in)
        noua.addWidget(self.reclamatie_in, 1)
        noua.addWidget(deschide_btn)
        layout.addLayout(noua)

        # ---- lista comenzilor
        filtru = QHBoxLayout()
        filtru.addWidget(QLabel("Status:"))
        self.filtru_in = QComboBox()
        self.filtru_in.addItems(["Toate", "DESCHISA", "IN_LUCRU", "FINALIZATA", "PREDATA"])
        self.filtru_in.currentTextChanged.connect(lambda _: self.incarca_comenzi())
        reincarca_btn = QPushButton("Reincarca")
        reincarca_btn.clicked.connect(self.reincarca_tot)
        filtru.addWidget(self.filtru_in)
        filtru.addWidget(reincarca_btn)
        filtru.addStretch()
        layout.addLayout(filtru)

        self.table = tabel_simplu(["ID", "Nr. inmatriculare", "Vehicul", "Client", "Status", "Data intrare", "Km"])
        self.table.itemSelectionChanged.connect(self.arata_detalii)
        layout.addWidget(self.table, 2)

        # ---- detalii comanda selectata
        self.detalii = QTextEdit()
        self.detalii.setReadOnly(True)
        layout.addWidget(self.detalii, 2)

        # ---- actiuni asupra comenzii selectate
        lucrare_rand = QHBoxLayout()
        self.mecanic_in = QComboBox()
        self.lucrare_in = QComboBox()
        self.ore_in = QLineEdit()
        self.ore_in.setPlaceholderText("Ore")
        self.ore_in.setMaximumWidth(70)
        lucrare_btn = QPushButton("Adauga lucrare")
        lucrare_btn.clicked.connect(self.adauga_lucrare)
        lucrare_rand.addWidget(self.mecanic_in)
        lucrare_rand.addWidget(self.lucrare_in, 1)
        lucrare_rand.addWidget(self.ore_in)
        lucrare_rand.addWidget(lucrare_btn)
        layout.addLayout(lucrare_rand)

        piesa_rand = QHBoxLayout()
        self.piesa_in = QComboBox()
        self.cant_in = QLineEdit()
        self.cant_in.setPlaceholderText("Cant.")
        self.cant_in.setMaximumWidth(70)
        piesa_btn = QPushButton("Adauga piesa")
        piesa_btn.clicked.connect(self.adauga_piesa)
        status_btn = QPushButton("Avanseaza status")
        status_btn.setStyleSheet("background-color: #008a00; color: white; font-weight: bold;")
        status_btn.clicked.connect(self.avanseaza_status)
        piesa_rand.addWidget(self.piesa_in, 1)
        piesa_rand.addWidget(self.cant_in)
        piesa_rand.addWidget(piesa_btn)
        piesa_rand.addSpacing(20)
        piesa_rand.addWidget(status_btn)
        layout.addLayout(piesa_rand)

        self.setLayout(layout)
        self.incarca_referinte()
        self.incarca_comenzi()

    # ------------------------------------------------------------ incarcari
    def incarca_referinte(self):
        try:
            vehicule = api.get("/vehicule")
            mecanici = api.get("/mecanici")
            lucrari = api.get("/lucrari-catalog")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return

        self.vehicul_in.clear()
        for v in vehicule:
            self.vehicul_in.addItem(f"{v['nr_inmatriculare']} - {v['marca']} {v['model']}", v["id_vehicul"])
        self.vehicul_in.setCurrentIndex(-1)

        self.mecanic_in.clear()
        for m in mecanici:
            self.mecanic_in.addItem(m["nume"], m["id_angajat"])

        self.lucrare_in.clear()
        for l in lucrari:
            self.lucrare_in.addItem(f"{l['denumire']} ({l['durata_ore']} h)", l["id_lucrare_catalog"])

        self.incarca_piese()

    def incarca_piese(self):
        try:
            piese = api.get("/piese")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        self.piesa_in.clear()
        for p in piese:
            self.piesa_in.addItem(
                f"{p['cod']} - {p['denumire']} (stoc: {p['stoc_curent']}, {lei(p['pret_vanzare'])} lei)",
                p["id_piesa"])

    def incarca_comenzi(self, pastreaza=None):
        filtru = self.filtru_in.currentText()
        params = {} if filtru == "Toate" else {"status": filtru}
        try:
            comenzi = api.get("/comenzi", params=params)
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return

        self.table.blockSignals(True)
        umple_tabel(self.table, [
            [c["id_comanda"], c["nr_inmatriculare"], c["marca_model"], c["client_nume"],
             c["status"], c["data_intrare"], c["km_intrare"]]
            for c in comenzi
        ])
        rand = None
        if pastreaza is not None:
            for r in range(self.table.rowCount()):
                if self.table.item(r, 0).text() == str(pastreaza):
                    rand = r
                    break
        if rand is None:
            self.table.clearSelection()
        else:
            self.table.selectRow(rand)
        self.table.blockSignals(False)
        self.arata_detalii()

    def reincarca_tot(self):
        self.incarca_referinte()
        self.incarca_comenzi(self._id_selectat())

    # -------------------------------------------------------------- detalii
    def _id_selectat(self):
        randuri = self.table.selectionModel().selectedRows()
        if not randuri:
            return None
        return int(self.table.item(randuri[0].row(), 0).text())

    def _status_selectat(self):
        randuri = self.table.selectionModel().selectedRows()
        return self.table.item(randuri[0].row(), 4).text() if randuri else None

    def arata_detalii(self):
        id_comanda = self._id_selectat()
        if id_comanda is None:
            self.detalii.clear()
            return
        try:
            d = api.get(f"/comenzi/{id_comanda}")
        except ApiError as e:
            self.detalii.setText(str(e))
            return

        c = d["comanda"]
        linii = [
            f"COMANDA #{c['id_comanda']} - {c['status']}",
            f"Vehicul: {c['nr_inmatriculare']} ({c['marca_model']})",
            f"Client: {c['client_nume']}, tel. {c['client_telefon']}",
            f"Intrare: {c['data_intrare']}, {c['km_intrare']} km, operator {c['operator_nume']}",
            f"Reclamatie: {c['reclamatie'] or '-'}",
            "",
            "LUCRARI",
        ]
        if d["lucrari"]:
            for l in d["lucrari"]:
                linii.append(f"  {l['lucrare']} - {l['mecanic']}: {l['ore_lucrate']} h x "
                             f"{lei(l['tarif_orar_aplicat'])} = {lei(l['valoare'])} lei")
        else:
            linii.append("  (nicio lucrare)")

        linii += ["", "PIESE"]
        if d["piese"]:
            for p in d["piese"]:
                linii.append(f"  {p['denumire']} ({p['cod']}): {p['cantitate']} x "
                             f"{lei(p['pret_unitar_aplicat'])} = {lei(p['valoare'])} lei")
        else:
            linii.append("  (nicio piesa)")

        dv = d["deviz"]
        linii += ["", "DEVIZ",
                  f"  Manopera: {lei(dv['manopera'])} lei",
                  f"  Piese:    {lei(dv['piese'])} lei",
                  f"  TOTAL:    {lei(dv['total'])} lei"]
        self.detalii.setText("\n".join(linii))

    # -------------------------------------------------------------- actiuni
    def creeaza_comanda(self):
        idx = self.vehicul_in.findText(self.vehicul_in.currentText(), Qt.MatchFlag.MatchFixedString)
        if idx < 0:
            QMessageBox.warning(self, "Atentie", "Alegeti un vehicul din lista")
            return
        try:
            km = int(self.km_in.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Atentie", "Kilometrajul trebuie sa fie un numar intreg")
            return

        payload = {
            "km_intrare": km,
            "reclamatie": self.reclamatie_in.text().strip() or None,
            "id_vehicul": self.vehicul_in.itemData(idx),
        }
        try:
            data = api.post("/comenzi", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return

        self.km_in.clear()
        self.reclamatie_in.clear()
        self.vehicul_in.setCurrentIndex(-1)
        self.incarca_comenzi(data["id_comanda"])

    def _comanda_sau_avertisment(self):
        id_comanda = self._id_selectat()
        if id_comanda is None:
            QMessageBox.warning(self, "Atentie", "Selectati o comanda din tabel")
        return id_comanda

    def adauga_lucrare(self):
        id_comanda = self._comanda_sau_avertisment()
        if id_comanda is None:
            return
        try:
            ore = float(self.ore_in.text().strip().replace(",", "."))
        except ValueError:
            QMessageBox.warning(self, "Atentie", "Orele trebuie sa fie un numar")
            return

        payload = {
            "post_lucru": None,
            "ore_lucrate": ore,
            "id_mecanic": self.mecanic_in.currentData(),
            "id_lucrare_catalog": self.lucrare_in.currentData(),
        }
        try:
            api.post(f"/comenzi/{id_comanda}/lucrari", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        self.ore_in.clear()
        self.arata_detalii()

    def adauga_piesa(self):
        id_comanda = self._comanda_sau_avertisment()
        if id_comanda is None:
            return
        try:
            cantitate = int(self.cant_in.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Atentie", "Cantitatea trebuie sa fie un numar intreg")
            return

        try:
            r = api.post(f"/comenzi/{id_comanda}/piese",
                         json={"id_piesa": self.piesa_in.currentData(), "cantitate": cantitate})
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return

        self.cant_in.clear()
        self.incarca_piese()      # stocul s-a schimbat
        self.arata_detalii()
        if r.get("mesaj"):
            QMessageBox.warning(self, "Stoc minim", r["mesaj"])

    def avanseaza_status(self):
        id_comanda = self._comanda_sau_avertisment()
        if id_comanda is None:
            return
        urmator = STATUS_URMATOR.get(self._status_selectat())
        if urmator is None:
            QMessageBox.information(self, "Info", "Comanda a fost deja predata")
            return
        try:
            api.put(f"/comenzi/{id_comanda}/status", json={"status": urmator})
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        self.incarca_comenzi(id_comanda)
