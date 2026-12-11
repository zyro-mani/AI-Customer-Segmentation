"""
AI Customer Segmentation Module using K-Means Clustering.
Provides modular functions for data ingestion, preprocessing, scaling,
optimal cluster evaluation (Elbow & Silhouette), model training,
behavioral cluster analysis, dynamic business labeling, and model persistence.
"""
import os
import sys
import json
from typing import Tuple, Dict, Any, List
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database import SessionLocal, DB_PATH
from backend.models import Customer

# ML Features for clustering (as explicitly required)
FEATURE_COLUMNS = [
    "age",
    "income",
    "total_spent",
    "purchase_frequency",
    "last_purchase_days"
]


def load_customer_data() -> pd.DataFrame:
    """
    Loads all customer records from the SQLite database into a Pandas DataFrame.
    """
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at: {DB_PATH}. Please run backend/init_db.py first.")

    db = SessionLocal()
    try:
        customers = db.query(Customer).all()
        if not customers:
            raise ValueError("No customer records found in the database.")

        records = [
            {
                "id": c.id,
                "customer_id": c.customer_id,
                "name": c.name,
                "age": c.age,
                "gender": c.gender,
                "income": c.income,
                "total_spent": c.total_spent,
                "purchase_frequency": c.purchase_frequency,
                "last_purchase_days": c.last_purchase_days,
                "favorite_category": c.favorite_category,
                "segment": c.segment
            }
            for c in customers
        ]
        df = pd.DataFrame(records)
        return df
    finally:
        db.close()


def preprocess_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, np.ndarray, Any]:
    """
    Cleans customer data, checks for duplicates/nulls, extracts numerical features,
    and standardizes them using StandardScaler.

    Returns:
        (df_cleaned, X_scaled, fitted_scaler)
    """
    from sklearn.preprocessing import StandardScaler

    # Check and remove duplicates by customer_id
    initial_len = len(df)
    df_clean = df.drop_duplicates(subset=["customer_id"]).copy()
    if len(df_clean) < initial_len:
        print(f"[Preprocessing] Removed {initial_len - len(df_clean)} duplicate customer IDs.")

    # Validate required feature columns
    missing_cols = [col for col in FEATURE_COLUMNS if col not in df_clean.columns]
    if missing_cols:
        raise KeyError(f"Missing required feature columns: {missing_cols}")

    # Check and handle missing numerical values
    null_counts = df_clean[FEATURE_COLUMNS].isnull().sum()
    total_nulls = null_counts.sum()
    if total_nulls > 0:
        print(f"[Preprocessing] Warning: Found {total_nulls} null values in features. Imputing with median.")
        for col in FEATURE_COLUMNS:
            if df_clean[col].isnull().sum() > 0:
                median_val = df_clean[col].median()
                df_clean[col].fillna(median_val, inplace=True)

    # Ensure all feature columns are numeric
    for col in FEATURE_COLUMNS:
        df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")

    # Drop any records that still have NaN after coercion
    df_clean = df_clean.dropna(subset=FEATURE_COLUMNS).copy()

    # Extract numerical feature matrix
    X = df_clean[FEATURE_COLUMNS].values

    # Scale features using StandardScaler
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    return df_clean, X_scaled, scaler


def find_optimal_clusters(
    X_scaled: np.ndarray,
    k_min: int = 2,
    k_max: int = 8,
    random_state: int = 42
) -> Dict[str, Any]:
    """
    Evaluates cluster counts using the Elbow Method (Inertia) and Silhouette Score.
    """
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score

    evaluation = {
        "k_values": [],
        "inertias": [],
        "silhouette_scores": [],
        "recommended_k": 4
    }

    print("\nEvaluating cluster configurations (K = {} to {})...".format(k_min, k_max))
    best_k = 4
    best_score = -1.0

    for k in range(k_min, k_max + 1):
        km = KMeans(n_clusters=k, random_state=random_state, n_init=10)
        labels = km.fit_predict(X_scaled)
        inertia = float(km.inertia_)
        sil_score = float(silhouette_score(X_scaled, labels))

        evaluation["k_values"].append(k)
        evaluation["inertias"].append(inertia)
        evaluation["silhouette_scores"].append(sil_score)

        if sil_score > best_score:
            best_score = sil_score
            best_k = k

    # Prefer 4 clusters if supported by the behavioral archetypes and decent silhouette
    # As instructed: "Prefer 4 clusters if the data clearly supports four meaningful behavioral groups."
    idx_k4 = evaluation["k_values"].index(4) if 4 in evaluation["k_values"] else -1
    if idx_k4 != -1 and evaluation["silhouette_scores"][idx_k4] >= 0.25:
        recommended = 4
    else:
        recommended = best_k

    evaluation["recommended_k"] = recommended
    return evaluation


def train_kmeans(
    X_scaled: np.ndarray,
    n_clusters: int = 4,
    random_state: int = 42
):
    """
    Trains the K-Means clustering model on scaled features.
    """
    from sklearn.cluster import KMeans

    kmeans = KMeans(
        n_clusters=n_clusters,
        random_state=random_state,
        n_init=10
    )
    cluster_labels = kmeans.fit_predict(X_scaled)
    return kmeans, cluster_labels


def analyze_clusters(
    df: pd.DataFrame,
    cluster_labels: np.ndarray,
    n_clusters: int
) -> Dict[int, Dict[str, Any]]:
    """
    Calculates statistical averages for every cluster:
    - customer count
    - average age
    - average income
    - average total spending
    - average purchase frequency
    - average last purchase days (recency)
    """
    df_temp = df.copy()
    df_temp["cluster"] = cluster_labels

    cluster_stats = {}
    for c in range(n_clusters):
        c_data = df_temp[df_temp["cluster"] == c]
        count = len(c_data)
        if count == 0:
            continue

        stats = {
            "cluster_id": c,
            "customer_count": count,
            "pct_of_total": round((count / len(df_temp)) * 100, 2),
            "avg_age": round(float(c_data["age"].mean()), 1),
            "avg_income": round(float(c_data["income"].mean()), 2),
            "avg_total_spent": round(float(c_data["total_spent"].mean()), 2),
            "avg_purchase_frequency": round(float(c_data["purchase_frequency"].mean()), 1),
            "avg_last_purchase_days": round(float(c_data["last_purchase_days"].mean()), 1),
        }
        cluster_stats[c] = stats

    return cluster_stats


def assign_segment_labels(cluster_stats: Dict[int, Dict[str, Any]]) -> Dict[int, Dict[str, str]]:
    """
    Intelligently maps arbitrary K-Means cluster IDs to meaningful business segments
    based on the cluster's behavioral metrics:

    1. Inactive Customers:
       - Highest average last_purchase_days (long lapse since last purchase).
    2. Premium Customers:
       - Highest total spending and high purchase frequency among active cohorts.
    3. New Customers:
       - Low purchase frequency (early lifecycle), low total spending, but recent activity.
    4. Regular Customers:
       - Moderate spending, moderate frequency, steady activity.

    Returns:
        mapping: {cluster_id: {"segment": segment_name, "reason": explanation}}
    """
    remaining_clusters = list(cluster_stats.keys())
    mapping = {}

    # Step 1: Identify Inactive Customers (highest average last_purchase_days)
    inactive_c = max(remaining_clusters, key=lambda c: cluster_stats[c]["avg_last_purchase_days"])
    mapping[inactive_c] = {
        "segment": "Inactive Customer",
        "reason": f"High recency (avg {cluster_stats[inactive_c]['avg_last_purchase_days']} days since last order) and reduced purchase frequency."
    }
    remaining_clusters.remove(inactive_c)

    # Step 2: Identify Premium Customers (highest average total spending among remaining)
    premium_c = max(remaining_clusters, key=lambda c: cluster_stats[c]["avg_total_spent"])
    mapping[premium_c] = {
        "segment": "Premium Customer",
        "reason": f"High spending (avg ${cluster_stats[premium_c]['avg_total_spent']:,.2f}), frequent purchases (avg {cluster_stats[premium_c]['avg_purchase_frequency']} orders), and recent activity."
    }
    remaining_clusters.remove(premium_c)

    # Step 3: Identify New Customers vs Regular Customers
    # New Customers have lowest purchase frequency and low spending, but recent activity
    if len(remaining_clusters) >= 2:
        # Sort remaining by purchase frequency ascending
        new_c = min(remaining_clusters, key=lambda c: cluster_stats[c]["avg_purchase_frequency"])
        mapping[new_c] = {
            "segment": "New Customer",
            "reason": f"Early lifecycle stage with low order count (avg {cluster_stats[new_c]['avg_purchase_frequency']} orders) and low spending, but recent purchase (avg {cluster_stats[new_c]['avg_last_purchase_days']} days)."
        }
        remaining_clusters.remove(new_c)

        regular_c = remaining_clusters[0]
        mapping[regular_c] = {
            "segment": "Regular Customer",
            "reason": f"Consistent repeat buying behavior with moderate spending (avg ${cluster_stats[regular_c]['avg_total_spent']:,.2f}) and active frequency (avg {cluster_stats[regular_c]['avg_purchase_frequency']} orders)."
        }
    elif len(remaining_clusters) == 1:
        regular_c = remaining_clusters[0]
        mapping[regular_c] = {
            "segment": "Regular Customer",
            "reason": "Moderate spending and consistent purchase frequency."
        }

    return mapping


def update_database_segments(df: pd.DataFrame, cluster_labels: np.ndarray, mapping: Dict[int, Dict[str, str]]) -> int:
    """
    Updates the 'segment' column in the SQLite customer table without modifying
    any other existing fields.
    """
    db = SessionLocal()
    updated_count = 0
    try:
        # Create mapping of customer_id -> segment label
        customer_segments = {}
        for idx, row in df.iterrows():
            c_label = cluster_labels[idx]
            seg_name = mapping[c_label]["segment"]
            customer_segments[row["customer_id"]] = seg_name

        # Query all matching customers and update their segment
        customers = db.query(Customer).filter(Customer.customer_id.in_(customer_segments.keys())).all()
        for c in customers:
            new_seg = customer_segments.get(c.customer_id)
            if new_seg:
                c.segment = new_seg
                updated_count += 1

        db.commit()
        return updated_count
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def save_model(
    kmeans_model: Any,
    scaler: Any,
    metadata: Dict[str, Any],
    save_dir: str = None
) -> Dict[str, str]:
    """
    Persists trained K-Means model, StandardScaler, and metadata to ai/saved_models/.
    """
    import joblib

    if save_dir is None:
        save_dir = os.path.join(PROJECT_ROOT, "ai", "saved_models")

    os.makedirs(save_dir, exist_ok=True)

    model_path = os.path.join(save_dir, "kmeans_model.joblib")
    scaler_path = os.path.join(save_dir, "scaler.joblib")
    meta_path = os.path.join(save_dir, "model_metadata.json")

    joblib.dump(kmeans_model, model_path)
    joblib.dump(scaler, scaler_path)

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4)

    return {
        "model_path": model_path,
        "scaler_path": scaler_path,
        "metadata_path": meta_path
    }
