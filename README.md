# AI-Based Customer Segmentation and Personalized Digital Marketing Strategy

## 1. Project Description
An AI-powered customer segmentation and personalized digital marketing web application designed to empower businesses to intelligently understand customer purchasing behaviors, cluster them into actionable behavioral groups using Machine Learning (K-Means Clustering), and automate tailored marketing recommendations and promotional campaigns.

## 2. Problem Statement
In modern digital commerce, generic "one-size-fits-all" marketing campaigns suffer from low conversion rates, customer fatigue, and wasted advertising spend. Businesses often collect vast amounts of transactional customer data but lack accessible, automated tools to partition their customer base into cohesive behavioral cohorts and dynamically generate hyper-personalized marketing strategies.

## 3. Objectives
1. Safely store and manage customer profiles and behavioral metrics.
2. Analyze customer purchasing metrics including spending habits, purchase frequency, and recency.
3. Apply Machine Learning (K-Means Clustering with StandardScaler) to segment customers into meaningful behavioral groups.
4. Intelligently map arbitrary cluster assignments to clear business segments (e.g., Premium, Regular, New, Inactive).
5. Visually present customer segments, cluster distributions, and demographic metrics on an interactive SaaS dashboard.
6. Generate personalized marketing recommendations, customized offers, and optimal campaigns per customer segment.
7. Provide an administrative dashboard for CSV dataset uploads, dynamic model retraining, and real-time analytics.

## 4. Key Features
- **Admin Authentication**: Clean, secure admin login interface with demo credentials.
- **Executive SaaS Dashboard**: Key metric KPI cards, segment distributions, revenue analysis, and recent customer activities.
- **Customer Management**: Searchable, filterable, and sortable customer records with comprehensive profile views and segment badges.
- **AI Segmentation Analytics**: Visual cluster breakdown, feature weight analysis, and automated behavioral segment labeling.
- **Personalized Marketing Engine**: Rule- and behavior-driven recommendation system generating personalized offers, targeted channels, and persuasive messaging.
- **Targeted Campaigns**: Segment-tailored marketing campaigns (VIP Loyalty, Re-engagement, Welcome Onboarding, Category Promotions).
- **Data Ingestion & CSV Upload**: Robust CSV upload pipeline with data validation, sanitization, and automated model re-training.
- **Interactive Visualizations**: Dynamic Chart.js charts for revenue, segment distribution, recency, and category preferences.

## 5. Technology Stack
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (ES6+), Chart.js, Font Awesome
- **Backend**: Python, FastAPI, Uvicorn, SQLAlchemy, Pydantic
- **AI / Machine Learning**: Python, Scikit-learn (K-Means, StandardScaler), Pandas, NumPy
- **Database**: SQLite (architected for seamless PostgreSQL / MySQL migration via SQLAlchemy ORM)

## 6. System Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (HTML5/CSS3/JS)                │
│    Dashboard │ Customers │ Segmentation │ Recommendations   │
└──────────────────────────────┬──────────────────────────────┘
                               │ REST APIs (JSON)
┌──────────────────────────────▼──────────────────────────────┐
│                    FastAPI Backend Service                  │
│       Routers: Customers | Segmentation | Recommendations   │
│       Services: CustomerService | RecommendationEngine      │
└──────────────┬───────────────────────────────┬──────────────┘
               │                               │
┌──────────────▼──────────────┐ ┌──────────────▼──────────────┐
│  AI Engine (Scikit-Learn)   │ │      Database (SQLite)      │
│  - StandardScaler           │ │  - Customers Table          │
│  - K-Means Clustering       │ │  - Recommendations Table    │
│  - Behavioral Labeling      │ │  - Campaigns Table          │
└─────────────────────────────┘ └─────────────────────────────┘
```

## 7. Project Structure
```
DM Project/
│
├── frontend/
│   ├── index.html
│   ├── dashboard.html
│   ├── customers.html
│   ├── segmentation.html
│   ├── recommendations.html
│   ├── analytics.html
│   ├── campaigns.html
│   │
│   ├── css/
│   │   ├── style.css
│   │   ├── dashboard.css
│   │   └── responsive.css
│   │
│   ├── js/
│   │   ├── main.js
│   │   ├── dashboard.js
│   │   ├── customers.js
│   │   ├── segmentation.js
│   │   ├── recommendations.js
│   │   ├── analytics.js
│   │   └── campaigns.js
│   │
│   └── assets/
│       └── images/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── init_db.py
│   ├── verify_db.py
│   ├── routes/
│   │   ├── customers.py
│   │   ├── segmentation.py
│   │   ├── recommendations.py
│   │   ├── analytics.py
│   │   └── campaigns.py
│   │
│   └── services/
│       ├── customer_service.py
│       ├── segmentation_service.py
│       ├── recommendation_service.py
│       └── analytics_service.py
│
├── ai/
│   ├── train_model.py
│   ├── segmentation.py
│   ├── recommendation.py
│   └── saved_models/
│
├── data/
│   ├── customers.csv
│   ├── sample_customers.csv
│   ├── generate_sample_data.py
│   └── load_data.py
│
├── database/
│   └── customer_segmentation.db
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## PHASE 2: Customer Dataset & Database Architecture

### Customer Dataset
- **Sample Dataset**: `data/sample_customers.csv` and `data/customers.csv` contain 550 realistic customer profiles.
- **Behavioral Attributes**:
  - `customer_id`: Unique identifier (e.g. `C001`, `C002`, ...)
  - `name`: Full customer name
  - `age`: Age range (18 to 65 years)
  - `gender`: Gender (`Male`, `Female`, `Other`)
  - `income`: Monthly income
  - `total_spent`: Cumulative spending amount
  - `purchase_frequency`: Number of completed purchases
  - `last_purchase_days`: Recency in days (1 to 365 days)
  - `favorite_category`: Category (`Fashion`, `Electronics`, `Beauty`, `Sports`, `Home`, `Books`, `Grocery`)
  - Natural behavioral clusters embedded (high-spending frequent buyers, regular shoppers, recent onboarding buyers, inactive/lapsed accounts) without predefined segment labels.

### Database Architecture
- **Database Engine**: SQLite (`database/customer_segmentation.db`) via SQLAlchemy ORM.
- **Table Schema (`customers`)**:
  - `id` (INTEGER, Primary Key, Autoincrement)
  - `customer_id` (VARCHAR(50), Unique, Not Null, Indexed)
  - `name` (VARCHAR(100), Not Null)
  - `age` (INTEGER, Not Null)
  - `gender` (VARCHAR(20), Not Null)
  - `income` (FLOAT, Not Null)
  - `total_spent` (FLOAT, Not Null)
  - `purchase_frequency` (INTEGER, Not Null)
  - `last_purchase_days` (INTEGER, Not Null)
  - `favorite_category` (VARCHAR(50), Not Null)
  - `segment` (VARCHAR(50), Nullable - initially `NULL` before AI segmentation)
  - `created_at` (DATETIME, Default UTC timestamp)

---

## PHASE 3: AI Customer Segmentation (K-Means Clustering)

### What is K-Means Clustering?
K-Means is an unsupervised Machine Learning algorithm that partitions \( N \) observations into \( K \) cohesive clusters, where each customer belongs to the cluster with the nearest centroid (mean feature vector). It minimizes the within-cluster sum of squared Euclidean distances (inertia).

### Why Customer Segmentation is Needed
Without customer segmentation, businesses treat high-value VIP buyers, first-time shoppers, and lapsed/churned customers identically. Segmentation identifies natural behavioral groupings, enabling hyper-personalized marketing campaigns, targeted promotional discounts, optimized retention strategies, and higher conversion rates with lower ad spend.

### Features Used in Clustering
The segmentation engine isolates 5 core quantitative behavioral metrics:
1. `age`: Customer demographic age in years.
2. `income`: Monthly income level.
3. `total_spent`: Lifetime cumulative expenditure.
4. `purchase_frequency`: Total count of orders placed.
5. `last_purchase_days`: Recency in days elapsed since the most recent purchase.

*Note: Non-numerical or identifier fields (`customer_id`, `name`, `gender`, `favorite_category`) are excluded from Euclidean distance calculations to prevent distortion.*

### Why StandardScaler is Used
Distance-based clustering algorithms like K-Means calculate Euclidean distances:
$$d(p, q) = \sqrt{\sum (p_i - q_i)^2}$$
Features with large absolute values (e.g., `income` at \$75,000 or `total_spent` at \$45,000) would completely overwhelm features with small numerical ranges (e.g., `purchase_frequency` at 15 or `age` at 35). `StandardScaler` standardizes each feature to zero mean ($\mu = 0$) and unit variance ($\sigma = 1$), ensuring equal weighting across all behavioral dimensions.

### Optimal Cluster Determination
- **Elbow Method (Inertia)**: Evaluates $K$ from 2 to 8. Plots within-cluster sum-of-squares (inertia) against $K$ to locate the "elbow" point where marginal reductions in inertia diminish.
- **Silhouette Score**: Quantifies how similar an object is to its own cluster compared to other clusters (ranging from -1 to +1). Evaluates cluster cohesion and separation.
- The pipeline tests $K=2$ to 8 and selects $K=4$, which yields optimal separation across four distinct customer behavioral archetypes.

### Cluster Statistical Analysis
Following model convergence, the engine calculates centroid statistics for each cluster:
- Customer headcount and cohort percentage
- Average age
- Average monthly income
- Average total spending
- Average purchase frequency
- Average recency (`last_purchase_days`)

### Dynamic Business Segment Labeling
K-Means cluster indices (0, 1, 2, 3) are inherently non-deterministic. Rather than hardcoding fixed labels to cluster IDs, the pipeline inspects cluster centroid metrics and dynamically assigns business segments:
1. **Inactive Customers**: Cluster exhibiting the highest average `last_purchase_days` (extended inactivity and low recent buying activity).
2. **Premium Customers**: Cluster exhibiting the highest average `total_spent` and high `purchase_frequency` with low `last_purchase_days` (high-value active shoppers).
3. **New Customers**: Cluster exhibiting low `purchase_frequency` and low `total_spent`, but very recent first purchases (early lifecycle accounts).
4. **Regular Customers**: Cluster exhibiting moderate `total_spent`, steady `purchase_frequency`, and consistent recency (core active customer base).

### Saved Model Artifacts
Serialized models and metadata are saved to `ai/saved_models/`:
- `ai/saved_models/kmeans_model.joblib`: Trained Scikit-Learn KMeans estimator.
- `ai/saved_models/scaler.joblib`: Fitted Scikit-Learn StandardScaler.
- `ai/saved_models/model_metadata.json`: Feature definitions, cluster centroids, silhouette scores, and dynamic segment mappings.

---

## PHASE 4: Personalized Digital Marketing Strategy (SOSTAC Framework)

### What Digital Marketing Strategy Means
Digital marketing strategy is the structured, data-driven planning and execution of communications across digital touchpoints (email, SMS, WhatsApp, push notifications, web) to guide customers through their lifecycle, maximize brand engagement, and drive sustainable revenue.

### Why Personalization is Important
Modern consumers ignore generic mass promotions. Personalization leverages empirical behavioral signals (historical spending, purchase cadence, recency, category preferences) to present relevant value propositions. This dramatically reduces acquisition costs, boosts click-through and conversion rates, and maximizes customer lifetime value (LTV).

### The SOSTAC Framework
The marketing engine implements PR Smith's industry-standard **SOSTAC** planning model for every customer:
1. **S — Situation Analysis**: Evaluates customer behavioral standing, monetary value, order history, recency gap, and category engagement to establish an individualized baseline.
2. **O — Objectives**: Defines clear, quantified business goals (e.g., VIP retention and basket expansion for Premium; repeat order acceleration for Regular; second-purchase activation for New; win-back reactivation for Inactive).
3. **S — Strategy**: Formulates the overarching strategic posture for the cohort (VIP Advocacy, Loyalty Building, Lifecycle Onboarding, Churn Recovery).
4. **T — Tactics**: Specifies actionable promotional tools and delivery channels (VIP concierge alerts, bundle multipliers, starter credits, time-sensitive comeback incentives).
5. **A — Action**: Assembles operational campaign blueprints including campaign titles, channel mix, offer details, delivery timing, and personalized messaging incorporating first names and preferred categories.
6. **C — Control**: Establishes rigorous performance metrics by designating primary and secondary Key Performance Indicators (KPIs) to monitor campaign effectiveness.

### Personalization & Campaign Logic
- **Customer-Centric Copy**: Messages dynamically address the customer by first name and reference their `favorite_category`.
- **Value-Calibrated Offers**: High spenders receive exclusive VIP perks; new customers receive second-order vouchers; lapsed accounts receive limited-time comeback incentives.
- **Timing Optimization**: Execution windows match cohort urgency (e.g., weekend evening drops for VIPs; day-4 delivery follow-ups for new buyers; Saturday morning win-back alerts for inactive users).

### Database Architecture (`marketing_strategies`)
- `id` (INTEGER, Primary Key, Autoincrement)
- `customer_id` (VARCHAR(50), Foreign Key $\rightarrow$ `customers.customer_id`, Indexed)
- `segment` (VARCHAR(50), Not Null)
- `situation_analysis` (TEXT, Not Null)
- `objective` (VARCHAR(255), Not Null)
- `strategy` (VARCHAR(255), Not Null)
- `tactics` (VARCHAR(255), Not Null)
- `campaign_name` (VARCHAR(255), Not Null)
- `marketing_channel` (VARCHAR(255), Not Null)
- `offer` (VARCHAR(255), Not Null)
- `product_category` (VARCHAR(100), Not Null)
- `marketing_message` (TEXT, Not Null)
- `suggested_timing` (VARCHAR(255), Not Null)
- `primary_kpi` (VARCHAR(100), Not Null)
- `secondary_kpis` (VARCHAR(255), Not Null)
- `created_at` (DATETIME, Default UTC timestamp)

---

## PHASE 5: FastAPI Backend & REST API Architecture

### Backend Architecture
The backend is powered by **FastAPI**, **SQLAlchemy ORM**, and **Pydantic v2**:
- **Modular Routers**: Feature areas are isolated in `backend/routes/` (`customers`, `segmentation`, `recommendations`, `analytics`, `campaigns`).
- **Data Validation & Serialization**: Pydantic schemas in `backend/schemas.py` enforce strict request validation, structured responses, and automatic OpenAPI schema generation.
- **Dependency Injection**: SQLAlchemy sessions (`get_db`) manage database connections per request, guaranteeing automatic session closing.
- **CORS Middleware**: Pre-configured for local frontend servers (`localhost:3000`, `localhost:5500`, `localhost:8000`).

### REST API Endpoints

| Tag | Method | Endpoint | Description |
|---|---|---|---|
| **System** | `GET` | `/api/health` | Service health status and readiness check |
| **Customers** | `GET` | `/api/customers` | Paginated customer list with search, segment, and category filters |
| **Customers** | `GET` | `/api/customers/{customer_id}` | Full customer profile and attached personalized marketing strategy |
| **Segmentation** | `GET` | `/api/segmentation/summary` | Cluster headcount and cohort percentage breakdown |
| **Segmentation** | `GET` | `/api/segmentation/details` | Cluster centroid statistics (spending, frequency, recency, income, age) |
| **Recommendations** | `GET` | `/api/recommendations` | Paginated marketing strategies with segment, category, and campaign filters |
| **Recommendations** | `GET` | `/api/recommendations/{customer_id}` | Personalized SOSTAC marketing plan for a specific customer |
| **Analytics** | `GET` | `/api/analytics/overview` | Store KPI summary (revenue, AOV, active vs. inactive customers) |
| **Analytics** | `GET` | `/api/analytics/segments` | Segment distribution data for charts |
| **Analytics** | `GET` | `/api/analytics/revenue` | Revenue breakdown across cohorts |
| **Analytics** | `GET` | `/api/analytics/categories` | Product category sales volume and headcount |
| **Campaigns** | `GET` | `/api/campaigns` | Unique active campaign blueprints with real-time targeted counts |

### Interactive API Documentation
FastAPI automatically generates interactive documentation:
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### Example API Requests & Responses

#### 1. System Health
```bash
curl -X GET http://127.0.0.1:8000/api/health
```
```json
{
  "status": "ok",
  "message": "AI Customer Segmentation API is running"
}
```

#### 2. Paginated Customer Query
```bash
curl -X GET "http://127.0.0.1:8000/api/customers?segment=Premium%20Customer&limit=2"
```
```json
{
  "data": [
    {
      "customer_id": "C005",
      "name": "Vijay Tripathi",
      "age": 52,
      "gender": "Male",
      "income": 78000.0,
      "total_spent": 51623.14,
      "purchase_frequency": 32,
      "last_purchase_days": 23,
      "favorite_category": "Grocery",
      "segment": "Premium Customer"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 2,
    "total": 137,
    "total_pages": 69
  }
}
```

#### 3. Analytics Overview
```bash
curl -X GET http://127.0.0.1:8000/api/analytics/overview
```
```json
{
  "total_customers": 550,
  "total_spending": 12293047.14,
  "average_spending": 22350.99,
  "average_purchase_frequency": 15.6,
  "average_recency": 74.6,
  "total_segments": 4,
  "active_customers": 458,
  "inactive_customers": 92
}
```

---

## PHASE 6: Professional Frontend UI & API Integration

### Frontend Architecture
The presentation layer is built exclusively with **vanilla HTML5**, **modern CSS3**, and **plain JavaScript (ES6+)** with **Chart.js** for dynamic analytics visualizations. It maintains zero runtime dependencies on React, Vue, Angular, Flutter, or Node.js.

### HTML Pages
- `index.html`: Modern admin login page with demo authentication, show/hide password toggle, and remember-me state.
- `dashboard.html`: Executive analytics dashboard with 8 KPI summary cards, 4 Chart.js charts, recent customer activity table, and customer detail modal.
- `customers.html`: Full customer management directory with real-time text search, segment filter, category filter, limit selector, pagination, and deep-dive profile modal.
- `segmentation.html`: K-Means clustering dashboard featuring cluster profiles, centroid comparison matrix, and cohort distribution charts.
- `marketing-strategy.html`: Core strategic dashboard showcasing PR Smith's **SOSTAC** 6-stage framework (Situation Analysis, Objectives, Strategy, Tactics, Action, Control) with customer selector and cohort preset buttons.
- `recommendations.html`: Personalized marketing recommendation cards displaying customized copy, offers, target channels, and primary KPIs with pagination.
- `campaigns.html`: Active marketing campaign blueprints aggregating real-time targeted audience sizes from the SQLite database.
- `analytics.html`: Financial analytics overview, category revenue contribution matrix, and interactive multi-metric charts.

### CSS Design System
- `css/style.css`: Design tokens (CSS custom properties), modern typography, color palettes, responsive buttons, segment status badges, tables, modals, toast alerts, and state spinners.
- `css/dashboard.css`: Application shell layout, fixed sidebar, sticky topbar, KPI cards, chart grids, SOSTAC timeline cards, and detail modal layout.
- `css/responsive.css`: Breakpoints for desktop, laptop, tablet, and mobile devices (mobile off-canvas drawer navigation, responsive tables, stacked card grids).

### JavaScript Architecture
- `js/config.js`: Centralized configuration holding `API_BASE_URL` (`http://127.0.0.1:8000/api`) and demo credentials.
- `js/api.js`: Unified HTTP client utilizing the native `fetch()` API with centralized query parameter formatting and error parsing.
- `js/main.js`: Session authentication guard (`localStorage`), currency/number formatters, badge generators, toast notification dispatcher, and modal controllers.
- Page Controllers: `js/dashboard.js`, `js/customers.js`, `js/segmentation.js`, `js/marketing-strategy.js`, `js/recommendations.js`, `js/campaigns.js`, `js/analytics.js`.

### SOSTAC Strategic Framework in the UI
On `marketing-strategy.html`, each of the six SOSTAC stages is rendered in clean visual cards with live database attributes:
- **S — Situation Analysis**: Explains customer monetary volume, order cadence, and recency gap.
- **O — Objectives**: Specifies targeted segment goal (e.g., LTV maximization, frequency acceleration, second-order conversion, or win-back).
- **S — Strategy**: Outlines high-level strategic posture (VIP Advocacy, Loyalty Building, Lifecycle Onboarding, Churn Mitigation).
- **T — Tactics**: Details communication touchpoints and promotional mechanisms.
- **A — Action**: Displays the campaign title, delivery channel, recommended offer, execution timing, and personalized message copy.
- **C — Control**: Highlights Primary and Secondary KPIs to monitor campaign performance.

---

## PHASE 7: Complete System Testing, Validation & Audit

Phase 7 executes an exhaustive end-to-end quality audit across backend REST APIs, SQLite database persistence, Machine Learning segmentation outputs, SOSTAC personalization data, and frontend assets.

### Audit Test Suite
The automated audit suite (`backend/audit_test.py`) executes 22 comprehensive verification checks covering:
1. **Database Integrity**:
   - Total customer count verification: 550 records.
   - Primary key uniqueness: 550 distinct `customer_id` values (C001 to C550), zero duplicates.
   - 100% AI segmentation coverage: 0 NULL values in `segment`.
   - Foreign key integrity: 550 distinct records in `marketing_strategies` linked 1-to-1 with customers.
   - Zero nulls across all 12 SOSTAC marketing strategy attributes.
2. **REST API Contract Verification**:
   - `GET /api/health`: Health status 200 OK.
   - `GET /api/customers`: Pagination calculation, search by ID (`C001`) and name (`Sangeeta`), multi-parameter filtering (segment + category).
   - `GET /api/customers/{customer_id}`: Deep profile retrieval and proper 404 response for invalid IDs.
   - `GET /api/segmentation/summary`: Validates 4 distinct cluster summaries totaling 550 customers.
   - `GET /api/segmentation/details`: Validates non-zero centroid feature vectors.
   - `GET /api/recommendations`: Paginated strategy queries and cohort filters.
   - `GET /api/recommendations/{customer_id}`: Customer-specific strategy retrieval with 404 protection.
   - `GET /api/analytics/overview`: High-level business metrics ($12,293,047.14 revenue, 458 active, 92 inactive).
   - `GET /api/analytics/{segments, revenue, categories}`: Cohort metrics and category distribution.
   - `GET /api/campaigns`: Campaign aggregation verifying 100% customer audience reach across campaigns.
3. **Cohort Personalization Quality**:
   - Ensures individual marketing copy includes customer's actual first name and favorite category across all 4 cohorts (Premium, Regular, New, Inactive).
4. **Frontend Asset Integrity (`backend/verify_frontend.py`)**:
   - Validates all 8 HTML pages, 3 CSS stylesheets, and 10 JavaScript modules.
   - Verifies 0 broken links across the sidebar navigation matrix.

### Audit Execution
```bash
python backend/audit_test.py
python backend/verify_frontend.py
```

---

## PHASE 8: Digital Marketing Campaign Management, Execution Simulation & Control

> [!IMPORTANT]
> **Academic Simulation Notice**: Campaign execution is simulated for academic demonstration and does not send real messages. No external marketing APIs (Twilio, SendGrid, WhatsApp Business) are connected.

Phase 8 elevates the platform from an AI segmentation and recommendation engine to a full **Digital Marketing Planning, Execution Simulation, Measurement, and Control** system based on PR Smith's SOSTAC model.

### 1. Campaign Lifecycle Management
- **Database Architecture**: Managed via SQLAlchemy ORM models `Campaign` and `CampaignPerformance` in SQLite (`database/customer_segmentation.db`).
- **Lifecycle States**: `Draft`, `Scheduled`, `Active`, `Completed`, and `Paused`.
- **Dynamic Audience Sizing**: The `target_customer_count` is dynamically calculated from actual database customer profiles based on segment and category mappings; zero hardcoded audience figures.
- **Digital Marketing Channels**:
  - `Email Marketing`
  - `WhatsApp Marketing`
  - `Push Notifications`
  - `Social Media Marketing`

### 2. Campaign Execution Funnel Simulation
Simulates end-to-end customer conversion funnels grounded in the target cohort's empirical spending behavior, while strictly enforcing logical mathematical bounds:
$$\text{reached} \le \text{targeted}$$
$$\text{opened} \le \text{reached}$$
$$\text{clicked} \le \text{opened}$$
$$\text{converted} \le \text{clicked}$$
$$\text{revenue} = \text{converted} \times \text{simulated AOV (calibrated to cohort)}$$

### 3. Digital Marketing KPI Calculations
All digital marketing KPIs are calculated dynamically with division-by-zero protection:
- **Reach Rate**: $\frac{\text{reached}}{\text{targeted}} \times 100$
- **Open Rate**: $\frac{\text{opened}}{\text{reached}} \times 100$
- **Click-Through Rate (CTR)**: $\frac{\text{clicked}}{\text{reached}} \times 100$
- **Conversion Rate**: $\frac{\text{converted}}{\text{reached}} \times 100$
- **Simulated Revenue**: Order-level cumulative revenue
- **Average Revenue per Conversion**: $\frac{\text{revenue}}{\text{converted}}$

### 4. SOSTAC Control & Optimization Engine
Demonstrates the **Control (C)** stage of the SOSTAC framework:
- **Benchmark Comparisons**: Evaluates actual conversion, open, and CTR rates against channel-calibrated benchmarks.
- **Performance Health Statuses**:
  - `Excellent`: Performance $\ge 1.25\times$ benchmark.
  - `Good`: Performance $\ge 1.0\times$ benchmark.
  - `Needs Improvement`: Performance between $0.70\times$ and $0.95\times$ benchmark.
  - `Poor`: Performance $< 0.70\times$ benchmark.
- **Explainable AI Marketing Insights**: Rule-based optimization suggestions:
  - *Low Open Rate*: "Optimize subject line clarity, schedule delivery during customer active hours, and test sender names."
  - *Low CTR*: "Strengthen primary CTA button, upgrade creative assets, and improve offer relevance."
  - *Low Conversion*: "Streamline checkout flow, reduce friction, and introduce time-limited urgency on promotional voucher."
  - *High Conversion*: "Conversion exceeds benchmark. Consider scaling campaign budget to lookalike cohorts."
  - *Low Reactivation*: "Target recently inactive accounts (<60 days) first and test elevated win-back incentives."

### 5. Phase 8 REST APIs
- `GET /api/campaigns`: Filter by segment, status, and search query.
- `GET /api/campaigns/stats/overview`: Aggregate campaign KPIs for executive dashboards.
- `GET /api/campaigns/{id}`: Single campaign profile, funnel history, and SOSTAC strategy.
- `POST /api/campaigns`: Create campaign with automated target customer count.
- `POST /api/campaigns/{id}/simulate`: Run funnel simulation and record metrics.
- `GET /api/campaigns/{id}/performance`: Retrieve funnel conversion metrics.
- `GET /api/campaigns/{id}/control`: Retrieve benchmark comparison and optimization recommendations.
- `POST /api/campaigns/{id}/pause`: Pause campaign lifecycle.
- `POST /api/campaigns/{id}/complete`: Complete campaign lifecycle.

### 6. Phase 8 Verification
```bash
python backend/test_phase8.py
```

---

## 8. Installation & Setup Steps

### Prerequisites
- Python 3.10+ installed
- Modern Web Browser (Chrome, Edge, Firefox, Safari)

### Step 1: Python Virtual Environment Setup
```bash
# Windows
py -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Dependency Installation
```bash
pip install -r requirements.txt
# Or for Phase 2 specifically:
pip install sqlalchemy pandas
```

### Step 3: Generating Sample Customer Dataset
To generate fresh realistic sample data with 550 records:
```bash
python data/generate_sample_data.py
```

### Step 4: Initializing the Database & Ingesting Data
Run the idempotent database initialization script:
```bash
python backend/init_db.py
# Alternatively via data loader directly:
python data/load_data.py
```

### Step 5: Verifying the Database
Run the integrity and statistical verification check:
```bash
python backend/verify_db.py
```

### Step 6: Train AI Customer Segmentation Model
Execute the full K-Means training, behavioral clustering, and database segmentation pipeline:
```bash
python ai/train_model.py
```

### Step 7: Generate Personalized Digital Marketing Strategies (SOSTAC)
Run the strategy engine to generate individual SOSTAC campaigns, offers, messages, and KPIs:
```bash
python ai/marketing_strategy.py
```

### Step 8: Verify REST APIs
Execute the automated test suite covering all 12 API endpoints:
```bash
python backend/test_api.py
```

## 9. How to Run the Application

### 1. Start the FastAPI Backend
From the root directory:
```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
- API Base URL: `http://127.0.0.1:8000`
- Interactive API Docs (Swagger): `http://127.0.0.1:8000/docs`

### 2. Open the Frontend
Open `frontend/index.html` directly in your browser, or serve it via a local static web server (such as Python's `http.server` or VS Code Live Server):
```bash
# Optional: serve frontend
cd frontend
py -m http.server 3000
```
Navigate to `http://localhost:3000` in your web browser.

## 10. Sample Login Credentials
- **Email**: `admin@dmproject.com`
- **Password**: `admin123`

## 11. How AI Customer Segmentation Works
1. **Feature Ingestion**: Customer attributes (`age`, `income`, `total_spent`, `purchase_frequency`, `last_purchase_days`) are extracted.
2. **Data Sanitization & Preprocessing**: Missing values are imputed or sanitized, and duplicate entries removed.
3. **Feature Scaling**: Numerical features are standardized using `StandardScaler` to ensure zero mean and unit variance, preventing high-magnitude features (such as annual income) from biasing Euclidean distance calculations.
4. **K-Means Clustering**: The K-Means algorithm partitions customers into \( k \) clusters by minimizing within-cluster inertia.
5. **Intelligent Behavioral Mapping**: Rather than hardcoding cluster IDs, the system computes centroid statistics (mean spending, frequency, and recency) for each cluster and assigns appropriate business labels:
   - **Premium Customers**: High spending, frequent purchases, low recency (recent activity).
   - **Regular Customers**: Moderate spending, consistent frequency, moderate recency.
   - **New Customers**: Low cumulative spending, low frequency, very recent first purchase.
   - **Inactive Customers**: High recency (long time since last purchase), low recent frequency.
6. **Model Persistence**: Trained scaler and cluster models are serialized to `ai/saved_models/` for inference.

## 12. How Personalized Marketing Works
The marketing recommendation engine takes customer segment profiles, favorite product categories, and behavioral attributes to determine:
- **Recommended Offer**: Segment-specific incentive (e.g., 20% VIP loyalty discount, free shipping, 15% win-back incentive, welcome starter voucher).
- **Campaign Type**: Tailored marketing channel/campaign (VIP Loyalty, Re-engagement, Category Cross-Sell, Onboarding).
- **Personalized Message**: Customized promotional copy generated for email/SMS communication.
- **Recommendation Rationale**: Human-interpretable rationale explaining why this specific strategy was designated.

## 13. API Documentation Overview
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | System health check |
| `GET` | `/api/customers` | Paginated customer list with filters |
| `GET` | `/api/customers/{id}` | Customer profile details and segmentation |
| `POST` | `/api/customers` | Create customer record |
| `POST` | `/api/customers/upload` | Upload and validate CSV customer data |
| `POST` | `/api/segmentation/run` | Execute K-Means clustering and update segments |
| `GET` | `/api/segmentation/summary` | Cluster statistics, distributions, and centroids |
| `GET` | `/api/recommendations` | List generated personalized marketing recommendations |
| `GET` | `/api/recommendations/{customer_id}` | Recommendation details for specific customer |
| `GET` | `/api/analytics/overview` | High-level metrics and KPI statistics |
| `GET` | `/api/analytics/segments` | Segment distribution counts and breakdowns |
| `GET` | `/api/analytics/revenue` | Revenue breakdown across customer segments |
| `GET` | `/api/analytics/categories` | Performance and popularity by product category |
| `GET` | `/api/campaigns` | Active and recommended marketing campaigns |

## 14. Future Enhancements
- Integration with external CRM platforms (HubSpot, Salesforce, Klaviyo).
- Deep Learning / Autoencoders for high-dimensional customer embedding.
- Automated email and SMS campaign dispatching via Twilio and SendGrid.
- Multi-tenant role-based access control (RBAC).
- Migration configuration for PostgreSQL / AWS RDS in production deployments.

