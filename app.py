
from flask import Flask, render_template, jsonify, request
import pandas as pd


app = Flask(__name__)

FILE_EXCEL = "dati/pubblicazioni.xlsx"


def carica_dati():

    colonne = [
        "RESPONSE_STATUS",
        "TIPOLOGIA",
        "AZIENDA",
        "ID_AZIENDA",
        "ID_STRUTTURA",
        "LOCALITY_STRUTTURA",
        "APPLICATIVO",
        "NOME_FORNITORE",
        "CREATED_AT",
        "IDENTIFICATIVO_DOC"
    ]

    df = pd.read_excel(
        FILE_EXCEL,
        usecols=colonne,
        engine="openpyxl"
    )

    df["CREATED_AT"] = pd.to_datetime(
        df["CREATED_AT"],
        errors="coerce"
    )

    df["RESPONSE_STATUS"] = pd.to_numeric(
        df["RESPONSE_STATUS"],
        errors="coerce"
    )

    df["AZIENDA"] = df["AZIENDA"].fillna("Non specificata")
    df["TIPOLOGIA"] = df["TIPOLOGIA"].fillna("Non specificata")
    df["APPLICATIVO"] = df["APPLICATIVO"].fillna("Non specificata")

    return df


# Caricamento iniziale
df = carica_dati()


def applica_filtri():

    dati = df

    azienda = request.args.get("azienda")
    tipologia = request.args.get("tipologia")
    applicativo = request.args.get("applicativo")
    data_inizio = request.args.get("data_inizio")
    data_fine = request.args.get("data_fine")

    if azienda:
        dati = dati[dati["AZIENDA"] == azienda]

    if tipologia:
        dati = dati[dati["TIPOLOGIA"] == tipologia]

    if applicativo:
        dati = dati[dati["APPLICATIVO"] == applicativo]

    if data_inizio:
        dati = dati[
            dati["CREATED_AT"] >= pd.Timestamp(data_inizio)
        ]

    if data_fine:
        fine = pd.Timestamp(data_fine) + pd.Timedelta(days=1)
        dati = dati[dati["CREATED_AT"] < fine]

    return dati


def filtra_documenti():

    dati = df

    ricerca = request.args.get("ricerca", "").strip()
    azienda = request.args.get("azienda")
    status = request.args.get("status")
    tipologia = request.args.get("tipologia")
    applicativo = request.args.get("applicativo")

    # Ricerca per identificativo documento
    if ricerca:
        dati = dati[
            dati["IDENTIFICATIVO_DOC"]
            .astype("string")
            .str.contains(ricerca, case=False, na=False)
        ]

    # Filtro azienda
    if azienda:
        dati = dati[dati["AZIENDA"] == azienda]

    # Filtro codice HTTP
    if status:
        dati = dati[
            dati["RESPONSE_STATUS"] == int(status)
        ]

    # Filtro tipologia
    if tipologia:
        dati = dati[dati["TIPOLOGIA"] == tipologia]

    # Filtro applicativo
    if applicativo:
        dati = dati[dati["APPLICATIVO"] == applicativo]

    return dati

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/dashboard")
def dashboard():

    dati = applica_filtri()

    totale = len(dati)

    successi = int(
        dati["RESPONSE_STATUS"].between(200, 299).sum()
    )

    errori = int(
        dati["RESPONSE_STATUS"].between(400, 599).sum()
    )

    altri = totale - successi - errori

    # Andamento giornaliero
    giornaliero = (
        dati.dropna(subset=["CREATED_AT"])
        .assign(
            GIORNO=lambda x: x["CREATED_AT"].dt.to_period("D")
        )
        .groupby("GIORNO")
        .agg(
            DOCUMENTI=("IDENTIFICATIVO_DOC", "count"),
            SUCCESSI=("RESPONSE_STATUS",
                    lambda x: x.between(200, 299).sum()),
            ERRORI=("RESPONSE_STATUS",
                    lambda x: x.between(400, 599).sum())
        )
        .reset_index()
    )

    giornaliero["GIORNO"] = giornaliero["GIORNO"].astype(str)

    # Documenti per azienda
    aziende = (
        dati.groupby("AZIENDA")
        .size()
        .sort_values(ascending=False)
        .head(15)
    )

    # Documenti per tipologia
    tipologie = (
        dati.groupby("TIPOLOGIA")
        .size()
        .sort_values(ascending=False)
    )

    # Documenti per applicativo
    applicativo = (
        dati.groupby("APPLICATIVO")
        .size()
        .sort_values(ascending=False)
    )

    # Distribuzione degli errori HTTP
    status = (
        dati[dati["RESPONSE_STATUS"].between(400, 599)]
        ["RESPONSE_STATUS"]
        .value_counts()
        .sort_index()
    )

    return jsonify({
        "kpi": {
            "totale": totale,
            "successi": successi,
            "errori": errori,
            "altri": int(altri),
            "percentuale_successo": round(
                successi / totale * 100, 2
            ) if totale else 0
        },
        "giornaliero": {
            "labels": giornaliero["GIORNO"].tolist(),
            "documenti": giornaliero["DOCUMENTI"].tolist(),
            "successi": giornaliero["SUCCESSI"].tolist(),
            "errori": giornaliero["ERRORI"].tolist()
        },
        "aziende": {
            "labels": aziende.index.tolist(),
            "values": aziende.tolist()
        },
        "tipologie": {
            "labels": tipologie.index.tolist(),
            "values": tipologie.tolist()
        },
        "applicativo": {
            "labels": applicativo.index.tolist(),
            "values": applicativo.tolist()
        },
        "status": {
            "labels": status.index.astype(int).astype(str).tolist(),
            "values": status.tolist()
        }
    })


@app.route("/api/filtri")
def filtri():

    return jsonify({
        "aziende": sorted(
            df["AZIENDA"].dropna().unique().tolist()
        ),
        "tipologie": sorted(
            df["TIPOLOGIA"].dropna().unique().tolist()
        ),
        "applicativo": sorted(
            df["APPLICATIVO"].dropna().unique().tolist()
        )
    })


@app.route("/api/documenti")
def documenti():

    dati = filtra_documenti()

    # Paginazione
    pagina = max(1, request.args.get(
        "pagina", 1, type=int
    ))

    per_pagina = 20

    totale = len(dati)

    inizio = (pagina - 1) * per_pagina

    fine = inizio + per_pagina

    risultati = dati.iloc[inizio:fine].copy()

    # Conversione in JSON
    risultati["CREATED_AT"] = (
        risultati["CREATED_AT"]
        .dt.strftime("%d/%m/%Y %H:%M")
        .fillna("")
    )

    risultati["RESPONSE_STATUS"] = (
        risultati["RESPONSE_STATUS"]
        .astype("Int64")
        .astype("string")
        .fillna("")
    )

    colonne = [
        "IDENTIFICATIVO_DOC",
        "CREATED_AT",
        "AZIENDA",
        "TIPOLOGIA",
        "RESPONSE_STATUS",
        "APPLICATIVO",
        "NOME_FORNITORE"
    ]

    records = (
        risultati[colonne]
        .fillna("")
        .to_dict(orient="records")
    )

    return jsonify({
        "documenti": records,
        "totale": totale,
        "pagina": pagina,
        "per_pagina": per_pagina,
        "pagine": (totale + per_pagina - 1)
                   // per_pagina
    })

@app.route("/documenti")
def pagina_documenti():

    return render_template("documenti.html")

if __name__ == "__main__":
    app.run(debug=True)
