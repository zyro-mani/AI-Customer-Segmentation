"""
Training pipeline script for AI Customer Segmentation.
Executes data extraction, preprocessing, cluster evaluation, K-Means fitting,
behavioral analysis, dynamic business labeling, model serialization, and database update.
"""
import os
import sys
from datetime import datetime, timezone

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai.segmentation import (
    FEATURE_COLUMNS,
    load_customer_data,
    preprocess_data,
    find_optimal_clusters,
    train_kmeans,
    analyze_clusters,
    assign_segment_labels,
    update_database_segments,
    save_model
)


def run_training_pipeline():
    print("=" * 45)
    print("AI CUSTOMER SEGMENTATION")
    print("=" * 45)

    # 1. Load customer data from database
    df_raw = load_customer_data()
    total_loaded = len(df_raw)
    print(f"\nCustomers loaded: {total_loaded}")

    print("\nFeatures:")
    for col in FEATURE_COLUMNS:
        print(f"- {col}")

    # 2. Preprocess & Scale
    initial_nulls = int(df_raw[FEATURE_COLUMNS].isnull().sum().sum())
    print(f"\nMissing values: {initial_nulls}")

    df_clean, X_scaled, scaler = preprocess_data(df_raw)
    valid_records = len(df_clean)
    print(f"Valid records: {valid_records}")

    # 3. Cluster Evaluation (Elbow & Silhouette)
    print("\n" + "-" * 45)
    print("CLUSTER EVALUATION")
    print("-" * 45)

    eval_results = find_optimal_clusters(X_scaled, k_min=2, k_max=8, random_state=42)
    for k, inertia, sil in zip(eval_results["k_values"], eval_results["inertias"], eval_results["silhouette_scores"]):
        print(f"K={k}  Inertia: {inertia:>10.2f}  |  Silhouette Score: {sil:.4f}")

    selected_k = eval_results["recommended_k"]
    print(f"\nSelected clusters: {selected_k}")

    # 4. Train K-Means
    kmeans_model, cluster_labels = train_kmeans(X_scaled, n_clusters=selected_k, random_state=42)

    # 5. Cluster Analysis
    print("\n" + "-" * 45)
    print("CLUSTER ANALYSIS")
    print("-" * 45)

    cluster_stats = analyze_clusters(df_clean, cluster_labels, selected_k)
    for c_id, stats in sorted(cluster_stats.items()):
        print(f"\nCluster {c_id}:")
        print(f"  Customers:         {stats['customer_count']} ({stats['pct_of_total']}%)")
        print(f"  Average Spending:  ${stats['avg_total_spent']:,.2f}")
        print(f"  Average Frequency: {stats['avg_purchase_frequency']} purchases")
        print(f"  Average Recency:   {stats['avg_last_purchase_days']} days")
        print(f"  Average Income:    ${stats['avg_income']:,.2f}")
        print(f"  Average Age:       {stats['avg_age']} years")

    # 6. Assign Business Segment Labels dynamically
    segment_mapping = assign_segment_labels(cluster_stats)

    print("\n" + "-" * 45)
    print("DYNAMIC SEGMENT MAPPING & RATIONALE")
    print("-" * 45)
    for c_id, mapping_info in sorted(segment_mapping.items()):
        print(f"Cluster {c_id} -> {mapping_info['segment']}")
        print(f"  Rationale: {mapping_info['reason']}")

    # 7. Final Segments Summary
    print("\n" + "-" * 45)
    print("FINAL SEGMENTS")
    print("-" * 45)

    segment_counts = {}
    for c_id, mapping_info in segment_mapping.items():
        s_name = mapping_info["segment"]
        count = cluster_stats[c_id]["customer_count"]
        segment_counts[s_name] = count

    for seg, count in sorted(segment_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"{seg}s: {count} ({round(count / valid_records * 100, 1)}%)")

    # 8. Save Model
    metadata = {
        "model_name": "KMeans Customer Segmentation",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "total_records": valid_records,
        "n_clusters": selected_k,
        "features": FEATURE_COLUMNS,
        "cluster_statistics": cluster_stats,
        "segment_mapping": {str(k): v for k, v in segment_mapping.items()},
        "evaluation": {
            "k_values": eval_results["k_values"],
            "inertias": eval_results["inertias"],
            "silhouette_scores": eval_results["silhouette_scores"]
        }
    }
    paths = save_model(kmeans_model, scaler, metadata)
    print("\n" + "-" * 45)
    print("Model saved successfully.")
    print(f"  Model:    {paths['model_path']}")
    print(f"  Scaler:   {paths['scaler_path']}")
    print(f"  Metadata: {paths['metadata_path']}")

    # 9. Update Database
    updated_records = update_database_segments(df_clean, cluster_labels, segment_mapping)
    print(f"\nDatabase updated successfully: {updated_records} customer records assigned segments.")

    print("\n" + "=" * 45)
    print("PHASE 3 COMPLETED")
    print("=" * 45)

    return {
        "total_analyzed": valid_records,
        "selected_k": selected_k,
        "cluster_stats": cluster_stats,
        "segment_counts": segment_counts,
        "updated_records": updated_records,
        "paths": paths
    }


if __name__ == "__main__":
    run_training_pipeline()
