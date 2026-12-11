/**
 * Analytics Controller.
 * Powers multi-metric KPI cards, category financial matrix, and interactive Chart.js visualizations.
 * Analytics Controller (Enhanced for Phase 8).
 * Powers multi-metric KPI cards, category financial matrix, interactive Chart.js visualizations,
 * and comprehensive digital marketing campaign performance analytics.
 */

let anSegChart = null;
let anRevChart = null;
let anCatChart = null;
let anActChart = null;
let anCampSegChart = null;
let anCampChanChart = null;

document.addEventListener("DOMContentLoaded", async () => {
    await loadAnalyticsPage();
});

async function loadAnalyticsPage() {
    const kpiContainer = document.getElementById("analytics-kpis");
    const tableContainer = document.getElementById("category-table-container");

    try {
        const [overview, segments, revenue, categories, segDetails, campaigns, campStats] = await Promise.all([
            API.getAnalyticsOverview(),
            API.getAnalyticsSegments(),
            API.getAnalyticsRevenue(),
            API.getAnalyticsCategories(),
            API.getSegmentDetails(),
            API.getCampaigns(),
            API.getCampaignStats()
        ]);

        renderAnalyticsKPIs(overview);
        renderSegmentsDonut(segments);
        renderRevenueBar(revenue);
        renderCategoriesBar(categories);
        renderActivityChart(segDetails);
        renderCategoryTable(categories, overview.total_spending);

        // Phase 8: Digital Marketing Campaign Analytics
        renderCampaignAnalyticsKPIs(campStats, campaigns);
        renderCampaignSegmentChart(campaigns);
        renderCampaignChannelChart(campaigns);
        renderTopCampaignsTable(campaigns);

    } catch (err) {
        console.error("Analytics load failure:", err);
        if (kpiContainer) {
            kpiContainer.innerHTML = `
                <div class="card" style="grid-column: 1 / -1;">
                    ${UI.renderError("Failed to fetch analytics metrics: " + err.message, "loadAnalyticsPage()")}
                </div>
            `;
        }
        if (tableContainer) {
            tableContainer.innerHTML = UI.renderError("Could not populate category matrix.");
        }
    }
}

function renderAnalyticsKPIs(o) {
    const container = document.getElementById("analytics-kpis");
    if (!container || !o) return;

    const activePct = roundPct((o.active_customers / o.total_customers) * 100);
    const inactivePct = roundPct((o.inactive_customers / o.total_customers) * 100);

    container.innerHTML = `
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Gross Revenue</span>
                <div class="kpi-icon kpi-icon-success"><i class="fa-solid fa-dollar-sign"></i></div>
            </div>
            <div class="kpi-value">${UI.formatCurrency(o.total_spending)}</div>
            <div class="kpi-desc">Lifetime cumulative store gross merchandise value</div>
        </div>

        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Average Spending</span>
                <div class="kpi-icon kpi-icon-primary"><i class="fa-solid fa-calculator"></i></div>
            </div>
            <div class="kpi-value">${UI.formatCurrency(o.average_spending)}</div>
            <div class="kpi-desc">Mean lifetime customer value (AOV baseline)</div>
        </div>

        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Customer Count</span>
                <div class="kpi-icon kpi-icon-warning"><i class="fa-solid fa-users"></i></div>
            </div>
            <div class="kpi-value">${UI.formatNumber(o.total_customers)}</div>
            <div class="kpi-desc">Across ${o.total_segments} machine learning behavioral cohorts</div>
        </div>

        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Active vs Inactive</span>
                <div class="kpi-icon kpi-icon-premium"><i class="fa-solid fa-shield-halved"></i></div>
            </div>
            <div class="kpi-value">${o.active_customers} <span style="font-size: 0.9rem; color: var(--success); font-weight: 600;">(${activePct}%)</span></div>
            <div class="kpi-desc">${o.inactive_customers} inactive (${inactivePct}%) flagged for win-back</div>
        </div>
    `;
}

function renderSegmentsDonut(segments) {
    const ctx = document.getElementById("chart-analytics-segments");
    if (!ctx || !segments) return;

    if (anSegChart) anSegChart.destroy();

    const labels = segments.map(s => s.name);
    const data = segments.map(s => s.count);

    const colors = labels.map(name => {
        if (name.includes("Premium")) return "#7c3aed";
        if (name.includes("Regular")) return "#2563eb";
        if (name.includes("New")) return "#059669";
        if (name.includes("Inactive")) return "#d97706";
        return "#64748b";
    });

    anSegChart = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: labels,
            datasets: [{
                data: data,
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

function renderRevenueBar(revenue) {
    const ctx = document.getElementById("chart-analytics-revenue");
    if (!ctx || !revenue) return;

    if (anRevChart) anRevChart.destroy();

    const labels = revenue.map(r => r.segment);
    const data = revenue.map(r => r.revenue);

    anRevChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Revenue ($)",
                data: data,
                backgroundColor: ["#7c3aed", "#2563eb", "#059669", "#d97706"],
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
                        label: (ctx) => ` Revenue: ${UI.formatCurrency(ctx.parsed.y)}`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { callback: (v) => "$" + (v / 1000000).toFixed(1) + "M" },
                    grid: { color: "#f1f5f9" }
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderCategoriesBar(categories) {
    const ctx = document.getElementById("chart-analytics-categories");
    if (!ctx || !categories) return;

    if (anCatChart) anCatChart.destroy();

    const labels = categories.map(c => c.category);
    const data = categories.map(c => c.total_spending);

    anCatChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Sales ($)",
                data: data,
                backgroundColor: "#4f46e5",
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
                        label: (ctx) => ` Gross Spend: ${UI.formatCurrency(ctx.parsed.y)}`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { callback: (v) => "$" + (v / 1000).toFixed(0) + "k" },
                    grid: { color: "#f1f5f9" }
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderActivityChart(segDetails) {
    const ctx = document.getElementById("chart-analytics-activity");
    if (!ctx || !segDetails || !segDetails.segments) return;

    if (anActChart) anActChart.destroy();

    const labels = segDetails.segments.map(s => s.name);
    const freqs = segDetails.segments.map(s => s.avg_purchase_frequency);

    anActChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Avg Purchase Frequency",
                data: freqs,
                backgroundColor: ["#059669", "#7c3aed", "#2563eb", "#d97706"],
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: "Average Orders Placed" },
                    grid: { color: "#f1f5f9" }
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderCategoryTable(categories, totalRevenue) {
    const container = document.getElementById("category-table-container");
    if (!container || !categories) return;

    const rows = categories.map(c => {
        const share = totalRevenue > 0 ? ((c.total_spending / totalRevenue) * 100).toFixed(1) : "0.0";
        return `
            <tr>
                <td><strong>${c.category}</strong></td>
                <td>${UI.formatNumber(c.customer_count)} customers</td>
                <td><strong>${UI.formatCurrency(c.total_spending)}</strong></td>
                <td>${UI.formatCurrency(c.average_spending)}</td>
                <td>
                    <div style="display: flex; align-items: center; gap: 0.5rem;">
                        <div style="flex: 1; height: 6px; background: var(--slate-100); border-radius: var(--radius-full); overflow: hidden;">
                            <div style="width: ${share}%; height: 100%; background: var(--primary);"></div>
                        </div>
                        <span style="font-size: 0.775rem; font-weight: 600; color: var(--slate-700); min-width: 40px;">${share}%</span>
                    </div>
                </td>
                <td>
                    <a href="customers.html?category=${encodeURIComponent(c.category)}" class="btn btn-sm btn-outline">
                        View Shoppers
                    </a>
                </td>
            </tr>
        `;
    }).join("");

    container.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>Merchandise Category</th>
                    <th>Shopper Base</th>
                    <th>Total Spend</th>
                    <th>Avg Order Value</th>
                    <th>Revenue Contribution</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}

function roundPct(val) {
    return Math.round(val * 10) / 10;
}

// ----------------------------------------------------
// Phase 8: Digital Marketing Campaign Analytics
// ----------------------------------------------------
function renderCampaignAnalyticsKPIs(stats, campaigns) {
    const container = document.getElementById("analytics-campaign-kpis");
    if (!container || !stats) return;

    let totalReached = 0;
    let totalClicked = 0;

    if (campaigns) {
        campaigns.forEach(c => {
            if (c.latest_performance) {
                totalReached += c.latest_performance.reached;
                totalClicked += c.latest_performance.clicked;
            }
        });
    }

    const avgCtr = totalReached > 0 ? ((totalClicked / totalReached) * 100).toFixed(1) : 0;

    container.innerHTML = `
        <div class="kpi-card" style="border-top: 3px solid var(--emerald-600);">
            <div class="kpi-header">
                <span class="kpi-label">Campaign Revenue</span>
                <div class="kpi-icon kpi-icon-success"><i class="fa-solid fa-dollar-sign"></i></div>
            </div>
            <div class="kpi-value">${UI.formatCurrency(stats.total_simulated_revenue || 0)}</div>
            <div class="kpi-desc">Across all executed campaigns</div>
        </div>

        <div class="kpi-card" style="border-top: 3px solid var(--primary);">
            <div class="kpi-header">
                <span class="kpi-label">Conversion Rate</span>
                <div class="kpi-icon kpi-icon-primary"><i class="fa-solid fa-percent"></i></div>
            </div>
            <div class="kpi-value">${stats.average_conversion_rate || 0}%</div>
            <div class="kpi-desc">Average conversion efficiency</div>
        </div>

        <div class="kpi-card" style="border-top: 3px solid var(--info);">
            <div class="kpi-header">
                <span class="kpi-label">Simulated Reach</span>
                <div class="kpi-icon kpi-icon-info"><i class="fa-solid fa-users-viewfinder"></i></div>
            </div>
            <div class="kpi-value">${UI.formatNumber(totalReached)}</div>
            <div class="kpi-desc">Audience delivered via omnichannel</div>
        </div>

        <div class="kpi-card" style="border-top: 3px solid var(--amber-600);">
            <div class="kpi-header">
                <span class="kpi-label">Average CTR</span>
                <div class="kpi-icon kpi-icon-warning"><i class="fa-solid fa-arrow-pointer"></i></div>
            </div>
            <div class="kpi-value">${avgCtr}%</div>
            <div class="kpi-desc">Click-through engagement rate</div>
        </div>
    `;
}

function renderCampaignSegmentChart(campaigns) {
    const canvas = document.getElementById("chart-campaign-segment");
    if (!canvas || !campaigns) return;

    if (anCampSegChart) anCampSegChart.destroy();

    const segMap = {
        "Premium Customer": 0,
        "Regular Customer": 0,
        "New Customer": 0,
        "Inactive Customer": 0
    };

    campaigns.forEach(c => {
        if (c.latest_performance && segMap.hasOwnProperty(c.target_segment)) {
            segMap[c.target_segment] += c.latest_performance.revenue;
        }
    });

    anCampSegChart = new Chart(canvas, {
        type: "bar",
        data: {
            labels: Object.keys(segMap),
            datasets: [{
                label: "Simulated Campaign Revenue ($)",
                data: Object.values(segMap),
                backgroundColor: [
                    "rgba(124, 58, 237, 0.85)",
                    "rgba(37, 99, 235, 0.85)",
                    "rgba(5, 150, 105, 0.85)",
                    "rgba(217, 119, 6, 0.85)"
                ],
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ` Revenue: $${ctx.raw.toLocaleString(undefined, { minimumFractionDigits: 2 })}`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: (v) => `$${v}`
                    }
                }
            }
        }
    });
}

function renderCampaignChannelChart(campaigns) {
    const canvas = document.getElementById("chart-campaign-channel");
    if (!canvas || !campaigns) return;

    if (anCampChanChart) anCampChanChart.destroy();

    const channelStats = {};
    campaigns.forEach(c => {
        const ch = c.marketing_channel;
        if (!channelStats[ch]) {
            channelStats[ch] = { reached: 0, converted: 0 };
        }
        if (c.latest_performance) {
            channelStats[ch].reached += c.latest_performance.reached;
            channelStats[ch].converted += c.latest_performance.converted;
        }
    });

    const labels = Object.keys(channelStats);
    const convRates = labels.map(l => {
        const d = channelStats[l];
        return d.reached > 0 ? parseFloat(((d.converted / d.reached) * 100).toFixed(1)) : 0;
    });

    anCampChanChart = new Chart(canvas, {
        type: "doughnut",
        data: {
            labels: labels,
            datasets: [{
                data: convRates,
                backgroundColor: [
                    "#10b981",
                    "#0ea5e9",
                    "#f59e0b",
                    "#8b5cf6"
                ],
                borderWidth: 2,
                borderColor: "#ffffff"
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "right"
                },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ` ${ctx.label}: ${ctx.raw}% Conversion Rate`
                    }
                }
            }
        }
    });
}

function renderTopCampaignsTable(campaigns) {
    const container = document.getElementById("top-campaigns-table-container");
    if (!container || !campaigns) return;

    const executed = campaigns.filter(c => c.latest_performance && c.latest_performance.revenue > 0);
    executed.sort((a, b) => b.latest_performance.revenue - a.latest_performance.revenue);
    const top = executed.slice(0, 6);

    if (top.length === 0) {
        container.innerHTML = `<p style="color: var(--slate-500); text-align: center; padding: 1rem;">No simulated campaigns executed yet.</p>`;
        return;
    }

    const rows = top.map((c, idx) => {
        const p = c.latest_performance;
        return `
            <tr>
                <td style="font-weight: 700; width: 40px; color: var(--slate-400);">#${idx + 1}</td>
                <td>
                    <div style="font-weight: 700; color: var(--slate-900); font-size: 0.9rem;">${c.campaign_name}</div>
                    <div style="font-size: 0.75rem; color: var(--slate-500);"><i class="fa-solid fa-tag me-1"></i>${c.product_category}</div>
                </td>
                <td>${UI.getSegmentBadge(c.target_segment)}</td>
                <td><span class="badge badge-channel"><i class="fa-solid fa-paper-plane me-1"></i>${c.marketing_channel}</span></td>
                <td><strong>${p.reached}</strong> <span style="font-size: 0.75rem; color: var(--slate-500);">buyers</span></td>
                <td><strong style="color: var(--emerald-600); font-size: 0.9rem;">${p.conversion_rate}%</strong></td>
                <td><strong style="color: var(--emerald-700); font-size: 0.95rem;">${UI.formatCurrency(p.revenue)}</strong></td>
                <td>
                    <a href="campaigns.html" class="btn btn-sm btn-outline">
                        Manage &rarr;
                    </a>
                </td>
            </tr>
        `;
    }).join("");

    container.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>Rank</th>
                    <th>Campaign</th>
                    <th>Cohort</th>
                    <th>Channel</th>
                    <th>Reached</th>
                    <th>Conv. Rate</th>
                    <th>Simulated Revenue</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}

