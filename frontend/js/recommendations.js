/**
 * Recommendations Page Controller.
 * Manages personalized recommendation cards, multi-facet filtering, and pagination.
 */

let recCurrentPage = 1;
let recCurrentLimit = 9;
let campaignSearchTimer = null;

document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("filter-rec-segment").addEventListener("change", () => {
        recCurrentPage = 1;
        loadRecommendations();
    });

    document.getElementById("filter-rec-category").addEventListener("change", () => {
        recCurrentPage = 1;
        loadRecommendations();
    });

    document.getElementById("filter-rec-campaign").addEventListener("input", () => {
        clearTimeout(campaignSearchTimer);
        campaignSearchTimer = setTimeout(() => {
            recCurrentPage = 1;
            loadRecommendations();
        }, 300);
    });

    document.getElementById("filter-rec-limit").addEventListener("change", (e) => {
        recCurrentLimit = parseInt(e.target.value) || 9;
        recCurrentPage = 1;
        loadRecommendations();
    });

    loadRecommendations();
});

async function loadRecommendations() {
    const gridContainer = document.getElementById("recommendations-grid");
    const paginationContainer = document.getElementById("rec-pagination");

    gridContainer.innerHTML = UI.renderLoading("Loading personalized marketing strategies...");

    const segment = document.getElementById("filter-rec-segment").value;
    const category = document.getElementById("filter-rec-category").value;
    const campaign = document.getElementById("filter-rec-campaign").value.trim();

    const params = {
        page: recCurrentPage,
        limit: recCurrentLimit
    };
    if (segment) params.segment = segment;
    if (category) params.category = category;
    if (campaign) params.campaign = campaign;

    try {
        const response = await API.getRecommendations(params);
        renderRecommendationsGrid(response.data);
        renderRecPagination(response.pagination);
    } catch (err) {
        gridContainer.innerHTML = UI.renderError("Failed to load recommendations: " + err.message, "loadRecommendations()");
        paginationContainer.style.display = "none";
    }
}

function renderRecommendationsGrid(records) {
    const grid = document.getElementById("recommendations-grid");
    if (!grid) return;

    if (!records || records.length === 0) {
        grid.innerHTML = `
            <div class="card" style="grid-column: 1 / -1;">
                ${UI.renderEmpty("No Recommendations Found", "No strategy records match your filter criteria.")}
            </div>
        `;
        return;
    }

    const cardsHtml = records.map(r => `
        <div class="rec-card">
            <div>
                <div class="rec-header">
                    <div>
                        <h4 style="font-size: 1.05rem; font-weight: 700; color: var(--slate-900);">${r.customer_name || r.customer_id}</h4>
                        <span style="font-size: 0.775rem; color: var(--slate-500); font-family: var(--font-mono);">${r.customer_id}</span>
                    </div>
                    ${UI.getSegmentBadge(r.segment)}
                </div>

                <div style="font-size: 0.8125rem; color: var(--slate-600); margin-bottom: 0.5rem;">
                    <strong>Campaign:</strong> ${r.campaign_name}
                </div>

                <div style="display: flex; gap: 0.4rem; flex-wrap: wrap; margin-bottom: 0.75rem;">
                    <span class="badge badge-channel"><i class="fa-solid fa-paper-plane me-1"></i>${r.marketing_channel.split('+')[0].trim()}</span>
                    <span class="badge" style="background: var(--slate-100); color: var(--slate-700);">${r.product_category}</span>
                </div>

                <div class="rec-offer-badge">
                    <i class="fa-solid fa-gift me-1"></i> ${r.offer}
                </div>

                <p style="font-size: 0.8125rem; color: var(--slate-600); font-style: italic; line-height: 1.4; margin-top: 0.5rem; background: var(--slate-50); padding: 0.75rem; border-radius: var(--radius-sm); border-left: 3px solid var(--primary);">
                    "${r.marketing_message.length > 120 ? r.marketing_message.substring(0, 120) + '...' : r.marketing_message}"
                </p>
            </div>

            <div style="margin-top: 1.25rem; padding-top: 0.75rem; border-top: 1px solid var(--slate-100); display: flex; align-items: center; justify-content: space-between;">
                <div style="font-size: 0.75rem; color: var(--slate-500);">
                    KPI: <strong>${r.primary_kpi}</strong>
                </div>
                <a href="marketing-strategy.html?customer_id=${encodeURIComponent(r.customer_id)}" class="btn btn-sm btn-primary">
                    SOSTAC Strategy <i class="fa-solid fa-arrow-right"></i>
                </a>
            </div>
        </div>
    `).join("");

    grid.innerHTML = cardsHtml;
}

function renderRecPagination(meta) {
    const container = document.getElementById("rec-pagination");
    const infoEl = document.getElementById("rec-pagination-info");
    const navEl = document.getElementById("rec-pagination-nav");

    if (!meta || meta.total === 0) {
        container.style.display = "none";
        return;
    }

    container.style.display = "flex";
    const start = (meta.page - 1) * meta.limit + 1;
    const end = Math.min(meta.page * meta.limit, meta.total);
    infoEl.textContent = `Showing ${start} to ${end} of ${meta.total} recommendations`;

    let navHtml = `
        <button class="pagination-btn" ${meta.page === 1 ? "disabled" : ""} onclick="changeRecPage(${meta.page - 1})">
            <i class="fa-solid fa-chevron-left"></i>
        </button>
    `;

    const maxBtns = 5;
    let startPage = Math.max(1, meta.page - Math.floor(maxBtns / 2));
    let endPage = Math.min(meta.total_pages, startPage + maxBtns - 1);
    if (endPage - startPage + 1 < maxBtns) startPage = Math.max(1, endPage - maxBtns + 1);

    for (let p = startPage; p <= endPage; p++) {
        navHtml += `
            <button class="pagination-btn ${p === meta.page ? "active" : ""}" onclick="changeRecPage(${p})">
                ${p}
            </button>
        `;
    }

    navHtml += `
        <button class="pagination-btn" ${meta.page === meta.total_pages ? "disabled" : ""} onclick="changeRecPage(${meta.page + 1})">
            <i class="fa-solid fa-chevron-right"></i>
        </button>
    `;

    navEl.innerHTML = navHtml;
}

function changeRecPage(p) {
    recCurrentPage = p;
    loadRecommendations();
    window.scrollTo({ top: 0, behavior: "smooth" });
}
