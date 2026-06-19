#!/usr/bin/env python3
"""
Test và so sánh 2 thuật toán clustering với data thật từ ArcGIS:
1. clustering.py (topological_clustering) - Thuật toán hiện tại
2. dbscan_clustering.py (dbscan_clustering) - Thuật toán DBSCAN chuẩn
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from tabulate import tabulate
import os

from arcgis_service import fetch_data_from_arcgis
from clustering import topological_clustering
from dbscan_clustering import (
    dbscan_clustering, 
    get_clustering_metrics, 
    print_clustering_summary,
    auto_tune_eps
)

# Tạo thư mục output nếu chưa có
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def test_topological_clustering(df: pd.DataFrame):
    """
    Test thuật toán topological_clustering (hiện tại)
    """
    print("\n" + "="*70)
    print("TEST 1: TOPOLOGICAL CLUSTERING (clustering.py)")
    print("="*70)
    
    df_result = topological_clustering(df.copy())
    
    # Tính metrics
    metrics = get_clustering_metrics(df_result)
    
    return df_result, metrics


def test_dbscan_clustering(df: pd.DataFrame, eps=None, min_samples=10):
    """
    Test thuật toán DBSCAN chuẩn
    """
    print("\n" + "="*70)
    print("TEST 2: DBSCAN CLUSTERING (dbscan_clustering.py)")
    print("="*70)
    
    # Auto-tune eps nếu không được cung cấp
    if eps is None:
        eps = auto_tune_eps(df, min_samples=min_samples)
        print(f"Auto-tuned eps: {eps:.6f}")
    
    print(f"Parameters: eps={eps:.6f}, min_samples={min_samples}")
    
    df_result = dbscan_clustering(df.copy(), eps=eps, min_samples=min_samples)
    
    # Tính metrics
    metrics = get_clustering_metrics(df_result)
    print_clustering_summary(df_result, metrics)
    
    return df_result, metrics


def compare_results(df1: pd.DataFrame, df2: pd.DataFrame, 
                   metrics1: dict, metrics2: dict):
    """
    So sánh kết quả 2 thuật toán
    """
    print("\n" + "="*70)
    print("SO SÁNH KẾT QUẢ")
    print("="*70)
    
    comparison = []
    
    # So sánh số cụm
    comparison.append([
        "Số cụm",
        metrics1.get('n_clusters', 'N/A'),
        metrics2.get('n_clusters', 'N/A')
    ])
    
    # So sánh số điểm nhiễu
    comparison.append([
        "Số điểm nhiễu",
        metrics1.get('n_noise', 'N/A'),
        metrics2.get('n_noise', 'N/A')
    ])
    
    # So sánh tỷ lệ nhiễu
    comparison.append([
        "Tỷ lệ nhiễu",
        f"{metrics1.get('noise_ratio', 0):.2%}",
        f"{metrics2.get('noise_ratio', 0):.2%}"
    ])
    
    # So sánh Silhouette Score
    sc1 = metrics1.get('silhouette_score')
    sc2 = metrics2.get('silhouette_score')
    comparison.append([
        "Silhouette Score",
        f"{sc1:.4f}" if sc1 is not None else "N/A",
        f"{sc2:.4f}" if sc2 is not None else "N/A"
    ])
    
    # So sánh Core Points (nếu có)
    if 'n_core_points' in metrics2:
        comparison.append([
            "Core Points",
            "N/A",
            f"{metrics2['n_core_points']} ({metrics2.get('core_ratio', 0):.2%})"
        ])
    
    headers = ["Metric", "Topological", "DBSCAN"]
    print(tabulate(comparison, headers=headers, tablefmt='pipe'))
    print()


def visualize_comparison(df1: pd.DataFrame, df2: pd.DataFrame):
    """
    Visualize kết quả 2 thuật toán
    """
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    
    # Plot 1: Topological Clustering
    ax1 = axes[0]
    if 'Cluster_ID' in df1.columns:
        # Tạo colormap
        unique_labels = df1['Cluster_ID'].unique()
        n_clusters = len(unique_labels) - (1 if -1 in unique_labels else 0)
        
        scatter1 = ax1.scatter(
            df1['longitude'], 
            df1['latitude'], 
            c=df1['Cluster_ID'], 
            cmap='viridis',
            s=50,
            alpha=0.6,
            edgecolors='k',
            linewidths=0.5
        )
        plt.colorbar(scatter1, ax=ax1, label='Cluster ID')
        ax1.set_title(f'Topological Clustering\n({n_clusters} clusters, {list(df1["Cluster_ID"]).count(-1)} noise points)')
    ax1.set_xlabel('Longitude')
    ax1.set_ylabel('Latitude')
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: DBSCAN Clustering
    ax2 = axes[1]
    if 'Cluster_ID' in df2.columns:
        # Tách core points và noise
        core_mask = df2['Is_Core_Point'] if 'Is_Core_Point' in df2.columns else np.ones(len(df2), dtype=bool)
        
        # Plot core points
        core_df = df2[core_mask & (df2['Cluster_ID'] != -1)]
        if not core_df.empty:
            scatter2 = ax2.scatter(
                core_df['longitude'],
                core_df['latitude'],
                c=core_df['Cluster_ID'],
                cmap='viridis',
                s=50,
                alpha=0.8,
                edgecolors='k',
                linewidths=0.5,
                label='Core points'
            )
        
        # Plot border points
        border_df = df2[~core_mask & (df2['Cluster_ID'] != -1)]
        if not border_df.empty:
            ax2.scatter(
                border_df['longitude'],
                border_df['latitude'],
                c=border_df['Cluster_ID'],
                cmap='viridis',
                s=30,
                alpha=0.5,
                edgecolors='k',
                linewidths=0.5,
                label='Border points'
            )
        
        # Plot noise
        noise_df = df2[df2['Cluster_ID'] == -1]
        if not noise_df.empty:
            ax2.scatter(
                noise_df['longitude'],
                noise_df['latitude'],
                c='black',
                s=20,
                alpha=0.3,
                marker='x',
                label='Noise'
            )
        
        if not core_df.empty:
            plt.colorbar(scatter2, ax=ax2, label='Cluster ID')
        
        n_clusters = len(df2['Cluster_ID'].unique()) - (1 if -1 in df2['Cluster_ID'].values else 0)
        ax2.set_title(f'DBSCAN Clustering\n({n_clusters} clusters, {list(df2["Cluster_ID"]).count(-1)} noise points)')
        ax2.legend()
    
    ax2.set_xlabel('Longitude')
    ax2.set_ylabel('Latitude')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Lưu vào thư mục output
    output_path = os.path.join(OUTPUT_DIR, 'clustering_comparison_arcgis.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"✅ Đã lưu visualization: {output_path}")
    plt.show()


def show_sample_data(df1: pd.DataFrame, df2: pd.DataFrame):
    """
    Hiển thị 10 records đầu tiên để so sánh
    """
    print("\n" + "="*70)
    print("SAMPLE DATA COMPARISON (10 records đầu tiên)")
    print("="*70)
    
    # Chọn các cột để hiển thị
    cols = ['OBJECTID', 'longitude', 'latitude']
    
    # Tạo DataFrame so sánh
    comparison_df = df1[cols].head(10).copy()
    comparison_df['Topo_Cluster'] = df1['Cluster_ID'].head(10).values
    comparison_df['DBSCAN_Cluster'] = df2['Cluster_ID'].head(10).values
    
    if 'Is_Core_Point' in df2.columns:
        comparison_df['Is_Core'] = df2['Is_Core_Point'].head(10).values
    
    print(tabulate(comparison_df, headers='keys', tablefmt='pipe', showindex=False))
    print()


def main():
    """
    Main test function
    """
    print("\n" + "🔬 TEST CLUSTERING WITH ARCGIS DATA" + "\n")
    
    # Lấy dữ liệu từ ArcGIS
    print("Đang lấy dữ liệu từ ArcGIS...")
    df = fetch_data_from_arcgis()
    
    if df.empty:
        print("❌ Không có dữ liệu từ ArcGIS!")
        print("💡 Kiểm tra:")
        print("   - File .env có đúng ARCGIS_LAYER_URL?")
        print("   - Token còn hiệu lực?")
        print("   - Kết nối internet?")
        return
    
    print(f"✅ Đã lấy {len(df)} data points từ ArcGIS")
    print(f"   Columns: {list(df.columns)}\n")
    
    # Test 1: Topological Clustering
    df_topo, metrics_topo = test_topological_clustering(df)
    
    # Test 2: DBSCAN Clustering
    # Sử dụng auto-tune eps hoặc có thể set cố định
    df_dbscan, metrics_dbscan = test_dbscan_clustering(
        df, 
        eps=None,  # Auto-tune
        min_samples=2  # Giống topological_clustering
    )
    
    # So sánh kết quả
    compare_results(df_topo, df_dbscan, metrics_topo, metrics_dbscan)
    
    # Hiển thị sample data
    show_sample_data(df_topo, df_dbscan)
    
    # Visualize
    print("Đang tạo visualization...")
    visualize_comparison(df_topo, df_dbscan)
    
    # Export results
    print("\nXuất kết quả ra files...")
    
    # Lưu vào thư mục output
    topo_path = os.path.join(OUTPUT_DIR, 'result_topological_arcgis.csv')
    dbscan_path = os.path.join(OUTPUT_DIR, 'result_dbscan_arcgis.csv')
    
    df_topo.to_csv(topo_path, index=False)
    df_dbscan.to_csv(dbscan_path, index=False)
    
    print(f"✅ Đã xuất: {topo_path}")
    print(f"✅ Đã xuất: {dbscan_path}")
    
    print("\n" + "="*70)
    print("✅ HOÀN THÀNH TEST!")
    print("="*70)


if __name__ == "__main__":
    main()
