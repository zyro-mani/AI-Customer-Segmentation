/**
 * AI Segmentation Controller.
 * Visualizes K-Means clustering outcomes, centroid averages, and cohort comparisons.
 */

let segDonutChart = null;
let segBarChart = null;

document.addEventListener("DOMContentLoaded", async () => {
    await loadSegmentationData();
});

async function loadSegmentationData() {
    const cardsContainer = document.getElementById("segment-cards-grid");
    const tableContainer = document.getElementById("segment-table-container");

    try {
        const [summary, details] = await Promise.all([
            API.getSegmentSummary(),
            API.getSegmentDetails()
        ]);

        renderSegmentCards(details.segments, summary.total_customers);
        renderDonutChart(summary.segments);
        renderComparisonBarChart(details.segments);
        renderComparisonTable(details.segments);

    } catch (err) {
        console.error("Failed to load segmentation:", err);
        cardsContainer.innerHTML = `
            <div class="card" style="grid-column: 1 / -1;">
                ${UI.renderError("Unable to fetch segmentation data: " + err.message, "loadSegmentationData()")}
            </div>
        `;
        tableContainer.innerHTML = UI.renderError("Failed to load segment statistics matrix.");
    }
}

function renderSegmentCards(segments, total) {
    const container = document.getElementById("segment-cards-grid");
    if (!container || !segments) return;

    const descriptions = {
        "Premium Customer": "High cumulative spend, elevated purchase cadence, and active recent engagements.",
        "Regular Customer": "Consistent repeat buying behavior with steady order volume and moderate ticket sizes.",
        "New Customer": "Recent first/second purchases, early lifecycle accounts with high onboarding potential.",
        "Inactive Customer": "Extended dormancy since last transaction; high recency indicating churn hazard."
    };

    const icons = {
        "Premium Customer": { icon: "fa-crown", class: "kpi-icon-premium" },
        "Regular Customer": { icon: "fa-user-check", class: "kpi-icon-regular" },
        "New Customer": { icon: "fa-sparkles", class: "kpi-icon-new" },
        "Inactive Customer": { icon: "fa-user-clock", class: "kpi-icon-inactive" }
    };

    const cardsHtml = segments.map(s => {
        const iconInfo = icons[s.name] || { icon: "fa-users", class: "kpi-icon-primary" };
        const desc = descriptions[s.name] || "Behavioral customer cluster.";

        return `
            <div class="kpi-card">
                <div class="kpi-header">
                    <span class="kpi-label">${s.name}</span>
                    <div class="kpi-icon ${iconInfo.class}"><i class="fa-solid ${iconInfo.icon}"></i></div>
                </div>
                <div class="kpi-value">${UI.formatNumber(s.customer_count)} <span style="font-size: 0.95rem; font-weight: 500; color: var(--slate-500);">(${s.percentage}%)</span></div>
                <div style="font-size: 0.8125rem; color: var(--slate-600); margin: 0.5rem 0;">
                    <div>Avg Spend: <strong>${UI.formatCurrency(s.avg_total_spent)}</strong></div>
                    <div>Avg Frequency: <strong>${s.avg_purchase_frequency} orders</strong> (Recency: ${s.avg_last_purchase_days}d)</div>
                </div>
                <div class="kpi-desc">${desc}</div>
            </div>
        `;
    }).join("");

    container.innerHTML = cardsHtml;
}

function renderDonutChart(summarySegments) {
    const ctx = document.getElementById("seg-chart-donut");
    if (!ctx || !summarySegments) return;

    if (segDonutChart) segDonutChart.destroy();

    const labels = summarySegments.map(s => s.name);
    const counts = summarySegments.map(s => s.count);

    const colors = labels.map(name => {
        if (name.includes("Premium")) return "#7c3aed";
        if (name.includes("Regular")) return "#2563eb";
        if (name.includes("New")) return "#059669";
        if (name.includes("Inactive")) return "#d97706";
        return "#64748b";
    });

    segDonutChart = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: labels,
            datasets: [{
                data: counts,
                backgroundColor: colors,
                borderWidth: 2,
                borderColor: "#ffffff"
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: "bottom" }
            },
            cutout: "65%"
        }
    });
}

function renderComparisonBarChart(segments) {
    const ctx = document.getElementById("seg-chart-bar");
    if (!ctx || !segments) return;

    if (segBarChart) segBarChart.destroy();

    const labels = segments.map(s => s.name);
    const avgSpends = segments.map(s => s.avg_total_spent);

    segBarChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Average Spending ($)",
                data: avgSpends,
                backgroundColor: ["#059669", "#7c3aed", "#2563eb", "#d97706"],
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ` Avg Spend: ${UI.formatCurrency(ctx.parsed.y)}`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: (val) => "$" + (val / 1000).toFixed(0) + "k"
                    },
                    grid: { color: "#f1f5f9" }
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderComparisonTable(segments) {
    const container = document.getElementById("segment-table-container");
    if (!container || !segments) return;

    const rows = segments.map(s => `
        <tr>
            <td>${UI.getSegmentBadge(s.name)}</td>
            <td><strong>${UI.formatNumber(s.customer_count)}</strong> (${s.percentage}%)</td>
            <td>${UI.formatCurrency(s.avg_income)}</td>
            <td><strong style="color: var(--slate-900);">${UI.formatCurrency(s.avg_total_spent)}</strong></td>
            <td><strong>${s.avg_purchase_frequency}</strong> purchases</td>
            <td>${s.avg_last_purchase_days} days ago</td>
            <td>${s.avg_age} yrs</td>
            <td>
                <a href="customers.html?segment=${encodeURIComponent(s.name)}" class="btn btn-sm btn-outline">
                    View Cohort
                </a>
            </td>
        </tr>
    `).join("");

    container.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>AI Business Segment</th>
                    <th>Headcount</th>
                    <th>Avg Monthly Income</th>
                    <th>Avg Lifetime Spend</th>
                    <th>Avg Order Count</th>
                    <th>Avg Recency</th>
                    <th>Avg Age</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}
