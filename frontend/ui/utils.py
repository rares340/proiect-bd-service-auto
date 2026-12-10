"""Functii ajutatoare folosite de mai multe tab-uri."""
from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView


def umple_tabel(table, randuri):
    """Afiseaza o lista de randuri (liste de valori) intr-un QTableWidget."""
    table.setRowCount(len(randuri))
    for r, rand in enumerate(randuri):
        for c, val in enumerate(rand):
            table.setItem(r, c, QTableWidgetItem("" if val is None else str(val)))


def tabel_simplu(coloane):
    table = QTableWidget()
    table.setColumnCount(len(coloane))
    table.setHorizontalHeaderLabels(coloane)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    return table


def lei(valoare):
    return f"{float(valoare or 0):.2f}"
