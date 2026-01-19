let radarChart = null;
let barChart = null;

function renderCharts(report) {
    document.getElementById("reportSection").style.display = "block";

    renderRadar(report.radar);
    renderBar(report.scores);
}

function renderRadar(radar) {
    const ctx = document.getElementById("radarChart").getContext("2d");

    if (radarChart) radarChart.destroy();

    radarChart = new Chart(ctx, {
        type: "radar",
        data: {
            labels: radar.labels,
            datasets: [{
                label: "Skill Analysis",
                data: radar.values,
                backgroundColor: "rgba(54,162,235,0.2)",
                borderColor: "rgba(54,162,235,1)",
                pointBackgroundColor: "rgba(54,162,235,1)"
            }]
        },
        options: {
            scales: {
                r: {
                    min: 0,
                    max: 100
                }
            }
        }
    });
}

function renderBar(scores) {
    const ctx = document.getElementById("barChart").getContext("2d");

    if (barChart) barChart.destroy();

    barChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: ["Technical", "Fluency", "Confidence"],
            datasets: [{
                label: "Scores",
                data: [
                    scores.technical,
                    scores.fluency,
                    scores.confidence
                ],
                backgroundColor: [
                    "rgba(75,192,192,0.6)",
                    "rgba(255,159,64,0.6)",
                    "rgba(153,102,255,0.6)"
                ]
            }]
        },
        options: {
            scales: {
                y: {
                    min: 0,
                    max: 100
                }
            }
        }
    });
}

function showPDF(pdfPath) {
    const pdfDiv = document.getElementById("pdfLink");
    pdfDiv.innerHTML = "";

    const link = document.createElement("a");
    link.href = pdfPath;
    link.innerText = "📄 Download Interview Report (PDF)";
    link.target = "_blank";

    pdfDiv.appendChild(link);
}
