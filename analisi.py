import pandas as pd

FILE_EXCEL = "dati/pubblicazioni.xlsx"


def carica_dati():

    df = pd.read_excel(FILE_EXCEL)

    # Normalizzazione delle date
    df["CREATED_AT"] = pd.to_datetime(
        df["CREATED_AT"],
        errors="coerce"
    )

    # Normalizzazione dello status HTTP
    df["RESPONSE_STATUS"] = pd.to_numeric(
        df["RESPONSE_STATUS"],
        errors="coerce"
    )

    return df


def analizza_dati():

    df = carica_dati()

    # Totale record
    totale = len(df)

    # Risposte HTTP positive (2xx)
    successi = df["RESPONSE_STATUS"].between(
        200, 299
    ).sum()

    # Risposte HTTP negative (4xx e 5xx)
    errori = df["RESPONSE_STATUS"].between(
        400, 599
    ).sum()

    # Status mancanti o non classificati
    non_classificati = totale - successi - errori

    # Aggregazione mensile
    df["GIORNO"] = df["CREATED_AT"].dt.to_period("D")

    andamento = (
        df.groupby("GIORNO")
        .size()
        .reset_index(name="DOCUMENTI")
    )

    # Aggregazione per azienda
    aziende = (
        df.groupby("AZIENDA")
        .size()
        .sort_values(ascending=False)
    )

    # Aggregazione per tipologia
    tipologie = (
        df.groupby("TIPOLOGIA")
        .size()
        .sort_values(ascending=False)
    )

    # Aggregazione per applicativo
    applicativi = (
        df.groupby("APPLICATIVO")
        .size()
        .sort_values(ascending=False)
    )

    return {
        "totale": totale,
        "successi": int(successi),
        "errori": int(errori),
        "non_classificati": int(non_classificati),
        "andamento": andamento,
        "aziende": aziende,
        "tipologie": tipologie,
        "applicativi": applicativi
    }


if __name__ == "__main__":

    risultati = analizza_dati()

    print("TOTALE DOCUMENTI:", risultati["totale"])
    print("SUCCESSI HTTP:", risultati["successi"])
    print("ERRORI HTTP:", risultati["errori"])
    print("NON CLASSIFICATI:", risultati["non_classificati"])

    print("\nANDAMENTO GIORNALIERO")
    print(risultati["andamento"])

    print("\nDOCUMENTI PER AZIENDA")
    print(risultati["aziende"])

    print("\nDOCUMENTI PER TIPOLOGIA")
    print(risultati["tipologie"])

    print("\nDOCUMENTI PER APPLICATIVO")
    print(risultati["applicativi"])
