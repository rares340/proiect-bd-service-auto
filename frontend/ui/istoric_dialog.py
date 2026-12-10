from PyQt6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QMessageBox

import api
from api import ApiError
from ui.utils import umple_tabel, tabel_simplu


class IstoricDialog(QDialog):
    """Toate evenimentele unui vehicul: comenzi, inspectii ITP, programari."""

    def __init__(self, id_vehicul, nr_inmatriculare, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Istoric vehicul {nr_inmatriculare}")
        self.resize(780, 450)
        layout = QVBoxLayout()
        table = tabel_simplu(["Data", "Tip", "Detalii"])
        layout.addWidget(table)
        inchide_btn = QPushButton("Inchide")
        inchide_btn.clicked.connect(self.accept)
        layout.addWidget(inchide_btn)
        self.setLayout(layout)

        try:
            evenimente = api.get(f"/vehicule/{id_vehicul}/istoric")
        except ApiError as e:
            QMessageBox.warning(self, "Eroare", str(e))
            return

        def data_scurta(text):
            text = text.replace("T", " ")
            return text[:10] if text.endswith("00:00:00") else text[:16]

        umple_tabel(table, [[data_scurta(e["data_eveniment"]), e["tip"], e["descriere"]]
                            for e in evenimente])
