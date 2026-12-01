from typing import List, Optional
import psycopg
from fastapi import APIRouter, Depends, HTTPException, status
from db import get_db
from schemas import VehiculCreate, VehiculResponse
from security import require_role

router = APIRouter(prefix="/api/vehicule", tags=["Vehicule"])


@router.get("", response_model=List[VehiculResponse],
            dependencies=[Depends(require_role("OPERATOR", "INSPECTOR"))])
def get_vehicule(
    id_client: Optional[int] = None,
    nr_inmatriculare: Optional[str] = None,
    conn=Depends(get_db),
):
    with conn.cursor() as cur:
        if id_client:
            cur.execute("SELECT * FROM vehicul WHERE id_client = %s ORDER BY id_vehicul", (id_client,))
        elif nr_inmatriculare:
            cur.execute(
                "SELECT * FROM vehicul WHERE nr_inmatriculare ILIKE %s ORDER BY id_vehicul",
                (f"%{nr_inmatriculare}%",),
            )
        else:
            cur.execute("SELECT * FROM vehicul ORDER BY id_vehicul")
        return cur.fetchall()


@router.post("", response_model=VehiculResponse, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_role("OPERATOR"))])
def create_vehicul(vehicul: VehiculCreate, conn=Depends(get_db)):
    with conn.cursor() as cur:
        try:
            cur.execute(
                """
                INSERT INTO vehicul (serie_sasiu, nr_inmatriculare, marca, model, motorizare,
                                     combustibil, an_fabricatie, norma_poluare, id_client)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING *
                """,
                (
                    vehicul.serie_sasiu, vehicul.nr_inmatriculare, vehicul.marca,
                    vehicul.model, vehicul.motorizare, vehicul.combustibil,
                    vehicul.an_fabricatie, vehicul.norma_poluare, vehicul.id_client,
                ),
            )
            new_vehicul = cur.fetchone()
            conn.commit()
            return new_vehicul
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="exista deja un vehicul inregistrat cu aceasta serie de sasiu sau numar de inmatriculare",
            )

@router.get("/{id_vehicul}/istoric",
            dependencies=[Depends(require_role("OPERATOR", "INSPECTOR"))])
def get_istoric_vehicul(id_vehicul: int, conn=Depends(get_db)):
    """Comenzi, inspectii ITP si programari ale vehiculului, din v_istoric_vehicul."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT data_eveniment, tip, id_referinta, descriere
            FROM v_istoric_vehicul
            WHERE id_vehicul = %s
            ORDER BY data_eveniment DESC, tip
            """,
            (id_vehicul,),
        )
        return cur.fetchall()