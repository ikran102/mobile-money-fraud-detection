document.addEventListener("DOMContentLoaded", function () {

    // =================================
    // RISK DISTRIBUTION DOUGHNUT CHART
    // =================================

    const chartCanvas = document.getElementById("riskDistributionChart");

    if (chartCanvas && typeof Chart !== "undefined") {

        const normal = Number(chartCanvas.dataset.normal) || 0;
        const suspicious = Number(chartCanvas.dataset.suspicious) || 0;
        const highRisk = Number(chartCanvas.dataset.highRisk) || 0;

        const total = normal + suspicious + highRisk;

        const centreText = {
            id: "centreText",

            afterDraw(chart) {

                const ctx = chart.ctx;
                const chartArea = chart.chartArea;

                if (!chartArea) return;

                const x = (chartArea.left + chartArea.right) / 2;
                const y = (chartArea.top + chartArea.bottom) / 2;

                ctx.save();

                ctx.textAlign = "center";
                ctx.textBaseline = "middle";

                ctx.font = "bold 25px Arial";
                ctx.fillStyle = "#17365d";

                ctx.fillText(total, x, y - 7);

                ctx.font = "11px Arial";
                ctx.fillStyle = "#8490a1";

                ctx.fillText("Transactions", x, y + 17);

                ctx.restore();
            }
        };

        new Chart(chartCanvas, {

            type: "doughnut",

            data: {
                labels: [
                    "Normal",
                    "Suspicious",
                    "High Risk"
                ],

                datasets: [{
                    data: [
                        normal,
                        suspicious,
                        highRisk
                    ],

                    backgroundColor: [
                        "#20a875",
                        "#e5a02e",
                        "#dc4b4b"
                    ],

                    borderWidth: 3,
                    borderColor: "#ffffff",
                    hoverOffset: 7
                }]
            },

            plugins: [centreText],

            options: {

                responsive: true,
                maintainAspectRatio: false,

                cutout: "72%",

                plugins: {
                    legend: {
                        display: false
                    },

                    tooltip: {
                        callbacks: {
                            label: function (context) {

                                const value = context.raw;

                                const percentage = total > 0
                                    ? ((value / total) * 100).toFixed(1)
                                    : 0;

                                return context.label + ": " +
                                    value + " (" + percentage + "%)";
                            }
                        }
                    }
                }
            }
        });
    }


    // =================================
    // HORIZONTAL RISK BARS
    // =================================

    const riskBars = document.querySelectorAll(".risk-chart-fill");

    riskBars.forEach(function (bar) {

        const percentage = parseFloat(bar.dataset.percent) || 0;

        bar.style.width =
            Math.min(Math.max(percentage, 0), 100) + "%";

    });


    // =================================
    // TRANSACTION SEARCH AND FILTER
    // =================================

    const searchInput = document.getElementById("searchInput");
    const riskFilter = document.getElementById("riskFilter");
    const transactionTable = document.getElementById("transactionTable");

    function filterTransactions() {

        if (!transactionTable) return;

        const rows = transactionTable.querySelectorAll("tbody tr");

        const searchValue = searchInput
            ? searchInput.value.toLowerCase().trim()
            : "";

        const selectedRisk = riskFilter
            ? riskFilter.value.toLowerCase()
            : "all";

        rows.forEach(function (row) {

            const riskCell = row.cells[5];

            // Ignore empty-table messages
            if (!riskCell) return;

            const rowText = row.innerText.toLowerCase();
            const riskText = riskCell.innerText.toLowerCase();

            const matchesSearch =
                rowText.includes(searchValue);

            const matchesRisk =
                selectedRisk === "all" ||
                riskText.includes(selectedRisk);

            row.style.display =
                matchesSearch && matchesRisk ? "" : "none";

        });
    }

    if (searchInput) {
        searchInput.addEventListener("input", filterTransactions);
    }

    if (riskFilter) {
        riskFilter.addEventListener("change", filterTransactions);
    }


    // =================================
    // EXPORT TRANSACTIONS TO CSV
    // =================================

    const exportBtn = document.getElementById("exportBtn");

    if (exportBtn && transactionTable) {

        exportBtn.addEventListener("click", function () {

            const rows = transactionTable.querySelectorAll("tr");

            const csvContent = [];

            rows.forEach(function (row) {

                if (row.style.display === "none") return;

                const cells = row.querySelectorAll("th, td");

                // Skip empty-table messages
                if (cells.length !== 6) return;

                const rowData = [];

                cells.forEach(function (cell) {

                    let value = cell.innerText.trim();

                    value = value.replace(/"/g, '""');

                    rowData.push('"' + value + '"');

                });

                csvContent.push(rowData.join(","));

            });

            if (csvContent.length <= 1) {

                alert("There are no transactions available to export.");

                return;
            }

            const csvFile = new Blob(
                [csvContent.join("\n")],
                { type: "text/csv;charset=utf-8;" }
            );

            const fileURL = URL.createObjectURL(csvFile);

            const downloadLink = document.createElement("a");

            downloadLink.href = fileURL;

            downloadLink.download =
                "FraudGuard_Transaction_History.csv";

            document.body.appendChild(downloadLink);

            downloadLink.click();

            document.body.removeChild(downloadLink);

            setTimeout(function () {
                URL.revokeObjectURL(fileURL);
            }, 1000);

        });
    }

});