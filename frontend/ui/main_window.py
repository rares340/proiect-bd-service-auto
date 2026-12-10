from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTabWidget
)

from session import UserSession
from ui.expirari_widget import ExpirariWidget
from ui.tabs.clienti_tab import ClientiTab
from ui.tabs.programari_tab import ProgramariTab
from ui.tabs.comenzi_tab import ComenziTab
from ui.tabs.piese_tab import PieseTab
from ui.tabs.rapoarte_tab import RapoarteTab
from ui.tabs.ai_tab import AiTab
from ui.tabs.itp_tab import ItpTab
from ui.tabs.utilizatori_tab import UtilizatoriTab
from ui.tabs.angajati_tab import AngajatiTab
from ui.tabs.catalog_tab import CatalogTab


class MainWindow(QMainWindow):
    def __init__(self, on_logout):
        super().__init__()
        self.on_logout = on_logout
        self.session = UserSession.get_instance()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Service Auto & ITP")
        self.resize(900, 650)

        central_widget = QWidget()
        main_layout = QVBoxLayout()

        header_layout = QHBoxLayout()
        conex_info = f"Logat ca: <b>{self.session.nume_utilizator}</b> | Rol: <b>{self.session.rol}</b>"
        welcome_lbl = QLabel(conex_info)
        logout_btn = QPushButton("Deconectare")
        logout_btn.clicked.connect(self.logout)
        header_layout.addWidget(welcome_lbl)
        header_layout.addStretch()
        header_layout.addWidget(logout_btn)
        main_layout.addLayout(header_layout)

        # Tab-urile depind de rol (CNF1): ce nu ai voie sa faci nu apare.
        self.tabs = QTabWidget()
        rol = self.session.rol
        if rol == "OPERATOR":
            self.tabs.addTab(ClientiTab(), "Clienti & Vehicule")
            self.tabs.addTab(ProgramariTab(), "Programari")
            self.tabs.addTab(ComenziTab(), "Comenzi")
            self.tabs.addTab(PieseTab(), "Piese & Stoc")
            self.tabs.addTab(ExpirariWidget(), "ITP expirari")
            self.tabs.addTab(RapoarteTab(), "Rapoarte")
            self.tabs.addTab(AiTab(), "Diagnoza AI")
        elif rol == "INSPECTOR":
            self.tabs.addTab(ItpTab(), "Statie ITP")
        else:  # ADMINISTRATOR
            self.tabs.addTab(UtilizatoriTab(), "Utilizatori")
            self.tabs.addTab(AngajatiTab(), "Angajati & Statistici")
            self.tabs.addTab(CatalogTab(), "Catalog lucrari")

        main_layout.addWidget(self.tabs)
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

    def logout(self):
        self.session.clear()
        # Deschidem login-ul INAINTE de a inchide aceasta fereastra, ca aplicatia
        # sa nu se opreasca (Qt iese cand se inchide ultima fereastra).
        self.on_logout()
        self.close()
