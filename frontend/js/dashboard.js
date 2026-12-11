/**
 * Dashboard Logic & Chart Rendering.
 * Fetches analytics, segmentation metrics, category sales, and recent customers.
 */

let chartSegments = null;
let chartRevenue = null;
let chartCategories = null;
let chartRecency = null;

document.addEventListener("DOMContentLoaded", async () => {
    await loadDashboardData();
});

async function loadDashboardData() {
    try {
        // Parallel requests for optimal dashboard load performance
        const [overview, segSummary, segDetails, revenueData, categoriesData, recentCustomers, campaignStats] = await Promise.all([
            API.getAnalyticsOverview(),
            API.getSegmentSummary(),
            API.getSegmentDetails(),
            API.getAnalyticsRevenue(),
            API.getAnalyticsCategories(),
            API.getCustomers({ limit: 6 }),
            API.getCampaignStats()
        ]);

        renderKpiCards(overview, segSummary);
        renderDashboardCampaignKpis(campaignStats);
        renderSegmentChart(segSummary);
        renderRevenueChart(revenueData);
        renderCategoriesChart(categoriesData);
        renderRecencyChart(segDetails);
        renderRecentCustomers(recentCustomers.data);

    } catch (error) {
        console.error("Failed to load dashboard data:", error);
        const kpiContainer = document.getElementById("kpi-container");
        if (kpiContainer) {
            kpiContainer.innerHTML = `
                <div class="card" style="grid-column: 1 / -1;">
                    ${UI.renderError("Unable to connect to FastAPI backend at " + CONFIG.API_BASE_URL, "loadDashboardData()")}
                </div>
            `;
        }
    }
}

function renderKpiCards(overview, segSummary) {
    const kpiContainer = document.getElementById("kpi-container");
    if (!kpiContainer) return;

    // Extract segment specific counts
    const segMap = {};
    if (segSummary && segSummary.segments) {
        segSummary.segments.forEach(s => {
            segMap[s.name] = s;
        });
    }

    const premium = segMap["Premium Customer"] || { count: 0, percentage: 0 };
    const regular = segMap["Regular Customer"] || { count: 0, percentage: 0 };
    const newCust = segMap["New Customer"] || { count: 0, percentage: 0 };
    const inactive = segMap["Inactive Customer"] || { count: 0, percentage: 0 };

    kpiContainer.innerHTML = `
        <!-- Total Customers -->
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Total Customers</span>
                <div class="kpi-icon kpi-icon-primary"><i class="fa-solid fa-users"></i></div>
            </div>
            <div class="kpi-value">${UI.formatNumber(overview.total_customers)}</div>
            <div class="kpi-desc">${overview.active_customers} active buyers across store</div>
        </div>

        <!-- Total Revenue -->
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Total Spend</span>
                <div class="kpi-icon kpi-icon-success"><i class="fa-solid fa-dollar-sign"></i></div>
            </div>
            <div class="kpi-value">${UI.formatCurrency(overview.total_spending)}</div>
            <div class="kpi-desc">Avg order spend: ${UI.formatCurrency(overview.average_spending)}</div>
        </div>

        <!-- Average Frequency -->
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Avg Frequency</span>
                <div class="kpi-icon kpi-icon-warning"><i class="fa-solid fa-basket-shopping"></i></div>
            </div>
            <div class="kpi-value">${overview.average_purchase_frequency} <span style="font-size: 1rem; font-weight: 500;">orders</span></div>
            <div class="kpi-desc">Avg recency: ${overview.average_recency} days</div>
        </div>

        <!-- Premium Customers -->
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Premium Segment</span>
                <div class="kpi-icon kpi-icon-premium"><i class="fa-solid fa-crown"></i></div>
            </div>
            <div class="kpi-value" style="color: var(--seg-premium);">${UI.formatNumber(premium.count)}</div>
            <div class="kpi-desc">${premium.percentage}% of customer base (VIPs)</div>
        </div>

        <!-- Regular Customers -->
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Regular Segment</span>
                <div class="kpi-icon kpi-icon-regular"><i class="fa-solid fa-user-check"></i></div>
            </div>
            <div class="kpi-value" style="color: var(--seg-regular);">${UI.formatNumber(regular.count)}</div>
            <div class="kpi-desc">${regular.percentage}% steady repeat buyers</div>
        </div>

        <!-- New Customers -->
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">New Segment</span>
                <div class="kpi-icon kpi-icon-new"><i class="fa-solid fa-sparkles"></i></div>
            </div>
            <div class="kpi-value" style="color: var(--seg-new);">${UI.formatNumber(newCust.count)}</div>
            <div class="kpi-desc">${newCust.percentage}% onboarding cohort</div>
        </div>

        <!-- Inactive Customers -->
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Inactive Segment</span>
                <div class="kpi-icon kpi-icon-inactive"><i class="fa-solid fa-user-clock"></i></div>
            </div>
            <div class="kpi-value" style="color: var(--seg-inactive);">${UI.formatNumber(inactive.count)}</div>
            <div class="kpi-desc">${inactive.percentage}% churn-risk accounts</div>
        </div>

        <!-- AI Clusters Status -->
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">AI Status</span>
                <div class="kpi-icon kpi-icon-primary"><i class="fa-solid fa-brain"></i></div>
            </div>
            <div class="kpi-value">4 <span style="font-size: 1rem; font-weight: 500;">Clusters</span></div>
            <div class="kpi-desc">K-Means Model: Trained & Active</div>
        </div>
    `;
}

function renderDashboardCampaignKpis(stats) {
    const container = document.getElementById("dashboard-campaign-kpis");
    if (!container || !stats) return;

    container.innerHTML = `
        <div class="kpi-card" style="border-top: 3px solid var(--primary);">
            <div class="kpi-header">
                <span class="kpi-label">Active Campaigns</span>
                <div class="kpi-icon kpi-icon-primary"><i class="fa-solid fa-bullhorn"></i></div>
            </div>
            <div class="kpi-value">${stats.active_campaigns || 0}</div>
            <div class="kpi-desc">Out of ${stats.total_campaigns || 0} configured campaigns</div>
        </div>

        <div class="kpi-card" style="border-top: 3px solid #7e22ce;">
            <div class="kpi-header">
                <span class="kpi-label">Completed Campaigns</span>
                <div class="kpi-icon kpi-icon-premium"><i class="fa-solid fa-circle-check"></i></div>
            </div>
            <div class="kpi-value">${stats.completed_campaigns || 0}</div>
            <div class="kpi-desc">Lifecycle funnels completed</div>
        </div>

        <div class="kpi-card" style="border-top: 3px solid var(--emerald-600);">
            <div class="kpi-header">
                <span class="kpi-label">Simulated Revenue</span>
                <div class="kpi-icon kpi-icon-success"><i class="fa-solid fa-dollar-sign"></i></div>
            </div>
            <div class="kpi-value">${UI.formatCurrency(stats.total_simulated_revenue || 0)}</div>
            <div class="kpi-desc">Generated across campaigns</div>
        </div>

        <div class="kpi-card" style="border-top: 3px solid var(--amber-600);">
            <div class="kpi-header">
                <span class="kpi-label">Avg Conversion Rate</span>
                <div class="kpi-icon kpi-icon-warning"><i class="fa-solid fa-chart-line"></i></div>
            </div>
            <div class="kpi-value">${stats.average_conversion_rate || 0}%</div>
            <div class="kpi-desc" title="${stats.best_campaign || ''}">Top: ${stats.best_campaign ? (stats.best_campaign.length > 25 ? stats.best_campaign.substring(0, 22) + '...' : stats.best_campaign) : 'N/A'}</div>
        </div>
    `;
}


function renderSegmentChart(segSummary) {
    const ctx = document.getElementById("chart-segments");
    if (!ctx || !segSummary || !segSummary.segments) return;

    if (chartSegments) chartSegments.destroy();

    const labels = segSummary.segments.map(s => s.name);
    const data = segSummary.segments.map(s => s.count);

    const colors = labels.map(name => {
        if (name.includes("Premium")) return "#7c3aed";
        if (name.includes("Regular")) return "#2563eb";
        if (name.includes("New")) return "#059669";
        if (name.includes("Inactive")) return "#d97706";
        return "#64748b";
    });

    chartSegments = new Chart(ctx, {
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
                legend: {
                    position: "bottom",
                    labels: { boxWidth: 12, font: { size: 12 } }
                }
            },
            cutout: "68%"
        }
    });
}

function renderRevenueChart(revenueData) {
    const ctx = document.getElementById("chart-revenue");
    if (!ctx || !revenueData) return;

    if (chartRevenue) chartRevenue.destroy();

    const labels = revenueData.map(r => r.segment);
    const data = revenueData.map(r => r.revenue);

    chartRevenue = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Total Revenue ($)",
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
                    ticks: {
                        callback: (val) => "$" + (val / 1000000).toFixed(1) + "M"
                    },
                    grid: { color: "#f1f5f9" }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

function renderCategoriesChart(categoriesData) {
    const ctx = document.getElementById("chart-categories");
    if (!ctx || !categoriesData) return;

    if (chartCategories) chartCategories.destroy();

    const labels = categoriesData.map(c => c.category);
    const data = categoriesData.map(c => c.total_spending);

    chartCategories = new Chart(ctx, {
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
                        label: (ctx) => ` Sales: ${UI.formatCurrency(ctx.parsed.y)}`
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

function renderRecencyChart(segDetails) {
    const ctx = document.getElementById("chart-recency");
    if (!ctx || !segDetails || !segDetails.segments) return;

    if (chartRecency) chartRecency.destroy();

    const labels = segDetails.segments.map(s => s.name);
    const recencyData = segDetails.segments.map(s => s.avg_last_purchase_days);

    chartRecency = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Avg Days Since Last Order",
                data: recencyData,
                backgroundColor: ["#10b981", "#6366f1", "#3b82f6", "#f59e0b"],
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
                    title: { display: true, text: "Days Elapsed" },
                    grid: { color: "#f1f5f9" }
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function renderRecentCustomers(customers) {
    const container = document.getElementById("recent-customers-container");
    if (!container) return;

    if (!customers || customers.length === 0) {
        container.innerHTML = UI.renderEmpty("No Customers", "No customer records currently available.");
        return;
    }

    const rows = customers.map(c => `
        <tr>
            <td><strong>${c.customer_id}</strong></td>
            <td>${c.name}</td>
            <td>${UI.getSegmentBadge(c.segment)}</td>
            <td><strong>${UI.formatCurrency(c.total_spent)}</strong></td>
            <td>${c.purchase_frequency} orders</td>
            <td><span class="badge badge-channel">${c.favorite_category}</span></td>
            <td>
                <button class="btn btn-sm btn-outline" onclick="viewCustomerDetails('${c.customer_id}')">
                    <i class="fa-regular fa-eye"></i> Details
                </button>
            </td>
        </tr>
    `).join("");

    container.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>Customer ID</th>
                    <th>Name</th>
                    <th>AI Segment</th>
                    <th>Total Spend</th>
                    <th>Frequency</th>
                    <th>Category</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}

async function viewCustomerDetails(customerId) {
    UI.openModal("customer-modal");
    const titleEl = document.getElementById("modal-customer-name");
    const idEl = document.getElementById("modal-customer-id");
    const bodyEl = document.getElementById("modal-customer-body");

    titleEl.textContent = "Loading...";
    idEl.textContent = `Customer ID: ${customerId}`;
    bodyEl.innerHTML = UI.renderLoading("Loading customer profile & strategy...");

    try {
        const customer = await API.getCustomer(customerId);
        titleEl.textContent = customer.name;
        idEl.textContent = `Customer ID: ${customer.customer_id} | ${customer.gender}, ${customer.age} years old`;

        const strat = customer.marketing_strategy;
        const stratHtml = strat ? `
            <div style="margin-top: 1.5rem; padding-top: 1.25rem; border-top: 1px solid var(--slate-200);">
                <h4 style="font-size: 1rem; font-weight: 700; color: var(--slate-900); margin-bottom: 0.75rem;">
                    <i class="fa-solid fa-bullhorn text-primary me-2"></i>Personalized Marketing Strategy (SOSTAC)
                </h4>
                <div class="customer-detail-grid">
                    <div class="detail-item">
                        <div class="detail-label">Campaign Name</div>
                        <div class="detail-value" style="font-size: 0.9rem;">${strat.campaign_name}</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Target Channel</div>
                        <div class="detail-value" style="font-size: 0.9rem;">${strat.marketing_channel}</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Recommended Offer</div>
                        <div class="detail-value" style="font-size: 0.85rem; color: var(--primary);">${strat.offer}</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Control (Primary KPI)</div>
                        <div class="detail-value" style="font-size: 0.85rem;">${strat.primary_kpi}</div>
                    </div>
                </div>
                <div class="message-box">
                    <strong>Personalized Copy:</strong><br>
                    "${strat.marketing_message}"
                </div>
            </div>
        ` : `<p class="state-message mt-3">No active marketing strategy attached.</p>`;

        bodyEl.innerHTML = `
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.25rem;">
                <div>
                    <span style="font-size: 0.8125rem; color: var(--slate-500);">AI Segment Classification:</span>
                    <div style="margin-top: 0.25rem;">${UI.getSegmentBadge(customer.segment)}</div>
                </div>
                <div style="text-align: right;">
                    <span style="font-size: 0.8125rem; color: var(--slate-500);">Monthly Income:</span>
                    <div style="font-weight: 700; color: var(--slate-900);">${UI.formatCurrency(customer.income)}</div>
                </div>
            </div>

            <div class="customer-detail-grid">
                <div class="detail-item">
                    <div class="detail-label">Lifetime Spending</div>
                    <div class="detail-value">${UI.formatCurrency(customer.total_spent)}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Purchase Frequency</div>
                    <div class="detail-value">${customer.purchase_frequency} completed orders</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Favorite Category</div>
                    <div class="detail-value">${customer.favorite_category}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Recency (Last Order)</div>
                    <div class="detail-value">${customer.last_purchase_days} days ago</div>
                </div>
            </div>

            ${stratHtml}
        `;
    } catch (err) {
        bodyEl.innerHTML = UI.renderError("Could not retrieve customer details: " + err.message);
    }
}
