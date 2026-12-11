/**
 * Digital Marketing Campaign Management & Control Controller (Phase 8).
 * Manages campaigns, academic execution simulations, SOSTAC Control evaluations,
 * and Chart.js funnel visualizations.
 */

let allCampaigns = [];
let campaignStats = null;
let currentModalCampaign = null;

let chartRevenue = null;
let chartChannel = null;
let chartModalFunnel = null;

let isCreatingCampaign = false;
let isSimulatingCampaign = false;

// ============================================================
// ERROR FORMATTER HELPER
// Extracts readable error strings from API responses, objects,
// arrays, and standard Error instances to avoid "[object Object]".
// ============================================================
function getReadableError(error) {
    if (!error) return "Unknown error";

    if (typeof error === "string") {
        return error;
    }

    if (error.message && typeof error.message === "string") {
        if (error.message !== "[object Object]") {
            return error.message;
        }
    }

    if (error.detail) {
        if (typeof error.detail === "string") {
            return error.detail;
        }
        if (Array.isArray(error.detail)) {
            return error.detail
                .map(d => (d.loc ? d.loc.slice(-1)[0] + ": " : "") + (d.msg || JSON.stringify(d)))
                .join("; ");
        }
        try {
            return JSON.stringify(error.detail);
        } catch (_) {
            return String(error.detail);
        }
    }

    try {
        return JSON.stringify(error);
    } catch (_) {
        return String(error);
    }
}

// ============================================================
// GLOBAL EVENT DELEGATION
// Ensures buttons work even if dynamically rendered or clicked
// before/after full page initialization.
// ============================================================
document.addEventListener("click", (event) => {
    // 1. Direct ID / attribute match for New Campaign button
    const newCampBtn = event.target.closest("#new-campaign-btn, #new-campaign-button, [data-action='new-campaign']");
    if (newCampBtn) {
        event.preventDefault();
        openCreateCampaignModal();
        return;
    }

    // 2. Text-based fallback for any New Campaign trigger button (excluding modal submit)
    const anyBtn = event.target.closest("button");
    if (anyBtn && !anyBtn.closest("#create-campaign-form")) {
        const text = (anyBtn.textContent || "").trim().toLowerCase();
        if (text.includes("new campaign")) {
            event.preventDefault();
            openCreateCampaignModal();
            return;
        }
    }

    // 3. Modal backdrop click to close
    const createModal = document.getElementById("create-campaign-modal");
    if (event.target === createModal) {
        closeCreateCampaignModal();
        return;
    }

    const detailModal = document.getElementById("campaign-detail-modal");
    if (event.target === detailModal) {
        closeCampaignDetailModal();
        return;
    }

    // 4. Play / Simulate Campaign Button Delegation
    const simBtn = event.target.closest("[data-action='simulate'], .btn-simulate");
    if (simBtn) {
        event.preventDefault();
        const cid = simBtn.dataset.id || simBtn.getAttribute("data-id");
        if (cid) {
            quickSimulateCampaign(parseInt(cid, 10));
            return;
        }
    }

    // 5. Campaign Details Button Delegation
    const detailBtn = event.target.closest("[data-action='detail'], .btn-detail");
    if (detailBtn) {
        event.preventDefault();
        const cid = detailBtn.dataset.id || detailBtn.getAttribute("data-id");
        if (cid) {
            openCampaignDetailModal(parseInt(cid, 10));
            return;
        }
    }
});

// ============================================================
// DOM CONTENT LOADED INITIALIZATION
// ============================================================
document.addEventListener("DOMContentLoaded", async () => {
    const segFilter = document.getElementById("filter-camp-segment");
    const statusFilter = document.getElementById("filter-camp-status");
    const searchInput = document.getElementById("campaign-search");

    if (segFilter) {
        segFilter.addEventListener("change", applyCampaignFilters);
    }
    if (statusFilter) {
        statusFilter.addEventListener("change", applyCampaignFilters);
    }
    if (searchInput) {
        searchInput.addEventListener("input", applyCampaignFilters);
    }

    const newCampBtn = document.getElementById("new-campaign-btn");
    if (newCampBtn && !newCampBtn.dataset.bound) {
        newCampBtn.dataset.bound = "true";
        newCampBtn.addEventListener("click", (e) => {
            e.preventDefault();
            openCreateCampaignModal();
        });
    }

    // Safe single submit binding
    const createForm = document.getElementById("create-campaign-form");
    if (createForm && !createForm.dataset.bound) {
        createForm.dataset.bound = "true";
        createForm.addEventListener("submit", handleCreateCampaignSubmit);
    }

    await loadCampaignsData();
});

// ============================================================
// LOAD CAMPAIGNS DATA
// ============================================================
async function loadCampaignsData() {
    const tableContainer = document.getElementById("campaigns-table-container");
    if (tableContainer) {
        tableContainer.innerHTML = UI.renderLoading("Loading dynamic marketing campaigns and control metrics...");
    }

    try {
        const [camps, stats] = await Promise.all([
            API.getCampaigns(),
            API.getCampaignStats()
        ]);

        allCampaigns = camps || [];
        campaignStats = stats || {};

        renderOverviewKPIs(campaignStats);
        applyCampaignFilters();
        renderCampaignCharts(allCampaigns);
    } catch (err) {
        console.error("Failed to load campaigns data:", err);
        if (tableContainer) {
            tableContainer.innerHTML = UI.renderError("Failed to fetch campaigns: " + getReadableError(err), "loadCampaignsData()");
        }
    }
}

// ============================================================
// OVERVIEW KPI CARDS
// ============================================================
function renderOverviewKPIs(stats) {
    const container = document.getElementById("campaign-kpis");
    if (!container || !stats) return;

    container.innerHTML = `
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Total Campaigns</span>
                <div class="kpi-icon kpi-icon-primary"><i class="fa-solid fa-bullhorn"></i></div>
            </div>
            <div class="kpi-value">${stats.total_campaigns || 0}</div>
            <div class="kpi-desc">${stats.active_campaigns || 0} active, ${stats.completed_campaigns || 0} completed</div>
        </div>

        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Target Audience</span>
                <div class="kpi-icon kpi-icon-info"><i class="fa-solid fa-users-viewfinder"></i></div>
            </div>
            <div class="kpi-value">${UI.formatNumber(stats.total_targeted_customers || 0)}</div>
            <div class="kpi-desc">100% of customer database covered</div>
        </div>

        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Simulated Revenue</span>
                <div class="kpi-icon kpi-icon-success"><i class="fa-solid fa-dollar-sign"></i></div>
            </div>
            <div class="kpi-value">${UI.formatCurrency(stats.total_simulated_revenue || 0)}</div>
            <div class="kpi-desc">Across all executed campaigns</div>
        </div>

        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-label">Avg Conversion</span>
                <div class="kpi-icon kpi-icon-warning"><i class="fa-solid fa-chart-line"></i></div>
            </div>
            <div class="kpi-value">${stats.average_conversion_rate || 0}%</div>
            <div class="kpi-desc">Best: ${stats.best_campaign || "N/A"}</div>
        </div>
    `;
}

// ============================================================
// FILTER CAMPAIGNS
// ============================================================
function applyCampaignFilters() {
    const segFilter = (document.getElementById("filter-camp-segment")?.value || "").toLowerCase();
    const statusFilter = (document.getElementById("filter-camp-status")?.value || "").toLowerCase();
    const searchFilter = (document.getElementById("campaign-search")?.value || "").trim().toLowerCase();

    const filtered = allCampaigns.filter(c => {
        const matchesSeg = !segFilter || (c.target_segment && c.target_segment.toLowerCase().includes(segFilter));
        const matchesStatus = !statusFilter || (c.status && c.status.toLowerCase() === statusFilter);
        const matchesSearch = !searchFilter ||
            (c.campaign_name && c.campaign_name.toLowerCase().includes(searchFilter)) ||
            (c.product_category && c.product_category.toLowerCase().includes(searchFilter)) ||
            (c.offer && c.offer.toLowerCase().includes(searchFilter));

        return matchesSeg && matchesStatus && matchesSearch;
    });

    renderCampaignsTable(filtered);
}

// ============================================================
// STATUS BADGES
// ============================================================
function getStatusBadge(status) {
    const s = (status || "").toLowerCase();
    if (s === "active") {
        return `<span class="badge" style="background:#dcfce7; color:#15803d; border:1px solid #bbf7d0;"><i class="fa-solid fa-circle-play me-1"></i>Active</span>`;
    } else if (s === "completed") {
        return `<span class="badge" style="background:#f3e8ff; color:#7e22ce; border:1px solid #e9d5ff;"><i class="fa-solid fa-check-double me-1"></i>Completed</span>`;
    } else if (s === "scheduled") {
        return `<span class="badge" style="background:#e0f2fe; color:#0369a1; border:1px solid #bae6fd;"><i class="fa-solid fa-clock me-1"></i>Scheduled</span>`;
    } else if (s === "paused") {
        return `<span class="badge" style="background:#ffedd5; color:#c2410c; border:1px solid #fed7aa;"><i class="fa-solid fa-circle-pause me-1"></i>Paused</span>`;
    } else {
        return `<span class="badge" style="background:#f1f5f9; color:#475569; border:1px solid #e2e8f0;"><i class="fa-solid fa-file-lines me-1"></i>Draft</span>`;
    }
}

// ============================================================
// CAMPAIGNS TABLE
// ============================================================
function renderCampaignsTable(campaigns) {
    const container = document.getElementById("campaigns-table-container");
    if (!container) return;

    if (!campaigns || campaigns.length === 0) {
        container.innerHTML = UI.renderEmpty(
            "No Campaigns Found",
            "No campaigns match your selected search or filter criteria."
        );
        return;
    }

    const rows = campaigns.map(c => {
        const perf = c.latest_performance;
        const convRate = perf ? `${perf.conversion_rate}%` : `<span style="color:var(--slate-400);">--</span>`;
        const rev = perf ? UI.formatCurrency(perf.revenue) : `<span style="color:var(--slate-400);">--</span>`;

        return `
            <tr>
                <td>
                    <div style="font-weight:700; color:var(--slate-900); font-size:0.9375rem;">${c.campaign_name}</div>
                    <div style="font-size:0.75rem; color:var(--slate-500); margin-top:0.15rem;">
                        <i class="fa-solid fa-tag me-1"></i>${c.product_category || "General"}
                    </div>
                </td>
                <td>${UI.getSegmentBadge(c.target_segment)}</td>
                <td>
                    <span class="badge badge-channel">
                        <i class="fa-solid fa-paper-plane me-1"></i>${c.marketing_channel}
                    </span>
                </td>
                <td style="max-width:200px;">
                    <span style="font-size:0.8125rem; color:var(--slate-700);">${c.offer}</span>
                </td>
                <td>
                    <strong style="color:var(--primary); font-size:0.95rem;">${c.target_customer_count}</strong>
                    <span style="font-size:0.75rem; color:var(--slate-500);">buyers</span>
                </td>
                <td>${getStatusBadge(c.status)}</td>
                <td>
                    <div style="font-size:0.8125rem;">
                        <div><strong>${convRate}</strong> conv.</div>
                        <div style="color:var(--emerald-600); font-size:0.75rem;">${rev}</div>
                    </div>
                </td>
                <td>
                    <div style="display:flex; gap:0.35rem;">
                        <button type="button" class="btn btn-sm btn-outline btn-detail" data-action="detail" data-id="${c.id}" onclick="openCampaignDetailModal(${c.id})" title="View Details & Control">
                            <i class="fa-solid fa-sliders" style="pointer-events: none;"></i>
                        </button>
                        <button type="button" class="btn btn-sm btn-primary btn-simulate" data-action="simulate" data-id="${c.id}" onclick="quickSimulateCampaign(${c.id})" title="Simulate Campaign Funnel">
                            <i class="fa-solid fa-play" style="pointer-events: none;"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `;
    }).join("");

    container.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>Campaign Name</th>
                    <th>Target Segment</th>
                    <th>Channel</th>
                    <th>Offer</th>
                    <th>Audience</th>
                    <th>Status</th>
                    <th>Simulated Perf.</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}

// ============================================================
// CAMPAIGN CHARTS
// ============================================================
function renderCampaignCharts(campaigns) {
    if (!campaigns || campaigns.length === 0) return;

    // 1. Revenue by Top Campaigns
    const campsWithPerf = campaigns.filter(c => c.latest_performance && c.latest_performance.revenue > 0);
    campsWithPerf.sort((a, b) => b.latest_performance.revenue - a.latest_performance.revenue);
    const topCamps = campsWithPerf.slice(0, 7);

    const revCanvas = document.getElementById("chart-campaign-revenue");
    if (revCanvas) {
        if (chartRevenue) chartRevenue.destroy();
        chartRevenue = new Chart(revCanvas, {
            type: "bar",
            data: {
                labels: topCamps.map(c => c.campaign_name.length > 20 ? c.campaign_name.substring(0, 18) + "..." : c.campaign_name),
                datasets: [{
                    label: "Simulated Revenue ($)",
                    data: topCamps.map(c => c.latest_performance.revenue),
                    backgroundColor: "rgba(37, 99, 235, 0.85)",
                    borderColor: "rgba(37, 99, 235, 1)",
                    borderWidth: 1,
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

    // 2. Conversion by Channel
    const channelMap = {};
    campaigns.forEach(c => {
        const ch = c.marketing_channel;
        if (!channelMap[ch]) {
            channelMap[ch] = { reached: 0, converted: 0 };
        }
        if (c.latest_performance) {
            channelMap[ch].reached += c.latest_performance.reached;
            channelMap[ch].converted += c.latest_performance.converted;
        }
    });

    const chLabels = Object.keys(channelMap);
    const chConvRates = chLabels.map(ch => {
        const data = channelMap[ch];
        return data.reached > 0 ? parseFloat(((data.converted / data.reached) * 100).toFixed(2)) : 0;
    });

    const chCanvas = document.getElementById("chart-channel-performance");
    if (chCanvas) {
        if (chartChannel) chartChannel.destroy();
        chartChannel = new Chart(chCanvas, {
            type: "bar",
            data: {
                labels: chLabels,
                datasets: [{
                    label: "Conversion Rate (%)",
                    data: chConvRates,
                    backgroundColor: [
                        "rgba(16, 185, 129, 0.85)",
                        "rgba(14, 165, 233, 0.85)",
                        "rgba(245, 158, 11, 0.85)",
                        "rgba(139, 92, 246, 0.85)"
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
                            label: (ctx) => ` Conversion Rate: ${ctx.raw}%`
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: (v) => `${v}%`
                        }
                    }
                }
            }
        });
    }
}

// ============================================================
// CREATE CAMPAIGN MODAL (OPEN / CLOSE / SUBMIT)
// ============================================================
function openCreateCampaignModal() {
    const modal = document.getElementById("create-campaign-modal");
    if (modal) {
        modal.style.display = "flex";
        modal.classList.add("active");
        document.body.classList.add("modal-open");
    }
}

function closeCreateCampaignModal() {
    const modal = document.getElementById("create-campaign-modal");
    if (modal) {
        modal.style.display = "none";
        modal.classList.remove("active");
        document.body.classList.remove("modal-open");
    }
}

async function handleCreateCampaignSubmit(event) {
    if (event) {
        event.preventDefault();
    }

    if (isCreatingCampaign) {
        console.warn("Create campaign submission already in progress.");
        return;
    }

    isCreatingCampaign = true;

    try {
        const nameElement = document.getElementById("new-camp-name");
        const segmentElement = document.getElementById("new-camp-segment");
        const channelElement = document.getElementById("new-camp-channel");
        const categoryElement = document.getElementById("new-camp-category");
        const offerElement = document.getElementById("new-camp-offer");
        const objectiveElement = document.getElementById("new-camp-objective");
        const strategyElement = document.getElementById("new-camp-strategy");
        const messageElement = document.getElementById("new-camp-message");
        const startElement = document.getElementById("new-camp-start");
        const endElement = document.getElementById("new-camp-end");

        if (
            !nameElement ||
            !segmentElement ||
            !channelElement ||
            !categoryElement ||
            !offerElement ||
            !objectiveElement ||
            !strategyElement ||
            !messageElement
        ) {
            console.error("Create Campaign form fields are missing.");
            UI.showToast("Campaign form is incomplete. Please check the form fields.", "danger");
            return;
        }

        const payload = {
            campaign_name: nameElement.value.trim(),
            target_segment: segmentElement.value,
            marketing_channel: channelElement.value,
            product_category: categoryElement.value,
            offer: offerElement.value.trim(),
            objective: objectiveElement.value.trim(),
            strategy: strategyElement.value.trim(),
            marketing_message: messageElement.value.trim(),
            start_date: (startElement?.value && startElement.value.trim()) ? startElement.value.trim() : null,
            end_date: (endElement?.value && endElement.value.trim()) ? endElement.value.trim() : null,
            status: "Draft"
        };

        console.log("Campaign payload:", payload);

        // Field validations
        if (!payload.campaign_name || payload.campaign_name.length < 2) {
            UI.showToast("Please enter a campaign name (minimum 2 characters).", "warning");
            nameElement.focus();
            return;
        }

        if (!payload.target_segment) {
            UI.showToast("Please select a target segment.", "warning");
            segmentElement.focus();
            return;
        }

        if (!payload.marketing_channel) {
            UI.showToast("Please select a marketing channel.", "warning");
            channelElement.focus();
            return;
        }

        if (!payload.product_category) {
            UI.showToast("Please select a product category.", "warning");
            categoryElement.focus();
            return;
        }

        if (!payload.offer || payload.offer.length < 3) {
            UI.showToast("Please enter an offer (minimum 3 characters).", "warning");
            offerElement.focus();
            return;
        }

        if (!payload.objective || payload.objective.length < 5) {
            UI.showToast("Please enter an objective (minimum 5 characters).", "warning");
            objectiveElement.focus();
            return;
        }

        if (!payload.strategy || payload.strategy.length < 5) {
            UI.showToast("Please enter a strategy (minimum 5 characters).", "warning");
            strategyElement.focus();
            return;
        }

        if (!payload.marketing_message || payload.marketing_message.length < 10) {
            UI.showToast("Please enter marketing message copy (minimum 10 characters).", "warning");
            messageElement.focus();
            return;
        }

        if (payload.start_date && payload.end_date && payload.end_date < payload.start_date) {
            UI.showToast("End date cannot be earlier than start date.", "warning");
            endElement.focus();
            return;
        }

        UI.showToast("Creating campaign...", "info");

        const created = await API.createCampaign(payload);

        UI.showToast(
            `Campaign '${created.campaign_name}' created with ${created.target_customer_count} targeted customers!`,
            "success"
        );

        closeCreateCampaignModal();

        const form = document.getElementById("create-campaign-form");
        if (form) {
            form.reset();
        }

        await loadCampaignsData();
    } catch (err) {
        console.error("Create campaign error:", err);
        UI.showToast(
            "Failed to create campaign: " + getReadableError(err),
            "danger"
        );
    } finally {
        isCreatingCampaign = false;
    }
}

// ============================================================
// CAMPAIGN DETAIL MODAL
// ============================================================
async function openCampaignDetailModal(campaignId) {
    const numericId = parseInt(campaignId, 10);
    if (!numericId || isNaN(numericId) || numericId <= 0) {
        console.error("Invalid campaign ID for modal details:", campaignId);
        UI.showToast("Invalid campaign ID.", "danger");
        return;
    }

    const modal = document.getElementById("campaign-detail-modal");
    const modalBody = document.getElementById("modal-camp-body");
    const modalFooter = document.getElementById("modal-camp-footer");
    const modalName = document.getElementById("modal-camp-name");
    const modalBadges = document.getElementById("modal-camp-badges");

    if (!modal) return;
    modal.style.display = "flex";
    modal.classList.add("active");
    document.body.classList.add("modal-open");
    modalBody.innerHTML = UI.renderLoading("Loading campaign details & control analysis...");

    try {
        const camp = await API.getCampaign(numericId);
        currentModalCampaign = camp;

        modalName.textContent = camp.campaign_name;
        modalBadges.innerHTML = `
            ${getStatusBadge(camp.status)}
            ${UI.getSegmentBadge(camp.target_segment)}
            <span class="badge badge-channel"><i class="fa-solid fa-paper-plane me-1"></i>${camp.marketing_channel}</span>
        `;

        renderModalBody(camp);
        renderModalFooter(camp);
    } catch (err) {
        console.error("Failed to load campaign details:", err);
        modalBody.innerHTML = UI.renderError("Failed to load campaign: " + getReadableError(err));
    }
}

function closeCampaignDetailModal() {
    const modal = document.getElementById("campaign-detail-modal");
    if (modal) {
        modal.style.display = "none";
        modal.classList.remove("active");
        document.body.classList.remove("modal-open");
    }
    if (chartModalFunnel) {
        chartModalFunnel.destroy();
        chartModalFunnel = null;
    }
    currentModalCampaign = null;
}

// ============================================================
// RENDER MODAL BODY
// ============================================================
function renderModalBody(camp) {
    const modalBody = document.getElementById("modal-camp-body");
    if (!modalBody) return;

    const perf = camp.latest_performance;
    const ctrl = camp.control || {};

    let statusStyle = "background:#f1f5f9; color:#334155;";
    if (ctrl.status === "Excellent") statusStyle = "background:#dcfce7; color:#15803d; border:1px solid #bbf7d0;";
    else if (ctrl.status === "Good") statusStyle = "background:#e0f2fe; color:#0369a1; border:1px solid #bae6fd;";
    else if (ctrl.status === "Needs Improvement") statusStyle = "background:#fef3c7; color:#b45309; border:1px solid #fde68a;";
    else if (ctrl.status === "Poor") statusStyle = "background:#fee2e2; color:#b91c1c; border:1px solid #fecaca;";

    modalBody.innerHTML = `
        <!-- SOSTAC Alignment -->
        <div class="card" style="margin-bottom:1.25rem; background:#f8fafc;">
            <h4 style="font-size:0.95rem; font-weight:700; margin-bottom:0.75rem; color:var(--slate-800);">
                <i class="fa-solid fa-compass-drafting text-primary me-2"></i>SOSTAC Strategic Blueprint Connection
            </h4>
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:0.75rem; font-size:0.8125rem;">
                <div>
                    <span style="color:var(--slate-500); display:block; font-weight:600;">Objective (O):</span>
                    <span style="color:var(--slate-800);">${camp.objective}</span>
                </div>
                <div>
                    <span style="color:var(--slate-500); display:block; font-weight:600;">Strategy (S):</span>
                    <span style="color:var(--slate-800);">${camp.strategy}</span>
                </div>
                <div>
                    <span style="color:var(--slate-500); display:block; font-weight:600;">Offer & Tactics (T):</span>
                    <span style="color:var(--slate-800);">${camp.offer}</span>
                </div>
                <div>
                    <span style="color:var(--slate-500); display:block; font-weight:600;">Execution Timing (A):</span>
                    <span style="color:var(--slate-800);">${camp.start_date || "Ongoing"} to ${camp.end_date || "TBD"}</span>
                </div>
            </div>
            <div style="margin-top:0.75rem; padding-top:0.5rem; border-top:1px dashed var(--slate-200); font-size:0.8125rem;">
                <span style="color:var(--slate-500); font-weight:600;">Marketing Copy:</span>
                <p style="font-style:italic; color:var(--slate-700); margin:0.25rem 0 0 0;">"${camp.marketing_message}"</p>
            </div>
        </div>

        <!-- Multi-Stage Funnel Metrics -->
        <h4 style="font-size:0.95rem; font-weight:700; margin-bottom:0.75rem; color:var(--slate-800);">
            <i class="fa-solid fa-filter text-primary me-2"></i>Multi-Stage Funnel Metrics (Academic Simulation)
        </h4>

        ${perf ? `
            <div style="display:grid; grid-template-columns:repeat(6, 1fr); gap:0.5rem; margin-bottom:1.25rem; text-align:center;">
                <div style="background:#f8fafc; padding:0.75rem; border-radius:var(--radius-sm); border:1px solid var(--slate-200);">
                    <div style="font-size:0.7rem; color:var(--slate-500); font-weight:600; text-transform:uppercase;">1. Targeted</div>
                    <div style="font-size:1.15rem; font-weight:800; color:var(--slate-900); margin-top:0.2rem;">${perf.targeted}</div>
                    <div style="font-size:0.65rem; color:var(--slate-400);">100% Audience</div>
                </div>

                <div style="background:#f8fafc; padding:0.75rem; border-radius:var(--radius-sm); border:1px solid var(--slate-200);">
                    <div style="font-size:0.7rem; color:var(--slate-500); font-weight:600; text-transform:uppercase;">2. Reached</div>
                    <div style="font-size:1.15rem; font-weight:800; color:var(--primary); margin-top:0.2rem;">${perf.reached}</div>
                    <div style="font-size:0.65rem; color:var(--slate-500);">${perf.reach_rate}% Rate</div>
                </div>

                <div style="background:#f8fafc; padding:0.75rem; border-radius:var(--radius-sm); border:1px solid var(--slate-200);">
                    <div style="font-size:0.7rem; color:var(--slate-500); font-weight:600; text-transform:uppercase;">3. Opened</div>
                    <div style="font-size:1.15rem; font-weight:800; color:var(--amber-600); margin-top:0.2rem;">${perf.opened}</div>
                    <div style="font-size:0.65rem; color:var(--slate-500);">${perf.open_rate}% Rate</div>
                </div>

                <div style="background:#f8fafc; padding:0.75rem; border-radius:var(--radius-sm); border:1px solid var(--slate-200);">
                    <div style="font-size:0.7rem; color:var(--slate-500); font-weight:600; text-transform:uppercase;">4. Clicked</div>
                    <div style="font-size:1.15rem; font-weight:800; color:#8b5cf6; margin-top:0.2rem;">${perf.clicked}</div>
                    <div style="font-size:0.65rem; color:var(--slate-500);">${perf.ctr}% CTR</div>
                </div>

                <div style="background:#f8fafc; padding:0.75rem; border-radius:var(--radius-sm); border:1px solid var(--slate-200);">
                    <div style="font-size:0.7rem; color:var(--slate-500); font-weight:600; text-transform:uppercase;">5. Converted</div>
                    <div style="font-size:1.15rem; font-weight:800; color:var(--emerald-600); margin-top:0.2rem;">${perf.converted}</div>
                    <div style="font-size:0.65rem; color:var(--slate-500);">${perf.conversion_rate}% Conv.</div>
                </div>

                <div style="background:#ecfdf5; padding:0.75rem; border-radius:var(--radius-sm); border:1px solid #a7f3d0;">
                    <div style="font-size:0.7rem; color:var(--emerald-700); font-weight:600; text-transform:uppercase;">6. Revenue</div>
                    <div style="font-size:1.1rem; font-weight:800; color:var(--emerald-700); margin-top:0.2rem;">${UI.formatCurrency(perf.revenue)}</div>
                    <div style="font-size:0.65rem; color:var(--emerald-600);">$${perf.avg_revenue_per_conversion}/order</div>
                </div>
            </div>

            <div style="margin-bottom:1.5rem; height:180px; position:relative;">
                <canvas id="modal-funnel-canvas"></canvas>
            </div>
        ` : `
            <div class="card" style="text-align:center; padding:1.5rem; margin-bottom:1.25rem;">
                <p style="color:var(--slate-500); margin:0;">No simulation executed yet for this campaign.</p>
                <p style="font-size:0.8125rem; color:var(--slate-400);">Click 'Simulate Campaign' below to run the academic mathematical execution model.</p>
            </div>
        `}

        <!-- SOSTAC Control -->
        <div class="card" style="border-left:4px solid var(--primary); background:#ffffff;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
                <h4 style="font-size:0.95rem; font-weight:700; margin:0; color:var(--slate-800);">
                    <i class="fa-solid fa-gauge-high text-primary me-2"></i>SOSTAC Control & Optimization
                </h4>
                <span class="badge" style="${statusStyle}; font-weight:700; font-size:0.8125rem;">
                    Status: ${ctrl.status || "Pending"}
                </span>
            </div>

            <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin-bottom:1rem; font-size:0.8125rem;">
                <div style="background:#f8fafc; padding:0.75rem; border-radius:var(--radius-sm);">
                    <span style="color:var(--slate-500); display:block;">Primary KPI: <strong>${ctrl.primary_kpi || "Conversion Rate"}</strong></span>
                    <div style="font-size:1.15rem; font-weight:800; color:var(--slate-900); margin-top:0.2rem;">${ctrl.actual_kpi_value || 0}%</div>
                </div>

                <div style="background:#f8fafc; padding:0.75rem; border-radius:var(--radius-sm);">
                    <span style="color:var(--slate-500); display:block;">Industry Benchmark:</span>
                    <div style="font-size:1.15rem; font-weight:800; color:var(--slate-600); margin-top:0.2rem;">${ctrl.benchmark_value || 0}%</div>
                </div>
            </div>

            <!-- AI Insight -->
            <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:var(--radius-sm); padding:0.875rem;">
                <div style="font-weight:700; color:var(--primary); font-size:0.8125rem; margin-bottom:0.25rem;">
                    <i class="fa-solid fa-lightbulb me-1"></i>AI Marketing Optimization Insight:
                </div>
                <div style="font-size:0.8125rem; color:var(--slate-800); line-height:1.4;">
                    ${ctrl.optimization_recommendation || "Run simulation to generate optimization insight."}
                </div>
            </div>
        </div>
    `;

    // Render Funnel Chart
    if (perf) {
        setTimeout(() => {
            const canvas = document.getElementById("modal-funnel-canvas");
            if (canvas) {
                if (chartModalFunnel) chartModalFunnel.destroy();
                chartModalFunnel = new Chart(canvas, {
                    type: "bar",
                    data: {
                        labels: ["Targeted", "Reached", "Opened", "Clicked", "Converted"],
                        datasets: [{
                            label: "Customer Count",
                            data: [perf.targeted, perf.reached, perf.opened, perf.clicked, perf.converted],
                            backgroundColor: [
                                "rgba(100, 116, 139, 0.7)",
                                "rgba(37, 99, 235, 0.7)",
                                "rgba(217, 119, 6, 0.7)",
                                "rgba(139, 92, 246, 0.7)",
                                "rgba(16, 185, 129, 0.85)"
                            ],
                            borderRadius: 4
                        }]
                    },
                    options: {
                        indexAxis: "y",
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            x: { beginAtZero: true }
                        }
                    }
                });
            }
        }, 50);
    }
}

// ============================================================
// RENDER MODAL FOOTER
// ============================================================
function renderModalFooter(camp) {
    const modalFooter = document.getElementById("modal-camp-footer");
    if (!modalFooter) return;

    modalFooter.innerHTML = `
        <div style="display:flex; gap:0.5rem;">
            <button type="button" class="btn btn-primary" onclick="simulateModalCampaign(${camp.id})">
                <i class="fa-solid fa-play me-1"></i> Simulate Campaign
            </button>

            ${camp.status === "Active" ? `
                <button type="button" class="btn btn-outline text-warning" onclick="pauseModalCampaign(${camp.id})">
                    <i class="fa-solid fa-pause me-1"></i> Pause
                </button>
            ` : ""}

            ${camp.status !== "Completed" ? `
                <button type="button" class="btn btn-outline text-success" onclick="completeModalCampaign(${camp.id})">
                    <i class="fa-solid fa-check me-1"></i> Complete
                </button>
            ` : ""}
        </div>

        <button type="button" class="btn btn-outline" onclick="closeCampaignDetailModal()">Close</button>
    `;
}

// ============================================================
// SIMULATION / LIFECYCLE CONTROLS
// ============================================================
async function quickSimulateCampaign(campaignId) {
    if (isSimulatingCampaign) {
        console.warn("Campaign simulation already in progress.");
        return;
    }

    const numericId = parseInt(campaignId, 10);
    if (!numericId || isNaN(numericId) || numericId <= 0) {
        console.error("Invalid campaign ID for simulation:", campaignId);
        UI.showToast("Invalid campaign ID.", "danger");
        return;
    }

    console.log("Simulating campaign ID:", numericId);

    const confirmed = confirm(
        "Academic Simulation Notice:\n\n" +
        "This will simulate campaign execution using the target audience.\n" +
        "No real emails, SMS, or WhatsApp messages are transmitted.\n\n" +
        "Proceed with execution simulation?"
    );

    if (!confirmed) return;

    isSimulatingCampaign = true;

    try {
        UI.showToast("Running campaign funnel simulation...", "info");

        console.log("Calling simulation API for campaign:", numericId);

        const updated = await API.simulateCampaign(numericId);

        console.log("Simulation response:", updated);

        UI.showToast(
            `Simulation complete! Generated ${updated.latest_performance?.converted || 0} conversions.`,
            "success"
        );

        await loadCampaignsData();

    } catch (err) {
        console.error("Simulation failed:", err);

        UI.showToast(
            "Simulation failed: " + getReadableError(err),
            "danger"
        );
    } finally {
        isSimulatingCampaign = false;
    }
}

async function simulateModalCampaign(campaignId) {
    const numericId = parseInt(campaignId, 10);
    if (!numericId || isNaN(numericId) || numericId <= 0) {
        console.error("Invalid campaign ID for modal simulation:", campaignId);
        UI.showToast("Invalid campaign ID.", "danger");
        return;
    }

    const confirmed = confirm(
        "This will simulate campaign performance using the target customer audience.\n\n" +
        "Execute realistic simulation model?"
    );

    if (!confirmed) return;

    try {
        UI.showToast("Simulating campaign...", "info");

        console.log("Calling simulation API for campaign (modal):", numericId);

        const updated = await API.simulateCampaign(numericId);

        console.log("Modal simulation response:", updated);

        currentModalCampaign = updated;
        renderModalBody(updated);
        renderModalFooter(updated);
        UI.showToast("Campaign simulation updated!", "success");
        await loadCampaignsData();
    } catch (err) {
        console.error("Modal simulation error:", err);
        UI.showToast("Simulation error: " + getReadableError(err), "danger");
    }
}

async function pauseModalCampaign(campaignId) {
    const numericId = parseInt(campaignId, 10);
    if (!numericId || isNaN(numericId) || numericId <= 0) {
        console.error("Invalid campaign ID for pause:", campaignId);
        UI.showToast("Invalid campaign ID.", "danger");
        return;
    }

    try {
        const updated = await API.pauseCampaign(numericId);
        currentModalCampaign = updated;
        renderModalBody(updated);
        renderModalFooter(updated);
        UI.showToast("Campaign paused.", "warning");
        await loadCampaignsData();
    } catch (err) {
        console.error("Pause error:", err);
        UI.showToast("Pause failed: " + getReadableError(err), "danger");
    }
}

async function completeModalCampaign(campaignId) {
    const numericId = parseInt(campaignId, 10);
    if (!numericId || isNaN(numericId) || numericId <= 0) {
        console.error("Invalid campaign ID for completion:", campaignId);
        UI.showToast("Invalid campaign ID.", "danger");
        return;
    }

    try {
        const updated = await API.completeCampaign(numericId);
        currentModalCampaign = updated;
        renderModalBody(updated);
        renderModalFooter(updated);
        UI.showToast("Campaign marked as completed!", "success");
        await loadCampaignsData();
    } catch (err) {
        console.error("Completion error:", err);
        UI.showToast("Completion error: " + getReadableError(err), "danger");
    }
}

// ============================================================
// GLOBAL FUNCTION EXPORTS FOR INLINE ONCLICK HANDLERS
// ============================================================
window.openCreateCampaignModal = openCreateCampaignModal;
window.closeCreateCampaignModal = closeCreateCampaignModal;
window.handleCreateCampaignSubmit = handleCreateCampaignSubmit;
window.openCampaignDetailModal = openCampaignDetailModal;
window.closeCampaignDetailModal = closeCampaignDetailModal;
window.quickSimulateCampaign = quickSimulateCampaign;
window.simulateModalCampaign = simulateModalCampaign;
window.pauseModalCampaign = pauseModalCampaign;
window.completeModalCampaign = completeModalCampaign;
window.loadCampaignsData = loadCampaignsData;
window.applyCampaignFilters = applyCampaignFilters;
window.getReadableError = getReadableError;