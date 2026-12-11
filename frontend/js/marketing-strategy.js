/**
 * Personalized Marketing Strategy (SOSTAC) Controller.
 * Powers customer selection, customer profile inspection, and renders the
 * 6-stage SOSTAC digital marketing framework based on real database records.
 */

let allCustomersList = [];

document.addEventListener("DOMContentLoaded", async () => {
    await initMarketingStrategyPage();
});

async function initMarketingStrategyPage() {
    const selectEl = document.getElementById("customer-select");

    try {
        // Load initial customer batch to populate dropdown
        const response = await API.getCustomers({ limit: 100 });
        allCustomersList = response.data;

        if (!allCustomersList || allCustomersList.length === 0) {
            selectEl.innerHTML = `<option value="">No customers available</option>`;
            return;
        }

        selectEl.innerHTML = allCustomersList.map(c => `
            <option value="${c.customer_id}">
                ${c.customer_id} - ${c.name} (${c.segment || 'Unsegmented'}) - ${c.favorite_category}
            </option>
        `).join("");

        // Check if customer_id specified in URL query
        const urlParams = new URLSearchParams(window.location.search);
        const urlCid = urlParams.get("customer_id");

        if (urlCid) {
            selectEl.value = urlCid;
        }

        selectEl.addEventListener("change", () => {
            loadStrategyForSelectedCustomer();
        });

        await loadStrategyForSelectedCustomer();

    } catch (err) {
        console.error("Initialization error:", err);
        UI.showToast("Failed to load customer list: " + err.message, "error");
    }
}

async function selectPresetCohort(cohortType) {
    const selectEl = document.getElementById("customer-select");
    const match = allCustomersList.find(c => c.segment && c.segment.toLowerCase().includes(cohortType.toLowerCase()));
    if (match) {
        selectEl.value = match.customer_id;
        await loadStrategyForSelectedCustomer();
    } else {
        UI.showToast(`No customer found for cohort: ${cohortType}`, "warning");
    }
}

async function loadStrategyForSelectedCustomer() {
    const selectEl = document.getElementById("customer-select");
    const customerId = selectEl.value;

    if (!customerId) return;

    const bannerContainer = document.getElementById("customer-profile-banner");
    const sostacContainer = document.getElementById("sostac-cards-container");

    bannerContainer.innerHTML = UI.renderLoading("Loading customer profile...");
    sostacContainer.innerHTML = UI.renderLoading("Loading SOSTAC marketing plan...");

    try {
        const [customer, strategy] = await Promise.all([
            API.getCustomer(customerId),
            API.getRecommendation(customerId)
        ]);

        renderCustomerProfileBanner(customer);
        renderSOSTACCards(customer, strategy);

    } catch (err) {
        console.error("Strategy load error:", err);
        bannerContainer.innerHTML = UI.renderError("Failed to load customer profile: " + err.message);
        sostacContainer.innerHTML = UI.renderError("Failed to load SOSTAC strategy: " + err.message);
    }
}

function renderCustomerProfileBanner(c) {
    const banner = document.getElementById("customer-profile-banner");
    if (!banner) return;

    banner.innerHTML = `
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 1rem; border-bottom: 1px solid var(--slate-100); padding-bottom: 1rem; margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; gap: 1rem;">
                <div style="width: 48px; height: 48px; border-radius: var(--radius-md); background: linear-gradient(135deg, var(--primary), #818cf8); color: var(--white); display: flex; align-items: center; justify-content: center; font-size: 1.35rem; font-weight: 700;">
                    ${c.name.charAt(0)}
                </div>
                <div>
                    <h3 style="font-size: 1.2rem; font-weight: 700; color: var(--slate-900);">${c.name}</h3>
                    <div style="font-size: 0.8125rem; color: var(--slate-500);">
                        ID: <strong>${c.customer_id}</strong> &bull; ${c.gender}, ${c.age} years old &bull; Category: <span class="badge badge-channel">${c.favorite_category}</span>
                    </div>
                </div>
            </div>

            <div>
                <span style="font-size: 0.75rem; color: var(--slate-500); text-transform: uppercase; font-weight: 600;">AI Cluster:</span>
                <div style="margin-top: 0.2rem;">${UI.getSegmentBadge(c.segment)}</div>
            </div>
        </div>

        <div class="customer-detail-grid" style="margin-bottom: 0;">
            <div class="detail-item">
                <div class="detail-label">Total Spend (LTV)</div>
                <div class="detail-value" style="color: var(--slate-900);">${UI.formatCurrency(c.total_spent)}</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Order Cadence</div>
                <div class="detail-value">${c.purchase_frequency} completed orders</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Recency Gap</div>
                <div class="detail-value">${c.last_purchase_days} days since last purchase</div>
            </div>
            <div class="detail-item">
                <div class="detail-label">Monthly Income</div>
                <div class="detail-value">${UI.formatCurrency(c.income)}</div>
            </div>
        </div>
    `;
}

function renderSOSTACCards(c, s) {
    const container = document.getElementById("sostac-cards-container");
    if (!container || !s) return;

    container.innerHTML = `
        <!-- S: Situation Analysis -->
        <div class="sostac-card">
            <div class="sostac-stage-letter">S</div>
            <h3 class="sostac-title">Situation Analysis</h3>
            <div class="sostac-subtitle">Behavioral Baseline & Customer Standing</div>
            <div class="sostac-content">
                <p>${s.situation_analysis}</p>
                <div class="sostac-tag"><i class="fa-solid fa-chart-line me-1"></i> Data Signal: Recency ${c.last_purchase_days}d, Freq ${c.purchase_frequency}</div>
            </div>
        </div>

        <!-- O: Objectives -->
        <div class="sostac-card">
            <div class="sostac-stage-letter" style="background: linear-gradient(135deg, #0284c7, #38bdf8);">O</div>
            <h3 class="sostac-title">Objectives</h3>
            <div class="sostac-subtitle">Target Marketing Goals</div>
            <div class="sostac-content">
                <p><strong>Primary Goal:</strong></p>
                <p>${s.objective}</p>
                <div class="sostac-tag" style="background: #e0f2fe; color: #0369a1;"><i class="fa-solid fa-bullseye me-1"></i> Segment Goal</div>
            </div>
        </div>

        <!-- S: Strategy -->
        <div class="sostac-card">
            <div class="sostac-stage-letter" style="background: linear-gradient(135deg, #7c3aed, #a78bfa);">S</div>
            <h3 class="sostac-title">Strategy</h3>
            <div class="sostac-subtitle">Strategic Positioning Framework</div>
            <div class="sostac-content">
                <p><strong>Overarching Posture:</strong></p>
                <p>${s.strategy}</p>
                <div class="sostac-tag" style="background: #f5f3ff; color: #6d28d9;"><i class="fa-solid fa-compass me-1"></i> Strategic Focus</div>
            </div>
        </div>

        <!-- T: Tactics -->
        <div class="sostac-card">
            <div class="sostac-stage-letter" style="background: linear-gradient(135deg, #059669, #34d399);">T</div>
            <h3 class="sostac-title">Tactics</h3>
            <div class="sostac-subtitle">Marketing Methods & Channels</div>
            <div class="sostac-content">
                <p><strong>Mechanisms:</strong></p>
                <p>${s.tactics}</p>
                <div class="sostac-tag" style="background: #ecfdf5; color: #047857;"><i class="fa-solid fa-network-wired me-1"></i> Multi-Touchpoint</div>
            </div>
        </div>

        <!-- A: Action -->
        <div class="sostac-card" style="grid-column: span 2;">
            <div class="sostac-stage-letter" style="background: linear-gradient(135deg, #ea580c, #fb923c);">A</div>
            <h3 class="sostac-title">Action (Campaign & Copy Blueprint)</h3>
            <div class="sostac-subtitle">Campaign Execution & Delivery Parameters</div>
            <div class="sostac-content">
                <div class="customer-detail-grid" style="margin-bottom: 1rem; background: var(--white); padding: 0.5rem; border-radius: var(--radius-sm);">
                    <div>
                        <span class="detail-label">Campaign Title:</span>
                        <div style="font-weight: 700; color: var(--slate-900); font-size: 0.95rem;">${s.campaign_name}</div>
                    </div>
                    <div>
                        <span class="detail-label">Delivery Channel:</span>
                        <div style="font-weight: 600; color: var(--primary); font-size: 0.95rem;">${s.marketing_channel}</div>
                    </div>
                    <div>
                        <span class="detail-label">Recommended Offer:</span>
                        <div style="font-weight: 600; color: var(--success); font-size: 0.9rem;">${s.offer}</div>
                    </div>
                    <div>
                        <span class="detail-label">Suggested Timing:</span>
                        <div style="font-size: 0.85rem; color: var(--slate-700);">${s.suggested_timing}</div>
                    </div>
                </div>

                <div class="message-box" style="margin-top: 0.5rem; background: #ffffff;">
                    <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: var(--slate-500); margin-bottom: 0.35rem;">
                        <i class="fa-regular fa-envelope me-1"></i> Personalized Message Copy:
                    </div>
                    "${s.marketing_message}"
                </div>
            </div>
        </div>

        <!-- C: Control -->
        <div class="sostac-card">
            <div class="sostac-stage-letter" style="background: linear-gradient(135deg, #db2777, #f472b6);">C</div>
            <h3 class="sostac-title">Control & KPI Tracking</h3>
            <div class="sostac-subtitle">Performance Governance & Measurement</div>
            <div class="sostac-content">
                <p style="margin-bottom: 0.5rem;">
                    <span style="font-size: 0.75rem; text-transform: uppercase; color: var(--slate-500); font-weight: 700;">Primary Metric:</span><br>
                    <strong style="color: var(--primary); font-size: 1.05rem;">${s.primary_kpi}</strong>
                </p>
                <p>
                    <span style="font-size: 0.75rem; text-transform: uppercase; color: var(--slate-500); font-weight: 700;">Secondary KPIs:</span><br>
                    <span style="font-size: 0.85rem; color: var(--slate-700);">${s.secondary_kpis}</span>
                </p>
                <div class="sostac-tag" style="background: #fdf2f8; color: #be185d;"><i class="fa-solid fa-chart-pie me-1"></i> Governance</div>
            </div>
        </div>
    `;
}

