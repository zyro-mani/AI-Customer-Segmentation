/**
 * Main Application Script.
 * Manages authentication state, UI helpers, modals, toast alerts,
 * sidebar responsiveness, and shared presentation formatters.
 */

// ----------------------------------------------------
// Authentication Service
// ----------------------------------------------------
const Auth = {
    AUTH_KEY: "dm_project_auth_token",
    USER_KEY: "dm_project_auth_user",

    isAuthenticated() {
        return !!localStorage.getItem(this.AUTH_KEY);
    },

    getUser() {
        try {
            const u = localStorage.getItem(this.USER_KEY);
            return u ? JSON.parse(u) : CONFIG.DEMO_USER;
        } catch (_) {
            return CONFIG.DEMO_USER;
        }
    },

    login(email, password, rememberMe = true) {
        if (
            email.trim().toLowerCase() === CONFIG.DEMO_USER.email.toLowerCase() &&
            password === CONFIG.DEMO_USER.password
        ) {
            localStorage.setItem(this.AUTH_KEY, "demo-session-" + Date.now());
            localStorage.setItem(this.USER_KEY, JSON.stringify({
                email: CONFIG.DEMO_USER.email,
                name: CONFIG.DEMO_USER.name,
                role: CONFIG.DEMO_USER.role
            }));
            return { success: true };
        }
        return { success: false, error: "Invalid credentials. Use admin@dmproject.com / admin123" };
    },

    logout() {
        localStorage.removeItem(this.AUTH_KEY);
        localStorage.removeItem(this.USER_KEY);
        window.location.href = "index.html";
    },

    requireAuth() {
        // If current page is not index.html, verify auth
        const path = window.location.pathname;
        const isLoginPage = path.endsWith("index.html") || path.endsWith("/") || path === "";
        if (!isLoginPage && !this.isAuthenticated()) {
            window.location.href = "index.html";
        }
    }
};

// ----------------------------------------------------
// Formatting & Presentation Utilities
// ----------------------------------------------------
const UI = {
    formatCurrency(value) {
        if (value === null || value === undefined || isNaN(value)) return "$0.00";
        return new Intl.NumberFormat("en-US", {
            style: "currency",
            currency: "USD",
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }).format(value);
    },

    formatNumber(value) {
        if (value === null || value === undefined || isNaN(value)) return "0";
        return new Intl.NumberFormat("en-US").format(value);
    },

    getSegmentClass(segment) {
        if (!segment) return "badge-unsegmented";
        const s = segment.toLowerCase();
        if (s.includes("premium")) return "badge-premium";
        if (s.includes("regular")) return "badge-regular";
        if (s.includes("new")) return "badge-new";
        if (s.includes("inactive")) return "badge-inactive";
        return "badge-unsegmented";
    },

    getSegmentBadge(segment) {
        const cls = this.getSegmentClass(segment);
        const name = segment || "Unsegmented";
        return `<span class="badge ${cls}">${name}</span>`;
    },

    showToast(message, type = "info") {
        let container = document.getElementById("toast-container");
        if (!container) {
            container = document.createElement("div");
            container.id = "toast-container";
            container.className = "toast-container";
            document.body.appendChild(container);
        }

        const toast = document.createElement("div");
        toast.className = `toast toast-${type}`;
        const icons = {
            success: "fa-circle-check",
            error: "fa-circle-exclamation",
            info: "fa-circle-info",
            warning: "fa-triangle-exclamation"
        };
        const icon = icons[type] || "fa-circle-info";

        toast.innerHTML = `
            <i class="fa-solid ${icon}"></i>
            <span class="toast-message">${message}</span>
            <button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
        `;
        container.appendChild(toast);

        setTimeout(() => {
            if (toast.parentElement) {
                toast.classList.add("fade-out");
                setTimeout(() => toast.remove(), 400);
            }
        }, 4000);
    },

    renderLoading(message = "Loading data...") {
        return `
            <div class="state-container loading-state">
                <div class="spinner"></div>
                <p class="state-message">${message}</p>
            </div>
        `;
    },

    renderEmpty(title = "No Data Found", message = "There are no records matching your criteria.") {
        return `
            <div class="state-container empty-state">
                <i class="fa-regular fa-folder-open state-icon"></i>
                <h4 class="state-title">${title}</h4>
                <p class="state-message">${message}</p>
            </div>
        `;
    },

    renderError(message = "Unable to connect to backend service.", retryCallback = null) {
        const retryHtml = retryCallback
            ? `<button class="btn btn-sm btn-primary mt-3" onclick="${retryCallback}">Retry</button>`
            : "";
        return `
            <div class="state-container error-state">
                <i class="fa-solid fa-triangle-exclamation state-icon"></i>
                <h4 class="state-title">Backend Connection Issue</h4>
                <p class="state-message">${message}</p>
                ${retryHtml}
            </div>
        `;
    },

    openModal(modalId) {
        const m = document.getElementById(modalId);
        if (m) {
            m.classList.add("active");
            document.body.classList.add("modal-open");
        }
    },

    closeModal(modalId) {
        const m = document.getElementById(modalId);
        if (m) {
            m.classList.remove("active");
            document.body.classList.remove("modal-open");
        }
    }
};

// ----------------------------------------------------
// Global Navigation & Sidebar Handlers
// ----------------------------------------------------
document.addEventListener("DOMContentLoaded", () => {
    Auth.requireAuth();

    // Setup user display in topbar
    const user = Auth.getUser();
    const adminNameEl = document.getElementById("topbar-admin-name");
    const adminRoleEl = document.getElementById("topbar-admin-role");
    if (adminNameEl) adminNameEl.textContent = user.name || "Admin Manager";
    if (adminRoleEl) adminRoleEl.textContent = user.role || "Administrator";

    // Setup mobile sidebar toggle
    const toggleBtn = document.getElementById("sidebar-toggle");
    const sidebar = document.querySelector(".app-sidebar");
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", () => {
            sidebar.classList.toggle("open");
        });
    }

    // Close modal on backdrop click
    document.querySelectorAll(".modal-backdrop").forEach(backdrop => {
        backdrop.addEventListener("click", (e) => {
            if (e.target === backdrop) {
                backdrop.closest(".modal").classList.remove("active");
                document.body.classList.remove("modal-open");
            }
        });
    });

    // Close modal on ESC key
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            document.querySelectorAll(".modal.active").forEach(m => {
                m.classList.remove("active");
            });
            document.body.classList.remove("modal-open");
        }
    });

    // Setup active state in sidebar
    const currentPath = window.location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".sidebar-nav a").forEach(link => {
        const href = link.getAttribute("href");
        if (href === currentPath) {
            link.classList.add("active");
        }
    });
});
