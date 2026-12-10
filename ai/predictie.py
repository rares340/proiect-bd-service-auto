import os
from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

MODEL_PATH = Path(__file__).resolve().parent / "model_diagnoza.joblib"
ALGORITM_NUME = "RandomForestClassifier"

CATEGORICAL_COLS = ["marca", "model", "combustibil", "motorizare"]
NUMERIC_COLS = ["vechime_ani", "km_intrare", "nr_piese"]


def antreneaza_model(conn) -> dict:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT marca, model, combustibil,
                   COALESCE(motorizare, 'NECUNOSCUT') AS motorizare,
                   vechime_ani, km_intrare, nr_piese, categorie
            FROM v_date_ai
        """)
        rows = cur.fetchall()

    if len(rows) < 5 or len({r["categorie"] for r in rows}) < 2:
        raise ValueError("Date insuficiente in v_date_ai pentru antrenarea modelului.")

    df = pd.DataFrame(rows)
    X = df[CATEGORICAL_COLS + NUMERIC_COLS]
    y = df["categorie"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_COLS),
            ("num", "passthrough", NUMERIC_COLS),
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("prep", preprocessor),
            ("clf", RandomForestClassifier(n_estimators=100, random_state=42)),
        ]
    )

    pipeline.fit(X, y)
    joblib.dump(pipeline, MODEL_PATH)
    return {"status": "antrenat", "esantioane": len(df), "clase": list(pipeline.classes_)}


def _incarca_sau_antreneaza(conn):
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    antreneaza_model(conn)
    return joblib.load(MODEL_PATH)


def _extrage_caracteristici_vehicul(conn, id_vehicul: int) -> pd.DataFrame:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT v.marca,
                   v.model,
                   v.combustibil,
                   COALESCE(v.motorizare, 'NECUNOSCUT') AS motorizare,
                   (EXTRACT(YEAR FROM CURRENT_DATE)::int - v.an_fabricatie) AS vechime_ani,
                   GREATEST(
                       COALESCE((SELECT MAX(km_intrare) FROM comanda_reparatie WHERE id_vehicul = v.id_vehicul), 0),
                       COALESCE((SELECT MAX(km) FROM inspectie_itp WHERE id_vehicul = v.id_vehicul), 0)
                   ) AS km_intrare,
                   COALESCE((SELECT ROUND(AVG(nr_piese))::int FROM v_date_ai WHERE id_vehicul = v.id_vehicul), 1) AS nr_piese
            FROM vehicul v
            WHERE v.id_vehicul = %s
        """, (id_vehicul,))
        vehicul = cur.fetchone()

    if not vehicul:
        raise LookupError(f"Vehiculul cu ID {id_vehicul} nu exista.")

    return pd.DataFrame([vehicul])


def genereaza_recomandare(conn, id_vehicul: int) -> dict:
    X_pred = _extrage_caracteristici_vehicul(conn, id_vehicul)

    try:
        model = _incarca_sau_antreneaza(conn)
        proba = model.predict_proba(X_pred)[0]
        idx_max = proba.argmax()
        categorie = str(model.classes_[idx_max])
        scor_risc = round(float(proba[idx_max]), 3)
        algoritm = ALGORITM_NUME
    except ValueError:
        # Fallback euristic daca baza de date este goala sau are o singura categorie
        km = int(X_pred["km_intrare"].iloc[0])
        vechime = int(X_pred["vechime_ani"].iloc[0])
        if km > 160000:
            categorie, scor_risc = "DISTRIBUTIE", 0.780
        elif km > 90000 or vechime > 8:
            categorie, scor_risc = "FRANE", 0.650
        else:
            categorie, scor_risc = "FILTRE", 0.550
        algoritm = "Euristic-Fallback"

    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO recomandare_diagnoza (categorie, scor_risc, algoritm, id_vehicul)
            VALUES (%s, %s, %s, %s)
            RETURNING id_recomandare, categorie, scor_risc, algoritm, data_generare, id_vehicul
        """, (categorie, scor_risc, algoritm, id_vehicul))
        rec = cur.fetchone()
    conn.commit()

    rec["scor_risc"] = float(rec["scor_risc"])
    return rec