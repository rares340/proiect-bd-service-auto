from fastapi import APIRouter, Depends, HTTPException, Query, status

from db import get_db
from schemas import InspectieITPCreate, InspectieITPResponse
from security import require_role

router = APIRouter(prefix="/api/itp", tags=["ITP"])


@router.get("", dependencies=[Depends(require_role("INSPECTOR", "OPERATOR"))])
def get_istoric_itp(id_vehicul: int, conn=Depends(get_db)):
    """Istoricul inspectiilor unui vehicul (CF12)."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT i.id_inspectie, i.data_inspectie, i.km, i.emisii_co, i.eficienta_franare,
                   i.convergenta, i.rezultat, i.data_expirare, a.nume AS inspector
            FROM inspectie_itp i
            JOIN angajat a ON a.id_angajat = i.id_inspector
            WHERE i.id_vehicul = %s
            ORDER BY i.data_inspectie DESC, i.id_inspectie DESC
            """,
            (id_vehicul,),
        )
        return cur.fetchall()


@router.get("/expirari", dependencies=[Depends(require_role("INSPECTOR", "OPERATOR"))])
def get_expirari(zile: int = Query(30, ge=1, le=365), conn=Depends(get_db)):
    """Vehicule al caror ITP expira in urmatoarele `zile` zile sau a expirat deja (CF14)."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id_vehicul, nr_inmatriculare, marca_model, client_nume, client_telefon,
                   data_expirare, zile_ramase, stare
            FROM v_itp_ultima
            WHERE data_expirare IS NOT NULL AND zile_ramase <= %s
            ORDER BY data_expirare
            """,
            (zile,),
        )
        return cur.fetchall()


@router.post("", response_model=InspectieITPResponse, status_code=status.HTTP_201_CREATED)
def register_itp(
    itp: InspectieITPCreate,
    user: dict = Depends(require_role("INSPECTOR")),
    conn=Depends(get_db),
):
    if user["id_angajat"] is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="contul nu are un angajat asociat")

    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO inspectie_itp (km, emisii_co, eficienta_franare, convergenta,
                                       rezultat, id_vehicul, id_inspector)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING *
            """,
            (
                itp.km, itp.emisii_co, itp.eficienta_franare, itp.convergenta,
                itp.rezultat, itp.id_vehicul, user["id_angajat"],
            ),
        )
        new_itp = cur.fetchone()
        conn.commit()
        return new_itp