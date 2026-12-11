/**
 * Reusable API Service Layer using Fetch API.
 * Provides unified request handling, error wrapping, query parameter formatting,
 * and standard response parsing.
 */
const API = {
    /**
     * Internal request wrapper with timeout and robust error parsing.
     */
    async request(endpoint, options = {}) {
        const url = `${CONFIG.API_BASE_URL}${endpoint}`;
        const headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            ...options.headers
        };

        try {
            const response = await fetch(url, { ...options, headers });
            
            if (!response.ok) {
                let errorMessage = `HTTP Error ${response.status}`;
                try {
                    const errData = await response.json();
                    if (errData && errData.detail) {
                        if (typeof errData.detail === "string") {
                            errorMessage = errData.detail;
                        } else if (Array.isArray(errData.detail)) {
                            errorMessage = errData.detail.map(d => (d.loc ? d.loc.slice(-1)[0] + ": " : "") + (d.msg || JSON.stringify(d))).join(", ");
                        } else {
                            try {
                                errorMessage = JSON.stringify(errData.detail);
                            } catch (_) {
                                errorMessage = String(errData.detail);
                            }
                        }
                    }
                } catch (_) {
                    // Non-JSON response
                }
                const error = new Error(errorMessage);
                error.status = response.status;
                error.detail = errorMessage;
                throw error;
            }

            return await response.json();
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error);
            throw error;
        }
    },

    /**
     * Converts a params object to URL query string.
     */
    toQueryString(params = {}) {
        const cleanParams = new URLSearchParams();
        Object.keys(params).forEach(key => {
            const val = params[key];
            if (val !== null && val !== undefined && val !== "") {
                cleanParams.append(key, val);
            }
        });
        const qs = cleanParams.toString();
        return qs ? `?${qs}` : "";
    },

    // ------------------------------------------------
    // System Health
    // ------------------------------------------------
    async checkHealth() {
        return this.request("/health");
    },

    // ------------------------------------------------
    // Customers API
    // ------------------------------------------------
    async getCustomers(params = {}) {
        const qs = this.toQueryString(params);
        return this.request(`/customers${qs}`);
    },

    async getCustomer(customerId) {
        return this.request(`/customers/${encodeURIComponent(customerId)}`);
    },

    // ------------------------------------------------
    // Segmentation API
    // ------------------------------------------------
    async getSegmentSummary() {
        return this.request("/segmentation/summary");
    },

    async getSegmentDetails() {
        return this.request("/segmentation/details");
    },

    // ------------------------------------------------
    // Recommendations API
    // ------------------------------------------------
    async getRecommendations(params = {}) {
        const qs = this.toQueryString(params);
        return this.request(`/recommendations${qs}`);
    },

    async getRecommendation(customerId) {
        return this.request(`/recommendations/${encodeURIComponent(customerId)}`);
    },

    // ------------------------------------------------
    // Analytics API
    // ------------------------------------------------
    async getAnalyticsOverview() {
        return this.request("/analytics/overview");
    },

    async getAnalyticsSegments() {
        return this.request("/analytics/segments");
    },

    async getAnalyticsRevenue() {
        return this.request("/analytics/revenue");
    },

    async getAnalyticsCategories() {
        return this.request("/analytics/categories");
    },

    // ------------------------------------------------
    // Campaigns API (Phase 8)
    // ------------------------------------------------
    async getCampaigns(params = {}) {
        const qs = this.toQueryString(params);
        return this.request(`/campaigns${qs}`);
    },

    async getCampaignStats() {
        return this.request("/campaigns/stats/overview");
    },

    async getCampaign(campaignId) {
        return this.request(`/campaigns/${campaignId}`);
    },

    async createCampaign(campaignData) {
        return this.request("/campaigns", {
            method: "POST",
            body: JSON.stringify(campaignData)
        });
    },

    async simulateCampaign(campaignId) {
        return this.request(`/campaigns/${campaignId}/simulate`, {
            method: "POST",
            body: JSON.stringify({})
        });
    },

    async getCampaignPerformance(campaignId) {
        return this.request(`/campaigns/${campaignId}/performance`);
    },

    async getCampaignControl(campaignId) {
        return this.request(`/campaigns/${campaignId}/control`);
    },

    async pauseCampaign(campaignId) {
        return this.request(`/campaigns/${campaignId}/pause`, {
            method: "POST",
            body: JSON.stringify({})
        });
    },

    async completeCampaign(campaignId) {
        return this.request(`/campaigns/${campaignId}/complete`, {
            method: "POST",
            body: JSON.stringify({})
        });
    }
};


