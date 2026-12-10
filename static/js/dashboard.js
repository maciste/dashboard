
let grafici = {};

function formattaNumero(numero) {
    return new Intl.NumberFormat("it-IT").format(numero);
}


// Caricamento dei filtri
async function caricaFiltri() {

    const response = await fetch("/api/filtri");
    const dati = await response.json();

    const azienda = document.getElementById("azienda");
    const tipologia = document.getElementById("tipologia");
    const applicativo = document.getElementById("applicativo");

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

    dati.applicativo.forEach(item => {
        const option = document.createElement("option");
        option.value = item;
        option.textContent = item;
        applicativo.appendChild(option);
    });
}


// Creazione o aggiornamento grafici
function aggiornaGrafico(id, configurazione) {

    if (grafici[id]) {
        grafici[id].destroy();
    }

    grafici[id] = new Chart(
        document.getElementById(id),
        configurazione
    );
}


// Caricamento dashboard
async function aggiornaDashboard() {

    const parametri = new URLSearchParams();

    const azienda = document.getElementById("azienda").value;
    const tipologia = document.getElementById("tipologia").value;
    const applicativo = document.getElementById("applicativo").value;
    const inizio = document.getElementById("data_inizio").value;
    const fine = document.getElementById("data_fine").value;

    if (azienda) parametri.append("azienda", azienda);
    if (tipologia) parametri.append("tipologia", tipologia);
    if (applicativo) parametri.append("applicativo", applicativo);
    if (inizio) parametri.append("data_inizio", inizio);
    if (fine) parametri.append("data_fine", fine);

    const response = await fetch(
        "/api/dashboard?" + parametri.toString()
    );

    if (!response.ok) {
        throw new Error("Errore nel caricamento dei dati");
    }

    const dati = await response.json();

    // KPI
    document.getElementById("totale").textContent =
        formattaNumero(dati.kpi.totale);

    document.getElementById("successi").textContent =
        formattaNumero(dati.kpi.successi);

    document.getElementById("errori").textContent =
        formattaNumero(dati.kpi.errori);

    document.getElementById("altri").textContent =
        formattaNumero(dati.kpi.altri);

    document.getElementById("percentuale").textContent =
        dati.kpi.percentuale_successo + "% del totale";

    // Grafico giornaliero
    aggiornaGrafico("graficoGiornaliero", {
        type: "line",
        data: {
            labels: dati.giornaliero.labels,
            datasets: [
                {
                    label: "Documenti",
                    data: dati.giornaliero.documenti,
                    borderColor: "#2685c5",
                    tension: 0.3
                },
                {
                    label: "Successi HTTP",
                    data: dati.giornaliero.successi,
                    borderColor: "#15966a",
                    tension: 0.3
                },
                {
                    label: "Errori HTTP",
                    data: dati.giornaliero.errori,
                    borderColor: "#d24646",
                    tension: 0.3
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });

    // Aziende
    aggiornaGrafico("graficoAziende", {
        type: "bar",
        data: {
            labels: dati.aziende.labels,
            datasets: [{
                label: "Documenti",
                data: dati.aziende.values,
                backgroundColor: "#2685c5"
            }]
        },
        options: {
            indexAxis: "y",
            responsive: true,
            maintainAspectRatio: false
        }
    });

    // Tipologie
    aggiornaGrafico("graficoTipologie", {
        type: "doughnut",
        data: {
            labels: dati.tipologie.labels,
            datasets: [{
                data: dati.tipologie.values
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });

    // Applicativi
    aggiornaGrafico("graficoApplicativi", {
        type: "bar",
        data: {
            labels: dati.applicativo.labels,
            datasets: [{
                data: dati.applicativo.values
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });

    // Errori HTTP
    aggiornaGrafico("graficoErrori", {
        type: "bar",
        data: {
            labels: dati.status.labels,
            datasets: [{
                label: "Numero errori",
                data: dati.status.values,
                backgroundColor: "#d24646"
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}


// Eventi filtri
["azienda", "tipologia", "applicativo", "data_inizio", "data_fine"]
.forEach(id => {
    document.getElementById(id).addEventListener(
        "change",
        () => {
            aggiornaDashboard().catch(console.error);
        }
    );
});


// Reset filtri
document.getElementById("resetFiltri")
.addEventListener("click", () => {

    document.getElementById("azienda").value = "";
    document.getElementById("tipologia").value = "";
    document.getElementById("applicativo").value = "";
    document.getElementById("data_inizio").value = "";
    document.getElementById("data_fine").value = "";

    aggiornaDashboard().catch(console.error);
});


// Avvio
async function inizializza() {

    try {
        await caricaFiltri();
        await aggiornaDashboard();
    } catch (errore) {
        console.error(errore);
        alert("Impossibile caricare i dati della dashboard.");
    }
}

inizializza();
