import sys

from PyQt6.QtWidgets import QApplication

from ui.login_window import LoginWindow
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    ferestre = {}  # pastram referintele, altfel Python le sterge din memorie

    def show_login():
        login = LoginWindow(show_main)
        ferestre["login"] = login
        login.show()

    def show_main():
        principala = MainWindow(on_logout=show_login)
        ferestre["principala"] = principala
        principala.show()
        ferestre["login"].close()

    show_login()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()