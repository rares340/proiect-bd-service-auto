from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox, QMessageBox
)

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu
from ui.istoric_dialog import IstoricDialog


class ClientiTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        # ---- cautare client
        cautare = QHBoxLayout()
        self.cauta_in = QLineEdit()
        self.cauta_in.setPlaceholderText("Cauta client (nume, prenume sau telefon)")
        self.cauta_in.returnPressed.connect(lambda: self.load_clienti())
        cauta_btn = QPushButton("Cauta")
        cauta_btn.clicked.connect(lambda: self.load_clienti())
        cautare.addWidget(self.cauta_in, 1)
        cautare.addWidget(cauta_btn)
        layout.addLayout(cautare)

        # ---- client nou
        form_client = QHBoxLayout()
        self.nume_in = QLineEdit()
        self.nume_in.setPlaceholderText("Nume")
        self.prenume_in = QLineEdit()
        self.prenume_in.setPlaceholderText("Prenume")
        self.tel_in = QLineEdit()
        self.tel_in.setPlaceholderText("Telefon")
        self.email_in = QLineEdit()
        self.email_in.setPlaceholderText("Email (optional)")
        add_client_btn = QPushButton("Adauga client")
        add_client_btn.clicked.connect(self.add_client)
        for w in (self.nume_in, self.prenume_in, self.tel_in, self.email_in, add_client_btn):
            form_client.addWidget(w)
        layout.addLayout(form_client)

        # ---- lista clienti
        self.table = tabel_simplu(["ID", "Nume", "Prenume", "Telefon", "Email"])
        self.table.itemSelectionChanged.connect(self.load_vehicule)
        layout.addWidget(self.table, 1)

        # ---- vehiculele clientului selectat
        self.titlu_vehicule = QLabel("<b>Vehicule</b> - selectati un client")
        layout.addWidget(self.titlu_vehicule)

        self.table_vehicule = tabel_simplu(["ID", "Nr. inmatriculare", "Marca", "Model", "Motorizare",
                                            "Combustibil", "An", "Norma poluare", "Serie sasiu"])
        layout.addWidget(self.table_vehicule, 1)

        istoric_btn = QPushButton("Istoric vehicul selectat")
        istoric_btn.clicked.connect(self.arata_istoric)
        layout.addWidget(istoric_btn)

        # ---- vehicul nou
        rand1 = QHBoxLayout()
        self.serie_in = QLineEdit()
        self.serie_in.setPlaceholderText("Serie sasiu (17 caractere)")
        self.serie_in.setMaxLength(17)
        self.nr_in = QLineEdit()
        self.nr_in.setPlaceholderText("Nr. inmatriculare")
        self.marca_in = QLineEdit()
        self.marca_in.setPlaceholderText("Marca")
        self.model_in = QLineEdit()
        self.model_in.setPlaceholderText("Model")
        for w in (self.serie_in, self.nr_in, self.marca_in, self.model_in):
            rand1.addWidget(w)
        layout.addLayout(rand1)

        rand2 = QHBoxLayout()
        self.motor_in = QLineEdit()
        self.motor_in.setPlaceholderText("Motorizare (optional)")
        self.combustibil_in = QComboBox()
        self.combustibil_in.addItems(["BENZINA", "MOTORINA", "GPL", "HIBRID", "ELECTRIC"])
        self.an_in = QLineEdit()
        self.an_in.setPlaceholderText("An fabricatie")
        self.an_in.setMaximumWidth(110)
        self.norma_in = QComboBox()
        self.norma_in.addItems(["", "Euro 1", "Euro 2", "Euro 3", "Euro 4", "Euro 5", "Euro 6"])
        add_vehicul_btn = QPushButton("Adauga vehicul la clientul selectat")
        add_vehicul_btn.clicked.connect(self.add_vehicul)
        rand2.addWidget(self.motor_in, 1)
        rand2.addWidget(self.combustibil_in)
        rand2.addWidget(self.an_in)
        rand2.addWidget(QLabel("Norma:"))
        rand2.addWidget(self.norma_in)
        rand2.addWidget(add_vehicul_btn)
        layout.addLayout(rand2)

        self.setLayout(layout)
        self.load_clienti()

    # ------------------------------------------------------------- clienti
    def _client_selectat(self):
        randuri = self.table.selectionModel().selectedRows()
        if not randuri:
            return None
        r = randuri[0].row()
        return int(self.table.item(r, 0).text()), f"{self.table.item(r, 1).text()} {self.table.item(r, 2).text()}"

    def load_clienti(self, selecteaza=None):
        text = self.cauta_in.text().strip()
        try:
            clienti = api.get("/clienti", params={"search": text} if text else None)
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return

        self.table.blockSignals(True)
        umple_tabel(self.table, [[c["id_client"], c["nume"], c["prenume"], c["telefon"], c["email"]]
                                 for c in clienti])
        self.table.clearSelection()
        if selecteaza is not None:
            for r in range(self.table.rowCount()):
                if self.table.item(r, 0).text() == str(selecteaza):
                    self.table.selectRow(r)
                    break
        self.table.blockSignals(False)
        self.load_vehicule()

    def add_client(self):
        nume = self.nume_in.text().strip()
        prenume = self.prenume_in.text().strip()
        tel = self.tel_in.text().strip()
        if not nume or not prenume or not tel:
            QMessageBox.warning(self, "Atentie", "Completati nume, prenume si telefon")
            return

        payload = {"nume": nume, "prenume": prenume, "telefon": tel,
                   "email": self.email_in.text().strip() or None}
        try:
            nou = api.post("/clienti", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return

        for w in (self.nume_in, self.prenume_in, self.tel_in, self.email_in, self.cauta_in):
            w.clear()
        self.load_clienti(selecteaza=nou["id_client"])   # il selectam, ca sa-i putem adauga vehicule

    # ------------------------------------------------------------ vehicule
    def load_vehicule(self):
        sel = self._client_selectat()
        if sel is None:
            self.titlu_vehicule.setText("<b>Vehicule</b> - selectati un client")
            self.table_vehicule.setRowCount(0)
            return

        self.titlu_vehicule.setText(f"<b>Vehiculele clientului:</b> {sel[1]}")
        try:
            vehicule = api.get("/vehicule", params={"id_client": sel[0]})
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return
        umple_tabel(self.table_vehicule, [
            [v["id_vehicul"], v["nr_inmatriculare"], v["marca"], v["model"], v["motorizare"],
             v["combustibil"], v["an_fabricatie"], v["norma_poluare"], v["serie_sasiu"]]
            for v in vehicule
        ])

    def arata_istoric(self):
        randuri = self.table_vehicule.selectionModel().selectedRows()
        if not randuri:
            QMessageBox.warning(self, "Atentie", "Selectati un vehicul din tabel")
            return
        r = randuri[0].row()
        IstoricDialog(int(self.table_vehicule.item(r, 0).text()),
                      self.table_vehicule.item(r, 1).text(), self).exec()

    def add_vehicul(self):
        sel = self._client_selectat()
        if sel is None:
            QMessageBox.warning(self, "Atentie", "Selectati mai intai clientul din tabel")
            return

        serie = self.serie_in.text().strip().upper()
        nr = self.nr_in.text().strip().upper()
        marca = self.marca_in.text().strip()
        model = self.model_in.text().strip()
        if len(serie) != 17:
            QMessageBox.warning(self, "Atentie", "Seria de sasiu trebuie sa aiba exact 17 caractere")
            return
        if not nr or not marca or not model:
            QMessageBox.warning(self, "Atentie", "Completati nr. de inmatriculare, marca si modelul")
            return
        try:
            an = int(self.an_in.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Atentie", "Anul de fabricatie trebuie sa fie un numar")
            return

        payload = {
            "serie_sasiu": serie,
            "nr_inmatriculare": nr,
            "marca": marca,
            "model": model,
            "motorizare": self.motor_in.text().strip() or None,
            "combustibil": self.combustibil_in.currentText(),
            "an_fabricatie": an,
            "norma_poluare": self.norma_in.currentText() or None,
            "id_client": sel[0],
        }
        try:
            api.post("/vehicule", json=payload)
        except ApiError as e:
            QMessageBox.critical(self, "Eroare", str(e))
            return

        for w in (self.serie_in, self.nr_in, self.marca_in, self.model_in, self.motor_in, self.an_in):
            w.clear()
        self.norma_in.setCurrentIndex(0)
        self.load_vehicule()
