from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from db import get_db
from security import require_role

router = APIRouter(
    prefix="/api/rapoarte",
    tags=["Rapoarte"],
    dependencies=[Depends(require_role("OPERATOR"))],
)


def _verifica_perioada(start: date, end: date):
    if start > end:
        raise HTTPException(400, detail="data de inceput e dupa data de sfarsit")


@router.get("/productivitate")
def raport_productivitate(start: date, end: date, conn=Depends(get_db)):
    """Productivitatea mecanicilor (functie SQL cu RANK() peste venitul din manopera)."""
    _verifica_perioada(start, end)
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM fn_raport_productivitate(%s, %s)", (start, end))
        return cur.fetchall()


@router.get("/profitabilitate")
def raport_profitabilitate(start: date, end: date, conn=Depends(get_db)):
    """Venit si abatere de timp pe tip de lucrare (functie SQL cu GROUP BY / HAVING)."""
    _verifica_perioada(start, end)
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM fn_raport_profitabilitate(%s, %s)", (start, end))
        return cur.fetchall()


@router.get("/piese-fara-rulaj")
def raport_piese_fara_rulaj(luni: int = Query(12, ge=1, le=120), conn=Depends(get_db)):
    """Piese cu stoc care nu au fost folosite in ultimele `luni` luni (functie SQL cu NOT EXISTS)."""
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM fn_piese_fara_rulaj(%s)", (luni,))
        return cur.fetchall()


@router.get("/respingere-itp")
def raport_respingere_itp(start: date, end: date, minim: int = Query(1, ge=1),
                          conn=Depends(get_db)):
    """Rata de respingere ITP pe marca si combustibil."""
    _verifica_perioada(start, end)
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT v.marca,
                   v.combustibil,
                   COUNT(*)                                        AS inspectii,
                   COUNT(*) FILTER (WHERE i.rezultat = 'RESPINS')  AS respinse,
                   ROUND(100.0 * COUNT(*) FILTER (WHERE i.rezultat = 'RESPINS') / COUNT(*), 1)
                                                                   AS rata_respingere,
                   ROUND(AVG(i.eficienta_franare), 1)              AS franare_medie
            FROM inspectie_itp i
            JOIN vehicul v ON v.id_vehicul = i.id_vehicul
            WHERE i.data_inspectie BETWEEN %s AND %s
            GROUP BY v.marca, v.combustibil
            HAVING COUNT(*) >= %s
            ORDER BY rata_respingere DESC, inspectii DESC, v.marca
            """,
            (start, end, minim),
        )
        return cur.fetchall()