/**
 * Customers Directory Page Controller.
 * Handles customer table data fetching, real-time filtering, pagination, and detail views.
 */

let currentPage = 1;
let currentLimit = 20;
let searchDebounceTimer = null;

document.addEventListener("DOMContentLoaded", () => {
    // Check URL parameters for pre-filters
    const urlParams = new URLSearchParams(window.location.search);
    const initialSearch = urlParams.get("search");
    const initialSegment = urlParams.get("segment");

    if (initialSearch) {
        document.getElementById("customer-search").value = initialSearch;
    }
    if (initialSegment) {
        document.getElementById("filter-segment").value = initialSegment;
    }

    // Attach event listeners
    const searchInput = document.getElementById("customer-search");
    searchInput.addEventListener("input", () => {
        clearTimeout(searchDebounceTimer);
        searchDebounceTimer = setTimeout(() => {
            currentPage = 1;
            loadCustomers();
        }, 300);
    });

    document.getElementById("filter-segment").addEventListener("change", () => {
        currentPage = 1;
        loadCustomers();
    });

    document.getElementById("filter-category").addEventListener("change", () => {
        currentPage = 1;
        loadCustomers();
    });

    document.getElementById("filter-limit").addEventListener("change", (e) => {
        currentLimit = parseInt(e.target.value) || 20;
        currentPage = 1;
        loadCustomers();
    });

    loadCustomers();
});

async function loadCustomers() {
    const tableContainer = document.getElementById("customers-table-container");
    const paginationContainer = document.getElementById("pagination-container");

    tableContainer.innerHTML = UI.renderLoading("Loading customer records...");

    const searchVal = document.getElementById("customer-search").value.trim();
    const segmentVal = document.getElementById("filter-segment").value;
    const categoryVal = document.getElementById("filter-category").value;

    const params = {
        page: currentPage,
        limit: currentLimit
    };
    if (searchVal) params.search = searchVal;
    if (segmentVal) params.segment = segmentVal;
    if (categoryVal) params.category = categoryVal;

    try {
        const response = await API.getCustomers(params);
        renderCustomerTable(response.data);
        renderPagination(response.pagination);
    } catch (err) {
        tableContainer.innerHTML = UI.renderError("Failed to load customer list: " + err.message, "loadCustomers()");
        paginationContainer.style.display = "none";
    }
}

function renderCustomerTable(customers) {
    const tableContainer = document.getElementById("customers-table-container");

    if (!customers || customers.length === 0) {
        tableContainer.innerHTML = UI.renderEmpty(
            "No Customers Found",
            "No customer records matched your selected search or filter criteria."
        );
        return;
    }

    const rows = customers.map(c => `
        <tr>
            <td><strong>${c.customer_id}</strong></td>
            <td><strong>${c.name}</strong></td>
            <td>${c.age}</td>
            <td>${c.gender}</td>
            <td>${UI.formatCurrency(c.income)}</td>
            <td><strong style="color: var(--slate-900);">${UI.formatCurrency(c.total_spent)}</strong></td>
            <td>${c.purchase_frequency} orders</td>
            <td>${c.last_purchase_days}d ago</td>
            <td><span class="badge badge-channel">${c.favorite_category}</span></td>
            <td>${UI.getSegmentBadge(c.segment)}</td>
            <td>
                <button class="btn btn-sm btn-outline" onclick="viewCustomerDetails('${c.customer_id}')">
                    <i class="fa-regular fa-eye"></i> View Details
                </button>
            </td>
        </tr>
    `).join("");

    tableContainer.innerHTML = `
        <table class="table">
            <thead>
                <tr>
                    <th>Customer ID</th>
                    <th>Name</th>
                    <th>Age</th>
                    <th>Gender</th>
                    <th>Income</th>
                    <th>Total Spent</th>
                    <th>Frequency</th>
                    <th>Last Purchase</th>
                    <th>Category</th>
                    <th>AI Segment</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                ${rows}
            </tbody>
        </table>
    `;
}

function renderPagination(meta) {
    const container = document.getElementById("pagination-container");
    const infoEl = document.getElementById("pagination-info");
    const navEl = document.getElementById("pagination-nav");

    if (!meta || meta.total === 0) {
        container.style.display = "none";
        return;
    }

    container.style.display = "flex";

    const start = (meta.page - 1) * meta.limit + 1;
    const end = Math.min(meta.page * meta.limit, meta.total);
    infoEl.textContent = `Showing ${start} to ${end} of ${meta.total} customers`;

    let navHtml = "";

    // Prev Button
    navHtml += `
        <button class="pagination-btn" ${meta.page === 1 ? "disabled" : ""} onclick="changePage(${meta.page - 1})">
            <i class="fa-solid fa-chevron-left"></i>
        </button>
    `;

    // Page window
    const maxBtns = 5;
    let startPage = Math.max(1, meta.page - Math.floor(maxBtns / 2));
    let endPage = Math.min(meta.total_pages, startPage + maxBtns - 1);

    if (endPage - startPage + 1 < maxBtns) {
        startPage = Math.max(1, endPage - maxBtns + 1);
    }

    if (startPage > 1) {
        navHtml += `<button class="pagination-btn" onclick="changePage(1)">1</button>`;
        if (startPage > 2) navHtml += `<span style="padding: 0 0.25rem;">...</span>`;
    }

    for (let p = startPage; p <= endPage; p++) {
        navHtml += `
            <button class="pagination-btn ${p === meta.page ? "active" : ""}" onclick="changePage(${p})">
                ${p}
            </button>
        `;
    }

    if (endPage < meta.total_pages) {
        if (endPage < meta.total_pages - 1) navHtml += `<span style="padding: 0 0.25rem;">...</span>`;
        navHtml += `<button class="pagination-btn" onclick="changePage(${meta.total_pages})">${meta.total_pages}</button>`;
    }

    // Next Button
    navHtml += `
        <button class="pagination-btn" ${meta.page === meta.total_pages ? "disabled" : ""} onclick="changePage(${meta.page + 1})">
            <i class="fa-solid fa-chevron-right"></i>
        </button>
    `;

    navEl.innerHTML = navHtml;
}

function changePage(page) {
    currentPage = page;
    loadCustomers();
    window.scrollTo({ top: 0, behavior: "smooth" });
}

async function viewCustomerDetails(customerId) {
    UI.openModal("customer-modal");
    const titleEl = document.getElementById("modal-customer-name");
    const idEl = document.getElementById("modal-customer-id");
    const bodyEl = document.getElementById("modal-customer-body");

    titleEl.textContent = "Loading Profile...";
    idEl.textContent = `Customer ID: ${customerId}`;
    bodyEl.innerHTML = UI.renderLoading("Loading customer details from backend...");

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
        bodyEl.innerHTML = UI.renderError("Failed to fetch customer profile: " + err.message);
    }
}
