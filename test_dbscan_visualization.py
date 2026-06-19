"""
Test DBSCAN Clustering với visualization
Sử dụng dữ liệu thật từ ArcGIS Feature Service
"""
import sys
import os
import json
import matplotlib.pyplot as plt
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from arcgis_service import fetch_data_from_arcgis
from dbscan_clustering import (
    dbscan_clustering, 
    auto_tune_eps, 
    create_cluster_polygons,
    get_clustering_metrics
)


def plot_dbscan_clusters(df, save_path='outputs/dbscan_visualization.png'):
    """
    Vẽ biểu đồ phân tán thể hiện các cụm dữ liệu được phát hiện bởi DBSCAN
    
    Args:
        df: DataFrame sau khi clustering
        save_path: Đường dẫn lưu hình
    """
    if df.empty or 'Cluster_ID' not in df.columns:
        print("Không có dữ liệu để vẽ!")
        return
    
    # Lấy tọa độ và cluster labels
    X = df[['longitude', 'latitude']].values
    labels = df['Cluster_ID'].values
    core_samples_mask = df['Is_Core_Point'].values
    
    # Số cụm (không tính noise)
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    unique_labels = set(labels)
    
    # Tạo màu cho từng cluster
    colors = plt.cm.Spectral(np.linspace(0, 1, len(unique_labels)))
    
    # Vẽ biểu đồ
    plt.figure(figsize=(12, 8))
    
    for k, col in zip(unique_labels, colors):
        if k == -1:
            # Noise points - màu đen
            col = [0, 0, 0, 1]
        
        class_member_mask = (labels == k)
        
        # Vẽ core points
        xy_core = X[class_member_mask & core_samples_mask]
        plt.plot(xy_core[:, 0], xy_core[:, 1], 'o', 
                markerfacecolor=tuple(col),
                markeredgecolor='k',
                markersize=10,
                label=f'Cluster {k} (core)' if k != -1 else 'Noise')
        
        # Vẽ border points
        xy_border = X[class_member_mask & ~core_samples_mask]
        plt.plot(xy_border[:, 0], xy_border[:, 1], 'o',
                markerfacecolor=tuple(col),
                markeredgecolor='k',
                markersize=6,
                alpha=0.5)
    
    plt.title(f'Hình. Biểu đồ phân tán thể hiện các cụm dữ liệu được phát hiện bởi thuật toán DBSCAN\n'
              f'Số cụm phát hiện: {n_clusters}',
              fontsize=14, pad=20)
    plt.xlabel('Longitude (Kinh độ)', fontsize=12)
    plt.ylabel('Latitude (Vĩ độ)', fontsize=12)
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Tạo thư mục nếu chưa tồn tại
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    # Lưu hình
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"✅ Đã lưu biểu đồ: {save_path}")
    
    # Hiển thị (comment out nếu chạy trên server)
    # plt.show()
    plt.close()


def save_json_results(clusters, df, metrics, save_path='outputs/dbscan_results.json'):
    """
    Lưu kết quả clustering ra file JSON
    
    Args:
        clusters: List of cluster polygons
        df: DataFrame sau khi clustering
        metrics: Clustering metrics
        save_path: Đường dẫn lưu JSON
    """
    # Chuyển DataFrame thành records
    data_records = df.replace({np.nan: None}).to_dict(orient='records')
    
    # Tạo response object
    response = {
        "status": "success",
        "message": "DBSCAN clustering completed",
        "total_records": len(df),
        "clustering_info": {
            "algorithm": "DBSCAN",
            "n_clusters": metrics.get('n_clusters', 0),
            "n_noise": metrics.get('n_noise', 0),
            "n_core_points": metrics.get('n_core_points', 0),
            "noise_ratio": round(metrics.get('noise_ratio', 0), 4),
            "silhouette_score": metrics.get('silhouette_score'),
        },
        "clusters": clusters,
        "data": data_records
    }
    
    # Tạo thư mục nếu chưa tồn tại
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    # Lưu JSON
    with open(save_path, 'w', encoding='utf-8') as f:
        json.dump(response, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Đã lưu JSON: {save_path}")


def main():
    print("\n" + "="*70)
    print("🧪 TEST DBSCAN CLUSTERING WITH VISUALIZATION")
    print("="*70)
    
    # 1. Lấy dữ liệu từ ArcGIS
    print("\n📡 Đang lấy dữ liệu từ ArcGIS Feature Service...")
    df_raw = fetch_data_from_arcgis()
    
    if df_raw.empty:
        print("❌ Không có dữ liệu từ ArcGIS!")
        return
    
    print(f"✅ Đã lấy {len(df_raw)} data points từ ArcGIS")
    
    # 2. Auto-tune eps
    print("\n🔧 Đang tính toán eps tối ưu...")
    eps = auto_tune_eps(df_raw, min_samples=2, percentile=70.0)
    
    # Giới hạn eps tối đa
    max_eps = 0.005  # ~500 meters
    if eps > max_eps:
        print(f"   ⚠️  eps auto-tuned = {eps:.6f} quá lớn, giới hạn về {max_eps}")
        eps = max_eps
    
    print(f"   eps = {eps:.6f}")
    
    # 3. Thực hiện DBSCAN clustering
    print("\n🔬 Đang thực hiện DBSCAN clustering...")
    df_clustered = dbscan_clustering(df_raw, eps=eps, min_samples=2)
    
    # 4. Tính metrics
    print("\n📊 Đang tính toán metrics...")
    metrics = get_clustering_metrics(df_clustered)
    
    print(f"\nKết quả clustering:")
    print(f"   Số cụm: {metrics['n_clusters']}")
    print(f"   Số điểm nhiễu: {metrics['n_noise']}")
    print(f"   Tỷ lệ nhiễu: {metrics['noise_ratio']:.2%}")
    print(f"   Số core points: {metrics['n_core_points']}")
    
    if metrics.get('silhouette_score'):
        print(f"   Silhouette Score: {metrics['silhouette_score']:.4f}")
    
    # 5. Tạo cluster polygons
    print("\n📐 Đang tạo cluster polygons...")
    clusters = create_cluster_polygons(df_clustered)
    print(f"✅ Đã tạo {len(clusters)} cluster polygons")
    
    # Hiển thị thông tin từng cluster
    print("\n" + "="*70)
    print("📊 CLUSTER DETAILS")
    print("="*70)
    for cluster in clusters:
        print(f"\n🔷 Cluster {cluster['cluster_id']}:")
        print(f"   Incidents: {cluster['incident_count']}")
        print(f"   Display Radius: {cluster['display_radius_m']:.2f}m")
        print(f"   Impact Radius: {cluster['impact_radius_m']:.2f}m")
        print(f"   Density: {cluster['density']:.2f} incidents/km²")
        print(f"   Severity: {cluster['severity']}")
        print(f"   Type: {cluster['cluster_type']}")
    
    # 6. Vẽ biểu đồ
    print("\n" + "="*70)
    print("🎨 CREATING VISUALIZATION")
    print("="*70)
    plot_dbscan_clusters(df_clustered, 'outputs/dbscan_visualization.png')
    
    # 7. Lưu JSON
    print("\n" + "="*70)
    print("💾 SAVING JSON RESULTS")
    print("="*70)
    save_json_results(clusters, df_clustered, metrics, 'outputs/dbscan_results.json')
    
    print("\n" + "="*70)
    print("✅ TEST HOÀN THÀNH!")
    print("="*70)
    print(f"\nOutput files:")
    print(f"   📊 Biểu đồ: outputs/dbscan_visualization.png")
    print(f"   📄 JSON: outputs/dbscan_results.json")
    print("\n")


if __name__ == "__main__":
    main()
