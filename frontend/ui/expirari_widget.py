from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox, QPushButton, QMessageBox
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu


class ExpirariWidget(QWidget):
    """ITP care expira curand sau a expirat (vizibil pentru operator si inspector)."""

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        rand = QHBoxLayout()
        rand.addWidget(QLabel("<b>ITP care expira in urmatoarele</b>"))
        self.zile_in = QSpinBox()
        self.zile_in.setRange(1, 365)
        self.zile_in.setValue(30)
        self.zile_in.setSuffix(" zile")
        afiseaza_btn = QPushButton("Afiseaza")
        afiseaza_btn.clicked.connect(self.incarca)
        rand.addWidget(self.zile_in)
        rand.addWidget(afiseaza_btn)
        rand.addStretch()
        layout.addLayout(rand)

        self.table = tabel_simplu(["Nr. inmatriculare", "Vehicul", "Client", "Telefon",
                                   "Data expirare", "Zile ramase", "Stare"])
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.incarca()

    def incarca(self):
        try:
            lista = api.get("/itp/expirari", params={"zile": self.zile_in.value()})
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        umple_tabel(self.table, [
            [v["nr_inmatriculare"], v["marca_model"], v["client_nume"], v["client_telefon"],
             v["data_expirare"], v["zile_ramase"], v["stare"]]
            for v in lista
        ])
        for r, v in enumerate(lista):          # cele deja expirate apar in rosu
            if v["stare"] == "EXPIRATA":
                for c in range(self.table.columnCount()):
                    item = self.table.item(r, c)
                    item.setBackground(QColor("#f8c8c8"))
                    item.setForeground(QColor("#600000"))
