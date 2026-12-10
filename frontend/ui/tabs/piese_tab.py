from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox,
    QCheckBox, QMessageBox, QInputDialog
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu, lei


class PieseTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        self.alerta_lbl = QLabel("")
        self.alerta_lbl.setWordWrap(True)
        layout.addWidget(self.alerta_lbl)

        # ---- filtre
        filtru = QHBoxLayout()
        filtru.addWidget(QLabel("Categorie:"))
        self.categorie_filtru = QComboBox()
        self.categorie_filtru.currentTextChanged.connect(lambda _: self.incarca_piese())
        self.sub_prag_chk = QCheckBox("Doar sub prag")
        self.sub_prag_chk.stateChanged.connect(lambda _: self.incarca_piese())
        aproviziona_btn = QPushButton("Aproviziona piesa selectata")
        aproviziona_btn.setStyleSheet("background-color: #008a00; color: white; font-weight: bold;")
        aproviziona_btn.clicked.connect(self.aproviziona)
        filtru.addWidget(self.categorie_filtru)
        filtru.addWidget(self.sub_prag_chk)
        filtru.addStretch()
        filtru.addWidget(aproviziona_btn)
        layout.addLayout(filtru)

        self.table = tabel_simplu(["ID", "Cod", "Denumire", "Categorie", "Pret", "Stoc", "Prag minim", "Furnizor"])
        layout.addWidget(self.table, 1)

        # ---- piesa noua
        layout.addWidget(QLabel("<b>Piesa noua</b>"))
        rand1 = QHBoxLayout()
        self.cod_in = QLineEdit()
        self.cod_in.setPlaceholderText("Cod")
        self.den_in = QLineEdit()
        self.den_in.setPlaceholderText("Denumire")
        self.categ_in = QComboBox()
        self.categ_in.setEditable(True)
        self.categ_in.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.furnizor_in = QComboBox()
        rand1.addWidget(self.cod_in)
        rand1.addWidget(self.den_in, 1)
        rand1.addWidget(self.categ_in)
        rand1.addWidget(self.furnizor_in)
        layout.addLayout(rand1)

        rand2 = QHBoxLayout()
        self.pret_in = QLineEdit()
        self.pret_in.setPlaceholderText("Pret vanzare")
        self.stoc_in = QLineEdit()
        self.stoc_in.setPlaceholderText("Stoc initial")
        self.prag_in = QLineEdit()
        self.prag_in.setPlaceholderText("Prag minim")
        adauga_btn = QPushButton("Adauga piesa")
        adauga_btn.clicked.connect(self.adauga_piesa)
        for w in (self.pret_in, self.stoc_in, self.prag_in):
            rand2.addWidget(w)
        rand2.addWidget(adauga_btn)
        layout.addLayout(rand2)

        # ---- furnizor nou
        layout.addWidget(QLabel("<b>Furnizor nou</b>"))
        rand3 = QHBoxLayout()
        self.fden_in = QLineEdit()
        self.fden_in.setPlaceholderText("Denumire furnizor")
        self.cui_in = QLineEdit()
        self.cui_in.setPlaceholderText("CUI")
        self.ftel_in = QLineEdit()
        self.ftel_in.setPlaceholderText("Telefon (optional)")
        furnizor_btn = QPushButton("Adauga furnizor")
        furnizor_btn.clicked.connect(self.adauga_furnizor)
        rand3.addWidget(self.fden_in, 1)
        rand3.addWidget(self.cui_in)
        rand3.addWidget(self.ftel_in)
        rand3.addWidget(furnizor_btn)
        layout.addLayout(rand3)

        self.setLayout(layout)
        self.incarca_furnizori()
        self.incarca_categorii()
        self.incarca_piese()
        self.incarca_alerta()

    # ------------------------------------------------------------ incarcari
    def incarca_furnizori(self):
        try:
            furnizori = api.get("/furnizori")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        self.furnizor_in.clear()
        for f in furnizori:
            self.furnizor_in.addItem(f["denumire"], f["id_furnizor"])

    def incarca_categorii(self):
        try:
            categorii = api.get("/piese/categorii")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        curent = self.categorie_filtru.currentText()
        self.categorie_filtru.blockSignals(True)
        self.categorie_filtru.clear()
        self.categorie_filtru.addItem("Toate")
        self.categorie_filtru.addItems(categorii)
        idx = self.categorie_filtru.findText(curent)
        self.categorie_filtru.setCurrentIndex(max(idx, 0))
        self.categorie_filtru.blockSignals(False)

        self.categ_in.clear()
        self.categ_in.addItems(categorii)
        self.categ_in.setCurrentIndex(-1)

    def incarca_piese(self):
        params = {}
        if self.categorie_filtru.currentText() not in ("", "Toate"):
            params["categorie"] = self.categorie_filtru.currentText()
        if self.sub_prag_chk.isChecked():
            params["doar_sub_prag"] = "true"
        try:
            piese = api.get("/piese", params=params)
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return

        umple_tabel(self.table, [
            [p["id_piesa"], p["cod"], p["denumire"], p["categorie"], lei(p["pret_vanzare"]),
             p["stoc_curent"], p["prag_minim"], p["furnizor"]]
            for p in piese
        ])
        for r, p in enumerate(piese):          # piesele sub prag apar in rosu
            if p["sub_prag"]:
                for c in range(self.table.columnCount()):
                    item = self.table.item(r, c)
                    item.setBackground(QColor("#f8c8c8"))
                    item.setForeground(QColor("#600000"))

    def incarca_alerta(self):
        try:
            sub_prag = api.get("/piese/sub-prag")
        except ApiError:
            return
        if not sub_prag:
            self.alerta_lbl.setText("Toate stocurile sunt peste pragul minim.")
            self.alerta_lbl.setStyleSheet("color: green;")
            return
        primele = ", ".join(f"{p['denumire']} ({p['stoc_curent']}/{p['prag_minim']})" for p in sub_prag[:5])
        rest = f" si inca {len(sub_prag) - 5}" if len(sub_prag) > 5 else ""
        self.alerta_lbl.setText(f"ATENTIE: {len(sub_prag)} piese sub pragul minim: {primele}{rest}")
        self.alerta_lbl.setStyleSheet("color: #c00000; font-weight: bold;")

    def reincarca_tot(self):
        self.incarca_categorii()
        self.incarca_piese()
        self.incarca_alerta()

    # -------------------------------------------------------------- actiuni
    def aproviziona(self):
        randuri = self.table.selectionModel().selectedRows()
        if not randuri:
            QMessageBox.warning(self, "Atentie", "Selectati o piesa din tabel")
            return
        r = randuri[0].row()
        id_piesa = int(self.table.item(r, 0).text())
        denumire = self.table.item(r, 2).text()

        cantitate, ok = QInputDialog.getInt(
            self, "Aprovizionare", f"Cantitate primita pentru \"{denumire}\":", 1, 1, 100000)
        if not ok:
            return
        try:
            api.put(f"/piese/{id_piesa}/stoc", json={"cantitate": cantitate})
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        self.reincarca_tot()

    def adauga_piesa(self):
        try:
            payload = {
                "cod": self.cod_in.text().strip(),
                "denumire": self.den_in.text().strip(),
                "categorie": self.categ_in.currentText().strip().upper(),
                "pret_vanzare": float(self.pret_in.text().strip().replace(",", ".")),
                "stoc_curent": int(self.stoc_in.text().strip() or 0),
                "prag_minim": int(self.prag_in.text().strip() or 0),
                "id_furnizor": self.furnizor_in.currentData(),
            }
        except ValueError:
            QMessageBox.warning(self, "Atentie", "Pretul, stocul si pragul trebuie sa fie numere")
            return
        if payload["id_furnizor"] is None:
            QMessageBox.warning(self, "Atentie", "Adaugati mai intai un furnizor")
            return

        try:
            api.post("/piese", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        for w in (self.cod_in, self.den_in, self.pret_in, self.stoc_in, self.prag_in):
            w.clear()
        self.reincarca_tot()

    def adauga_furnizor(self):
        payload = {
            "denumire": self.fden_in.text().strip(),
            "cui": self.cui_in.text().strip(),
            "telefon": self.ftel_in.text().strip() or None,
        }
        try:
            api.post("/furnizori", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return
        for w in (self.fden_in, self.cui_in, self.ftel_in):
            w.clear()
        self.incarca_furnizori()
