from flask import Flask, render_template, jsonify, request
import pandas as pd


FILE_EXCEL = "dati/pubblicazioni.xlsx"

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

 # Aggregazione mensile
df["GIORNO"] = df["CREATED_AT"].dt.to_period("M")

print(df["GIORNO"])