from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox, QMessageBox
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu
from ui.expirari_widget import ExpirariWidget


class ItpTab(QWidget):
    def __init__(self):
        super().__init__()
        self._istoric_id = None
        layout = QVBoxLayout()
        layout.addWidget(QLabel("<b>Inspectie tehnica periodica</b>"))

        # ---- vehicul
        rand0 = QHBoxLayout()
        self.vehicul_in = QComboBox()
        self.vehicul_in.setEditable(True)
        self.vehicul_in.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.vehicul_in.lineEdit().setPlaceholderText("Vehicul (scrieti nr. inmatriculare)")
        self.vehicul_in.editTextChanged.connect(lambda _: self.incarca_istoric())
        reincarca_btn = QPushButton("Reincarca vehicule")
        reincarca_btn.clicked.connect(self.incarca_vehicule)
        rand0.addWidget(self.vehicul_in, 1)
        rand0.addWidget(reincarca_btn)
        layout.addLayout(rand0)

        # ---- masuratori
        rand1 = QHBoxLayout()
        self.km_itp = QLineEdit()
        self.km_itp.setPlaceholderText("Kilometraj")
        self.co_itp = QLineEdit()
        self.co_itp.setPlaceholderText("Emisii CO (%)")
        self.frane_itp = QLineEdit()
        self.frane_itp.setPlaceholderText("Eficienta franare (%)")
        self.conv_itp = QLineEdit()
        self.conv_itp.setPlaceholderText("Convergenta")
        self.rezultat_itp = QComboBox()
        self.rezultat_itp.addItems(["ADMIS", "RESPINS"])
        btn = QPushButton("Inregistreaza inspectia")
        btn.setStyleSheet("background-color: #008a00; color: white; font-weight: bold;")
        btn.clicked.connect(self.inregistreaza_itp)
        for w in (self.km_itp, self.co_itp, self.frane_itp, self.conv_itp, self.rezultat_itp, btn):
            rand1.addWidget(w)
        layout.addLayout(rand1)

        # ---- istoricul vehiculului ales
        layout.addWidget(QLabel("<b>Istoric inspectii pentru vehiculul ales</b>"))
        self.istoric_table = tabel_simplu(["Data", "Km", "CO", "Frane (%)", "Convergenta",
                                           "Rezultat", "Expira", "Inspector"])
        layout.addWidget(self.istoric_table, 1)

        # ---- expirari
        self.expirari = ExpirariWidget()
        layout.addWidget(self.expirari, 1)

        self.setLayout(layout)
        self.incarca_vehicule()

    @staticmethod
    def _float_sau_none(text: str):
        text = text.strip()
        return float(text.replace(",", ".")) if text else None

    def incarca_vehicule(self):
        try:
            vehicule = api.get("/vehicule")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        self.vehicul_in.clear()
        for v in vehicule:
            self.vehicul_in.addItem(f"{v['nr_inmatriculare']} - {v['marca']} {v['model']}", v["id_vehicul"])
        self.vehicul_in.setCurrentIndex(-1)

    def _id_vehicul(self):
        idx = self.vehicul_in.findText(self.vehicul_in.currentText(), Qt.MatchFlag.MatchFixedString)
        return self.vehicul_in.itemData(idx) if idx >= 0 else None

    def incarca_istoric(self, force=False):
        id_vehicul = self._id_vehicul()
        if id_vehicul is None:
            self._istoric_id = None
            self.istoric_table.setRowCount(0)
            return
        if id_vehicul == self._istoric_id and not force:
            return
        try:
            lista = api.get("/itp", params={"id_vehicul": id_vehicul})
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        self._istoric_id = id_vehicul
        umple_tabel(self.istoric_table, [
            [i["data_inspectie"], i["km"], i["emisii_co"], i["eficienta_franare"],
             i["convergenta"], i["rezultat"], i["data_expirare"] or "-", i["inspector"]]
            for i in lista
        ])
        for r, i in enumerate(lista):          # inspectiile respinse apar in rosu
            if i["rezultat"] == "RESPINS":
                for c in range(self.istoric_table.columnCount()):
                    item = self.istoric_table.item(r, c)
                    item.setBackground(QColor("#f8c8c8"))
                    item.setForeground(QColor("#600000"))

    def inregistreaza_itp(self):
        id_vehicul = self._id_vehicul()
        if id_vehicul is None:
            QMessageBox.warning(self, "Atentie", "Alegeti un vehicul din lista")
            return
        try:
            payload = {
                "km": int(self.km_itp.text().strip()),
                "emisii_co": self._float_sau_none(self.co_itp.text()),
                "eficienta_franare": self._float_sau_none(self.frane_itp.text()),
                "convergenta": self._float_sau_none(self.conv_itp.text()),
                "rezultat": self.rezultat_itp.currentText(),
                "id_vehicul": id_vehicul,
            }
        except ValueError:
            QMessageBox.warning(self, "Eroare", "Verificati datele numerice introduse")
            return

        try:
            data = api.post("/itp", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Inspectie refuzata", str(e))
            return

        for w in (self.km_itp, self.co_itp, self.frane_itp, self.conv_itp):
            w.clear()
        self.incarca_istoric(force=True)
        self.expirari.incarca()
        QMessageBox.information(
            self, "Inspectie inregistrata",
            f"Rezultat: {data['rezultat']}\nData expirare: {data.get('data_expirare') or '-'}")
