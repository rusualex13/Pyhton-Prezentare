from logic import Camion, Box, valideaza, TipColet
import pandas as pd
import json
import os

FISIER = "date_salvate.json"

def tabel_la_cutii(tabel):
    cutii = []
    avertismente = []
    id_cutie = 1

    for index, rand in tabel.iterrows():

        # Verificăm dacă există date în rând
        if pd.isna(rand["nume"]) or str(rand["nume"]).strip() == "":
            continue

        try:
            bucati = int(rand["bucati"])
            greutate = float(rand["greutate"])
            latime = float(rand["latime"])
            lungime = float(rand["lungime"])
            inaltime = float(rand["inaltime"])
            tip = TipColet(str(rand["tipul"]))
            rotati = bool(rand["rotatii_permise"])
            greutate_max_deasupra = float(rand["greutate_max_deasupra"])
            
            if bucati <= 0:
                raise ValueError("Numărul de bucăți trebuie să fie pozitiv.")

            if min(latime, lungime, inaltime) <= 0:
                raise ValueError("Dimensiunile trebuie să fie pozitive.")

            if greutate < 0:
                raise ValueError("Greutatea nu poate fi negativă.")

            valoare = rand["greutate_max_deasupra"]
            if pd.isna(valoare):
                greutate_max_deasupra = float("inf")
            else:
                greutate_max_deasupra = float(valoare)
            
            if tip == TipColet.FRAGIL:
                    rotati = False
                    greutate_max_deasupra = 0
            # Creăm obiectele Box
            for i in range(bucati):
                cutie = Box(
                    id_cutie,
                    f"{rand['nume']} {i + 1}",
                    greutate,
                    latime,
                    lungime,
                    inaltime,
                    tipul=tip,
                    rotatii_permise=rotati,
                    greutate_max_deasupra=greutate_max_deasupra
                )
                cutii.append(cutie)
                id_cutie += 1

        except (ValueError, TypeError, OverflowError) as eroare:
            avertismente.append(
                f"Rândul {index + 1}: {eroare}"
            )

    return cutii, avertismente

def salveaza_date(camion , tabel):
    date_camion = {
        "Numele" : camion.nume,
        "Latime" : camion.latime,
        "Lungime" : camion.lungime,
        "Inaltime" : camion.inaltime,
        "Greutate" : camion.greutate_max,
    }
    cutii = json.loads(tabel.to_json(orient="records"))
    date = {"camion": date_camion, "cutii": cutii}
    tabel = tabel[tabel["nume"].notna() & (tabel["nume"].astype(str).str.strip() != "")]
    with open(FISIER, "w" , encoding="utf-8") as f:
        json.dump(date , f , ensure_ascii=False , indent=2)

def incarca_date():
    try:
        with open(FISIER, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None