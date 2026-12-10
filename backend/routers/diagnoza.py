import sys
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status

# Adaugam radacina proiectului in sys.path pentru a putea importa ai.predictie
ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ai.predictie import antreneaza_model, genereaza_recomandare
from db import get_db
from security import require_role

router = APIRouter(prefix="/api/diagnoza", tags=["Diagnoza AI"])


@router.post("/reantreneaza")
def reantreneaza(
    conn=Depends(get_db),
    user=Depends(require_role("ADMINISTRATOR", "OPERATOR")),
):
    try:
        return antreneaza_model(conn)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{id_vehicul}")
def ruleaza_diagnoza(
    id_vehicul: int,
    conn=Depends(get_db),
    user=Depends(require_role("OPERATOR", "ADMINISTRATOR")),
):
    try:
        recomandare = genereaza_recomandare(conn, id_vehicul)
    except LookupError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    return {"recomandare": recomandare}