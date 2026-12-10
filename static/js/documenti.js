
let pagina = 1;

const perPagina = 20;

async function caricaFiltriDocumenti() {

    const response = await fetch("/api/filtri");
    const dati = await response.json();

    const azienda = document.getElementById("aziendaDoc");
    const tipologia = document.getElementById("tipologiaDoc");

    dati.aziende.forEach(item => {

        const option = document.createElement("option");

        option.value = item;
        option.textContent = item;

        azienda.appendChild(option);
    });

    dati.tipologie.forEach(item => {

        const option = document.createElement("option");

        option.value = item;
        option.textContent = item;

        tipologia.appendChild(option);
    });
}


async function caricaDocumenti() {

    const parametri = new URLSearchParams();

    parametri.append("pagina", pagina);

    const ricerca = document.getElementById("ricerca").value;
    const azienda = document.getElementById("aziendaDoc").value;
    const status = document.getElementById("statusDoc").value;
    const tipologia = document.getElementById("tipologiaDoc").value;

    if (ricerca) parametri.append("ricerca", ricerca);
    if (azienda) parametri.append("azienda", azienda);
    if (status) parametri.append("status", status);
    if (tipologia) parametri.append("tipologia", tipologia);

    const response = await fetch(
        "/api/documenti?" + parametri.toString()
    );

    if (!response.ok) {
        throw new Error("Errore nel recupero dei documenti");
    }

    const dati = await response.json();

    const tbody = document.getElementById("tabellaDocumenti");

    tbody.replaceChildren();

    dati.documenti.forEach(doc => {

        const tr = document.createElement("tr");

        function aggiungiCella(valore, classe = "") {

            const td = document.createElement("td");

            td.textContent = valore ?? "";
            td.className = classe;

            tr.appendChild(td);
        }

        const codice = Number(doc.RESPONSE_STATUS);

        let classe = "status-other";

        if (codice >= 200 && codice < 300) {
            classe = "status-ok";
        }

        if (codice >= 400 && codice <= 599) {
            classe = "status-error";
        }

        aggiungiCella(doc.IDENTIFICATIVO_DOC);
        aggiungiCella(doc.CREATED_AT);
        aggiungiCella(doc.AZIENDA);
        aggiungiCella(doc.TIPOLOGIA);
        aggiungiCella(doc.RESPONSE_STATUS, classe);
        aggiungiCella(doc.APPLICATIVO);
        aggiungiCella(doc.NOME_FORNITORE);

        tbody.appendChild(tr);
    });

    document.getElementById("totaleDocumenti").textContent =
        "Documenti trovati: " +
        new Intl.NumberFormat("it-IT").format(dati.totale);

    document.getElementById("paginaCorrente").textContent =
        `Pagina ${dati.pagina} di ${dati.pagine}`;

    document.getElementById("precedente").disabled =
        pagina <= 1;

    document.getElementById("successiva").disabled =
        pagina >= dati.pagine;

}


// Pulsante ricerca
document.getElementById("cerca").addEventListener(
    "click",
    () => {
        pagina = 1;
        caricaDocumenti().catch(console.error);
    }
);


// Paginazione
document.getElementById("precedente").addEventListener(
    "click",
    () => {
        if (pagina > 1) {
            pagina--;
            caricaDocumenti().catch(console.error);
        }
    }
);

document.getElementById("successiva").addEventListener(
    "click",
    () => {
        pagina++;
        caricaDocumenti().catch(console.error);
    }
);


// Reset
document.getElementById("reset").addEventListener(
    "click",
    () => {

        document.getElementById("ricerca").value = "";
        document.getElementById("aziendaDoc").value = "";
        document.getElementById("statusDoc").value = "";
        document.getElementById("tipologiaDoc").value = "";

        pagina = 1;

        caricaDocumenti().catch(console.error);
    }
);


// Ricerca anche premendo Invio
document.getElementById("ricerca").addEventListener(
    "keydown",
    event => {
        if (event.key === "Enter") {
            pagina = 1;
            caricaDocumenti().catch(console.error);
        }
    }
);


// Inizializzazione
async function inizializzaArchivio() {

    try {
        await caricaFiltriDocumenti();
        await caricaDocumenti();

    } catch (errore) {
        console.error(errore);
        alert("Errore durante il caricamento dell'archivio.");
    }
}

inizializzaArchivio();
