-- =====================================================================
--  populare.sql - date de test pentru service auto & ITP
--  Ruleaza DUPA tabele_service.sql si logica_db.sql. O singura data.
--  Datele sunt relative la data curenta (current_date).
-- =====================================================================
BEGIN;

-- ---------------------------------------------------------------------
-- 1. DATE DE BAZA
-- ---------------------------------------------------------------------
INSERT INTO angajat (nume, functie, tarif_orar)
SELECT v.nume, v.functie, v.tarif
FROM (VALUES
    ('Mihai Pop',      'MECANIC',   60.00),
    ('Andrei Muresan', 'MECANIC',   55.00),
    ('Vasile Rus',     'MECANIC',   65.00),
    ('Cristian Toma',  'MECANIC',   70.00),
    ('Elena Ionescu',  'OPERATOR',  NULL),
    ('Radu Dumitru',   'OPERATOR',  NULL),
    ('Ana Marin',      'INSPECTOR', NULL),
    ('Paul Stan',      'INSPECTOR', NULL)
) AS v(nume, functie, tarif)
WHERE NOT EXISTS (
    SELECT 1 FROM angajat a WHERE a.nume = v.nume AND a.functie = v.functie
);

INSERT INTO furnizor (denumire, cui, telefon) VALUES
    ('Auto Parts Nord SRL',   'RO10000001', '0262111001'),
    ('Euro Piese Service SA', 'RO10000002', '0262111002'),
    ('Moto Tech Import SRL',  'RO10000003', '0264111003'),
    ('Lubrifiant Total SRL',  'RO10000004', '0264111004')
ON CONFLICT (cui) DO NOTHING;

INSERT INTO lucrare_catalog (denumire, durata_ore) VALUES
    ('Schimb ulei si filtre',          1.00),
    ('Schimb placute frana',           1.50),
    ('Schimb discuri frana',           2.00),
    ('Diagnoza computerizata',         0.75),
    ('Schimb curea distributie',       4.00),
    ('Montaj si echilibrare anvelope', 1.00),
    ('Reglare geometrie roti',         1.50),
    ('Schimb kit ambreiaj',            5.00),
    ('Revizie completa',               3.00),
    ('Schimb amortizoare',             2.50)
ON CONFLICT (denumire) DO NOTHING;

INSERT INTO piesa (cod, denumire, categorie, pret_vanzare, stoc_curent, prag_minim, id_furnizor)
SELECT p.cod, p.denumire, p.categorie, p.pret, p.stoc, p.prag, f.id_furnizor
FROM (VALUES
    ('SD-101', 'Filtru ulei',                  'FILTRE',     42.00, 120, 10, 'RO10000001'),
    ('SD-102', 'Filtru aer',                   'FILTRE',     55.00, 100, 10, 'RO10000001'),
    ('SD-103', 'Filtru combustibil',           'FILTRE',     68.00,  90,  8, 'RO10000001'),
    ('SD-104', 'Filtru habitaclu',             'FILTRE',     49.00,  90,  8, 'RO10000001'),
    ('SD-201', 'Placute frana fata',           'FRANE',     165.00,  80,  8, 'RO10000002'),
    ('SD-202', 'Discuri frana fata (set)',     'FRANE',     320.00,  60,  6, 'RO10000002'),
    ('SD-203', 'Lichid de frana DOT4 1L',      'FRANE',      38.00, 100, 10, 'RO10000004'),
    ('SD-301', 'Ulei motor 5W30 5L',           'ULEIURI',   215.00, 110, 12, 'RO10000004'),
    ('SD-302', 'Ulei cutie 75W80 1L',          'ULEIURI',    72.00,  70,  6, 'RO10000004'),
    ('SD-401', 'Kit curea distributie',        'MOTOR',     480.00,  50,  5, 'RO10000002'),
    ('SD-402', 'Bujii (set 4)',                'MOTOR',     140.00,  70,  6, 'RO10000002'),
    ('SD-403', 'Pompa apa',                    'MOTOR',     260.00,  40,  4, 'RO10000002'),
    ('SD-501', 'Amortizor fata',               'SUSPENSIE', 290.00,  60,  6, 'RO10000003'),
    ('SD-502', 'Bieleta directie',             'SUSPENSIE',  85.00,  80,  8, 'RO10000003'),
    ('SD-503', 'Rulment roata',                'SUSPENSIE', 130.00,  70,  6, 'RO10000003'),
    ('SD-601', 'Kit ambreiaj',                 'TRANSMISIE',950.00,  30,  3, 'RO10000003'),
    ('SD-701', 'Acumulator 60Ah',              'ELECTRIC',  420.00,  40,  4, 'RO10000001'),
    ('SD-702', 'Alternator',                   'ELECTRIC',  690.00,  25,  3, 'RO10000001'),
    ('SD-703', 'Bec far H7',                   'ELECTRIC',   22.00, 150, 15, 'RO10000001'),
    -- piese cu stoc care NU se folosesc niciodata (pentru raportul "fara rulaj")
    ('SD-901', 'Turbina model vechi',          'MOTOR',    2400.00,   6,  1, 'RO10000002'),
    ('SD-902', 'Kit distributie model vechi',  'MOTOR',     390.00,   8,  2, 'RO10000002'),
    ('SD-903', 'Radiator aer conditionat',     'ELECTRIC',  780.00,   5,  1, 'RO10000001')
) AS p(cod, denumire, categorie, pret, stoc, prag, cui)
JOIN furnizor f ON f.cui = p.cui
ON CONFLICT (cod) DO NOTHING;

INSERT INTO client (nume, prenume, telefon, email)
SELECT v.nume, v.prenume, v.telefon, v.email
FROM (VALUES
    ('Popescu',    'Ion',      '0740100001', 'ion.popescu@example.com'),
    ('Ionescu',    'Maria',    '0740100002', 'maria.ionescu@example.com'),
    ('Pop',        'Andrei',   '0740100003', NULL),
    ('Muresan',    'Ioana',    '0740100004', 'ioana.muresan@example.com'),
    ('Rus',        'Vasile',   '0740100005', NULL),
    ('Toma',       'Elena',    '0740100006', 'elena.toma@example.com'),
    ('Dumitru',    'Cristian', '0740100007', NULL),
    ('Marin',      'Ana',      '0740100008', 'ana.marin@example.com'),
    ('Stan',       'Paul',     '0740100009', NULL),
    ('Georgescu',  'Mihai',    '0740100010', 'mihai.georgescu@example.com'),
    ('Constantin', 'Laura',    '0740100011', NULL),
    ('Radu',       'Bogdan',   '0740100012', 'bogdan.radu@example.com')
) AS v(nume, prenume, telefon, email)
WHERE NOT EXISTS (SELECT 1 FROM client c WHERE c.telefon = v.telefon);

-- Seria de sasiu = 'SEEDVIN' + 10 cifre = exact 17 caractere.
-- Anul fabricatiei este relativ la anul curent (min. 3 ani vechime).
INSERT INTO vehicul (serie_sasiu, nr_inmatriculare, marca, model, motorizare,
                     combustibil, an_fabricatie, norma_poluare, id_client)
SELECT 'SEEDVIN' || lpad(v.n::text, 10, '0'),
       v.nr, v.marca, v.model, v.motor, v.comb,
       extract(year from current_date)::int - v.varsta,
       v.norma, c.id_client
FROM (VALUES
    (1,  'MM01SEA', 'Dacia',         'Logan',    '1.5 dCi',    'MOTORINA',  7, 'Euro 5', '0740100001'),
    (2,  'MM02SEA', 'Dacia',         'Duster',   '1.0 TCe',    'BENZINA',   3, 'Euro 6', '0740100002'),
    (3,  'MM03SEA', 'Volkswagen',    'Golf',     '2.0 TDI',    'MOTORINA',  9, 'Euro 5', '0740100003'),
    (4,  'MM04SEA', 'Volkswagen',    'Passat',   '2.0 TDI',    'MOTORINA', 12, 'Euro 5', '0740100004'),
    (5,  'MM05SEA', 'Renault',       'Clio',     '1.2 16V',    'BENZINA',   5, 'Euro 6', '0740100005'),
    (6,  'MM06SEA', 'Ford',          'Focus',    '1.6 TDCi',   'MOTORINA', 10, 'Euro 5', '0740100006'),
    (7,  'MM07SEA', 'Opel',          'Astra',    '1.6',        'BENZINA',   8, 'Euro 5', '0740100007'),
    (8,  'MM08SEA', 'Skoda',         'Octavia',  '1.6 TDI',    'MOTORINA',  6, 'Euro 6', '0740100008'),
    (9,  'MM09SEA', 'Toyota',        'Yaris',    '1.5 Hybrid', 'HIBRID',    4, 'Euro 6', '0740100009'),
    (10, 'MM10DMO', 'BMW',           'Seria 3',  '2.0d',       'MOTORINA', 16, 'Euro 4', '0740100010'),
    (11, 'MM11DMO', 'Audi',          'A4',       '1.9 TDI',    'MOTORINA', 18, 'Euro 3', '0740100011'),
    (12, 'MM12DMO', 'Hyundai',       'i30',      '1.4',        'BENZINA',   5, 'Euro 6', '0740100012'),
    (13, 'MM13SEA', 'Tesla',         'Model 3',  'Electric',   'ELECTRIC',  3, NULL,     '0740100001'),
    (14, 'MM14SEA', 'Dacia',         'Sandero',  '1.0 GPL',    'GPL',       6, 'Euro 6', '0740100002'),
    (15, 'MM15SEA', 'Mercedes-Benz', 'C 220',    '2.2 CDI',    'MOTORINA', 14, 'Euro 5', '0740100005'),
    (16, 'MM16SEA', 'Peugeot',       '308',      '1.6 HDi',    'MOTORINA', 11, 'Euro 5', '0740100009')
) AS v(n, nr, marca, model, motor, comb, varsta, norma, tel)
JOIN client c ON c.telefon = v.tel
ON CONFLICT DO NOTHING;


-- ---------------------------------------------------------------------
-- 2. ACTIVITATE: comenzi, lucrari, piese, programari, inspectii ITP
-- ---------------------------------------------------------------------
DO $$
DECLARE
    v_reclamatii  text[] := ARRAY['Zgomot la frane', 'Schimb ulei si filtre', 'Motorul merge neregulat',
                                  'Revizie periodica', 'Vibratii la volan', 'Becuri arse',
                                  'Lumina motor aprinsa', 'Pierdere de lichid', 'Zgomot la suspensie'];
    v_veh         integer[];
    v_op          integer[];
    v_mec         integer[];
    v_insp        integer[];
    v_cat         integer[];
    v_piese_toate integer[];
    v_piese_vechi integer[];
    v_piese_noi   integer[];
    v_pool        integer[];
    v_id_veh      integer;
    v_an          integer;
    v_age         integer;
    v_comb        text;
    v_nr          text;
    v_vechime     integer;
    v_data        date;
    v_com         integer;
    v_cat_id      integer;
    v_cat_prima   integer;
    v_durata      numeric;
    v_piesa       integer;
    v_tinta       text;
    v_reclam      text;
    n             integer;
    v_last        date;
    v_d           date;
    v_km          integer;
    v_rez         text;
    v_co          numeric;
    v_fr          numeric;
BEGIN
    PERFORM setseed(0.42);   -- rezultate repetabile

    SELECT array_agg(id_vehicul ORDER BY id_vehicul) INTO v_veh
        FROM vehicul WHERE serie_sasiu LIKE 'SEEDVIN%';
    SELECT array_agg(id_angajat ORDER BY id_angajat) INTO v_op
        FROM angajat WHERE functie = 'OPERATOR';
    SELECT array_agg(id_angajat ORDER BY id_angajat) INTO v_mec
        FROM angajat WHERE functie = 'MECANIC' AND tarif_orar IS NOT NULL;
    SELECT array_agg(id_angajat ORDER BY id_angajat) INTO v_insp
        FROM angajat WHERE functie = 'INSPECTOR';
    SELECT array_agg(id_lucrare_catalog ORDER BY id_lucrare_catalog) INTO v_cat
        FROM lucrare_catalog;

    -- piesele "active" (SD-901..903 raman nefolosite)
    SELECT array_agg(id_piesa ORDER BY id_piesa) INTO v_piese_toate
        FROM piesa WHERE cod LIKE 'SD-%' AND cod NOT IN ('SD-901', 'SD-902', 'SD-903');
    -- vehiculele vechi au mai des probleme de suspensie, frane, electrice, transmisie
    SELECT array_agg(id_piesa ORDER BY id_piesa) INTO v_piese_vechi
        FROM piesa WHERE cod LIKE 'SD-%' AND cod NOT IN ('SD-901', 'SD-902', 'SD-903')
          AND categorie IN ('SUSPENSIE', 'FRANE', 'TRANSMISIE', 'ELECTRIC');
    -- cele noi: intretinere curenta
    SELECT array_agg(id_piesa ORDER BY id_piesa) INTO v_piese_noi
        FROM piesa WHERE cod LIKE 'SD-%' AND cod NOT IN ('SD-901', 'SD-902', 'SD-903')
          AND categorie IN ('FILTRE', 'ULEIURI', 'FRANE', 'MOTOR');

    IF v_veh IS NULL OR v_op IS NULL OR v_mec IS NULL OR v_insp IS NULL
       OR v_cat IS NULL OR v_piese_toate IS NULL THEN
        RAISE EXCEPTION 'Lipsesc datele de baza; rulati mai intai sectiunea 1 din script';
    END IF;

    -- ---------------- COMENZI (63 istorice + 8 recente) ----------------
    FOR i IN 1..71 LOOP
        v_id_veh := v_veh[1 + floor(random() * array_length(v_veh, 1))::int];
        SELECT an_fabricatie INTO v_an FROM vehicul WHERE id_vehicul = v_id_veh;

        IF i <= 63 THEN
            v_data  := current_date - (21 + floor(random() * 330))::int;
            v_tinta := 'PREDATA';
        ELSE
            v_data  := current_date - floor(random() * 15)::int;
            v_tinta := (ARRAY['DESCHISA', 'IN_LUCRU', 'IN_LUCRU', 'FINALIZATA'])[1 + floor(random() * 4)::int];
        END IF;

        v_vechime := GREATEST(0, extract(year from v_data)::int - v_an);
        v_reclam  := v_reclamatii[1 + floor(random() * array_length(v_reclamatii, 1))::int];

        INSERT INTO comanda_reparatie (data_intrare, km_intrare, reclamatie, id_vehicul, id_operator)
        VALUES (v_data,
                GREATEST(5000, v_vechime * 14000 + floor(random() * 9000)::int),
                v_reclam,
                v_id_veh,
                v_op[1 + floor(random() * array_length(v_op, 1))::int])
        RETURNING id_comanda INTO v_com;

        -- lucrari efectuate (1-3); tariful il pune triggerul
        v_cat_prima := NULL;
        FOR j IN 1..(1 + floor(random() * 3)::int) LOOP
            v_cat_id := v_cat[1 + floor(random() * array_length(v_cat, 1))::int];
            IF v_cat_prima IS NULL THEN
                v_cat_prima := v_cat_id;
            END IF;
            SELECT durata_ore INTO v_durata FROM lucrare_catalog WHERE id_lucrare_catalog = v_cat_id;

            INSERT INTO lucrare_efectuata (post_lucru, ore_lucrate, tarif_orar_aplicat,
                                           id_comanda, id_mecanic, id_lucrare_catalog)
            VALUES ('Post ' || (1 + floor(random() * 3)::int),
                    round((v_durata * (0.8 + random() * 0.6))::numeric, 2),
                    NULL,
                    v_com,
                    v_mec[1 + floor(random() * array_length(v_mec, 1))::int],
                    v_cat_id);
        END LOOP;

        -- piese (0-3 linii); pretul si stocul le trateaza triggerele
        FOR j IN 1..floor(random() * 4)::int LOOP
            IF random() < 0.8 THEN
                IF v_vechime >= 10 THEN
                    v_pool := v_piese_vechi;
                ELSE
                    v_pool := v_piese_noi;
                END IF;
            ELSE
                v_pool := v_piese_toate;
            END IF;
            v_piesa := v_pool[1 + floor(random() * array_length(v_pool, 1))::int];

            BEGIN
                INSERT INTO piesa_comanda (id_comanda, id_piesa, cantitate, pret_unitar_aplicat)
                VALUES (v_com, v_piesa, 1 + floor(random() * 3)::int, NULL)
                ON CONFLICT (id_comanda, id_piesa)
                DO UPDATE SET cantitate = piesa_comanda.cantitate + EXCLUDED.cantitate;
            EXCEPTION WHEN raise_exception THEN
                NULL;   -- stoc insuficient: sarim peste piesa
            END;
        END LOOP;

        -- cam o treime dintre comenzi vin dintr-o programare onorata
        IF random() < 0.3 THEN
            INSERT INTO programare (data_programare, durata_estimata_ore, descriere_problema,
                                    status, id_vehicul, id_lucrare_catalog, id_comanda)
            SELECT v_data + time '09:00', lc.durata_ore, v_reclam,
                   'ONORATA', v_id_veh, lc.id_lucrare_catalog, v_com
            FROM lucrare_catalog lc
            WHERE lc.id_lucrare_catalog = v_cat_prima;
        END IF;

        -- statusul avanseaza pe rand (triggerul accepta doar tranzitiile valide)
        IF v_tinta IN ('IN_LUCRU', 'FINALIZATA', 'PREDATA') THEN
            UPDATE comanda_reparatie SET status = 'IN_LUCRU' WHERE id_comanda = v_com;
        END IF;
        IF v_tinta IN ('FINALIZATA', 'PREDATA') THEN
            UPDATE comanda_reparatie SET status = 'FINALIZATA' WHERE id_comanda = v_com;
        END IF;
        IF v_tinta = 'PREDATA' THEN
            UPDATE comanda_reparatie
            SET status = 'PREDATA', data_predare = v_data + floor(random() * 4)::int
            WHERE id_comanda = v_com;
        END IF;
    END LOOP;

    -- ---------------- PROGRAMARI neonorate (istoric) ----------------
    FOR i IN 1..6 LOOP
        INSERT INTO programare (data_programare, durata_estimata_ore, descriere_problema,
                                status, id_vehicul, id_lucrare_catalog)
        VALUES (current_date - (5 + floor(random() * 120))::int + time '10:00',
                1.5,
                'Programare neonorata',
                CASE WHEN i % 2 = 0 THEN 'ANULATA' ELSE 'NEPREZENTAT' END,
                v_veh[1 + floor(random() * array_length(v_veh, 1))::int],
                v_cat[1 + floor(random() * array_length(v_cat, 1))::int]);
    END LOOP;

    -- ---------------- PROGRAMARI viitoare (3 pe zi, in sloturi de 2 ore) ----------------
    FOR i IN 1..9 LOOP
        BEGIN
            INSERT INTO programare (data_programare, durata_estimata_ore, descriere_problema,
                                    id_vehicul, id_lucrare_catalog)
            VALUES (current_date + (1 + (i - 1) / 3) + time '08:00' + ((i - 1) % 3) * interval '2 hours',
                    1.5,
                    'Programare de test',
                    v_veh[1 + floor(random() * array_length(v_veh, 1))::int],
                    v_cat[1 + floor(random() * array_length(v_cat, 1))::int]);
        EXCEPTION WHEN raise_exception THEN
            NULL;   -- daca ai deja programari care ocupa elevatoarele, sarim peste
        END;
    END LOOP;

    -- doua programari suprapuse maine, ca la ora 09:00 sa nu mai fie elevator liber
    FOR i IN 0..1 LOOP
        BEGIN
            INSERT INTO programare (data_programare, durata_estimata_ore, descriere_problema,
                                    id_vehicul, id_lucrare_catalog)
            VALUES (current_date + 1 + time '08:30' + i * interval '30 minutes',
                    1.5,
                    'Programare suprapusa de test',
                    v_veh[1 + floor(random() * array_length(v_veh, 1))::int],
                    v_cat[1 + floor(random() * array_length(v_cat, 1))::int]);
        EXCEPTION WHEN raise_exception THEN
            NULL;
        END;
    END LOOP;

    -- ---------------- INSPECTII ITP ----------------
    -- Vehiculele MM10DMO, MM11DMO, MM12DMO primesc inspectii speciale (mai jos);
    -- ~12% dintre celelalte raman neinspectate.
    FOREACH v_id_veh IN ARRAY v_veh LOOP
        SELECT an_fabricatie, combustibil, nr_inmatriculare
          INTO v_an, v_comb, v_nr
          FROM vehicul WHERE id_vehicul = v_id_veh;

        CONTINUE WHEN v_nr IN ('MM10DMO', 'MM11DMO', 'MM12DMO') OR random() < 0.12;

        v_age := extract(year from current_date)::int - v_an;
        n := CASE WHEN v_age >= 8 THEN 1 + floor(random() * 3)::int
                  WHEN v_age >= 4 THEN 1 + floor(random() * 2)::int
                  ELSE 1 END;
        v_last := current_date - (20 + floor(random() * 280))::int;

        FOR k IN 1..n LOOP
            v_d  := v_last - ((n - k) * 730 + floor(random() * 40)::int);
            v_km := GREATEST(1000, GREATEST(0, extract(year from v_d)::int - v_an) * 14000
                                   + floor(random() * 6000)::int);

            IF random() < 0.18 THEN
                v_rez := 'RESPINS';
                IF v_comb = 'ELECTRIC' OR random() < 0.5 THEN
                    v_fr := round((35 + random() * 14)::numeric, 2);          -- frane sub 50
                    v_co := CASE WHEN v_comb = 'ELECTRIC' THEN NULL
                                 ELSE round((0.3 + random() * 2.0)::numeric, 3) END;
                ELSE
                    v_fr := round((55 + random() * 30)::numeric, 2);
                    v_co := round((3.8 + random() * 2.4)::numeric, 3);        -- CO peste 3.5
                END IF;
            ELSE
                v_rez := 'ADMIS';
                v_fr  := round((55 + random() * 30)::numeric, 2);
                v_co  := CASE WHEN v_comb = 'ELECTRIC' THEN NULL
                              ELSE round((0.2 + random() * 2.3)::numeric, 3) END;
            END IF;

            INSERT INTO inspectie_itp (data_inspectie, km, emisii_co, eficienta_franare, convergenta,
                                       rezultat, id_vehicul, id_inspector)
            VALUES (v_d, v_km, v_co, v_fr, round((random() * 2 - 1)::numeric, 2), v_rez, v_id_veh,
                    v_insp[1 + floor(random() * array_length(v_insp, 1))::int]);

            -- dupa un RESPINS, vehiculul revine peste 5 zile si este admis
            IF v_rez = 'RESPINS' THEN
                INSERT INTO inspectie_itp (data_inspectie, km, emisii_co, eficienta_franare, convergenta,
                                           rezultat, id_vehicul, id_inspector)
                VALUES (v_d + 5, v_km,
                        CASE WHEN v_comb = 'ELECTRIC' THEN NULL
                             ELSE round((0.3 + random() * 1.5)::numeric, 3) END,
                        round((60 + random() * 20)::numeric, 2),
                        round((random() * 2 - 1)::numeric, 2),
                        'ADMIS', v_id_veh,
                        v_insp[1 + floor(random() * array_length(v_insp, 1))::int]);
            END IF;
        END LOOP;
    END LOOP;

    -- inspectii speciale, pentru lista "ITP care expira":
    --   MM10DMO (16 ani, valabilitate 1 an)  -> expira peste ~25 de zile
    --   MM11DMO (18 ani, valabilitate 1 an)  -> a expirat acum ~35 de zile
    --   MM12DMO (prima inspectie, 3 ani)     -> expira peste 14 zile
    INSERT INTO inspectie_itp (data_inspectie, km, emisii_co, eficienta_franare, convergenta,
                               rezultat, id_vehicul, id_inspector)
    SELECT d.dt, d.km, 1.2, 68.00, 0.10, 'ADMIS', v.id_vehicul, v_insp[1]
    FROM (VALUES
        ('MM10DMO', current_date - 340,                                    210000),
        ('MM11DMO', current_date - 400,                                    260000),
        ('MM12DMO', (current_date - interval '3 years')::date + 14,         90000)
    ) AS d(nr, dt, km)
    JOIN vehicul v ON v.nr_inmatriculare = d.nr;

    RAISE NOTICE 'Populare terminata.';
END $$;


-- ---------------------------------------------------------------------
-- 3. STOCURI MICI, pentru alertele "sub prag minim"
-- ---------------------------------------------------------------------
UPDATE piesa SET stoc_curent = 2, prag_minim = 8 WHERE cod = 'SD-203';
UPDATE piesa SET stoc_curent = 1                 WHERE cod = 'SD-402';
UPDATE piesa SET stoc_curent = 0                 WHERE cod = 'SD-703';

COMMIT;


-- ---------------------------------------------------------------------
-- 4. VERIFICARE: cate inregistrari ai in fiecare tabel
-- ---------------------------------------------------------------------
SELECT 'client' AS tabel, COUNT(*) AS randuri FROM client
UNION ALL SELECT 'vehicul',          COUNT(*) FROM vehicul
UNION ALL SELECT 'angajat',          COUNT(*) FROM angajat
UNION ALL SELECT 'piesa',            COUNT(*) FROM piesa
UNION ALL SELECT 'comanda_reparatie',COUNT(*) FROM comanda_reparatie
UNION ALL SELECT 'lucrare_efectuata',COUNT(*) FROM lucrare_efectuata
UNION ALL SELECT 'piesa_comanda',    COUNT(*) FROM piesa_comanda
UNION ALL SELECT 'programare',       COUNT(*) FROM programare
UNION ALL SELECT 'inspectie_itp',    COUNT(*) FROM inspectie_itp;