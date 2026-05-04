"""
DBSCAN Clustering Implementation
Theo thuật toán từ sklearn.cluster.DBSCAN
"""
import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score


def dbscan_clustering(df: pd.DataFrame, eps: float = 0.3, min_samples: int = 10, 
                      normalize: bool = False) -> pd.DataFrame:
    """
    Thực hiện DBSCAN clustering trên DataFrame
    
    Args:
        df: DataFrame chứa dữ liệu với columns 'longitude', 'latitude'
        eps: Bán kính epsilon (khoảng cách tối đa giữa 2 điểm trong cùng 1 cụm)
        min_samples: Số điểm tối thiểu để tạo thành 1 core point
        normalize: Có chuẩn hóa dữ liệu không (StandardScaler)
        
    Returns:
        DataFrame với thêm cột 'Cluster_ID' và 'Is_Core_Point'
    """
    if df.empty:
        return df
    
    # Lọc bỏ các dòng thiếu tọa độ
    df = df.dropna(subset=['latitude', 'longitude'])
    
    # Chuyển đổi sang float
    df['latitude'] = df['latitude'].astype(float)
    df['longitude'] = df['longitude'].astype(float)
    
    # Lấy tọa độ
    X = df[['longitude', 'latitude']].values
    
    # Chuẩn hóa dữ liệu nếu cần (giống trong notebook)
    if normalize:
        scaler = StandardScaler()
        X = scaler.fit_transform(X)
    
    # Thực hiện DBSCAN clustering
    db = DBSCAN(eps=eps, min_samples=min_samples).fit(X)
    
    # Lấy labels và core samples
    labels = db.labels_
    core_samples_mask = np.zeros_like(labels, dtype=bool)
    core_samples_mask[db.core_sample_indices_] = True
    
    # Gán vào DataFrame
    df['Cluster_ID'] = labels.astype(int)
    df['Is_Core_Point'] = core_samples_mask
    
    # Thống kê
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    n_noise = list(labels).count(-1)
    
    return df


def get_clustering_metrics(df: pd.DataFrame, y_true: np.ndarray = None) -> dict:
    """
    Tính toán các metrics đánh giá clustering
    
    Args:
        df: DataFrame sau khi clustering (có cột Cluster_ID)
        y_true: Ground truth labels (nếu có)
        
    Returns:
        Dictionary chứa các metrics
    """
    if df.empty or 'Cluster_ID' not in df.columns:
        return {}
    
    X = df[['longitude', 'latitude']].values
    labels = df['Cluster_ID'].values
    
    metrics = {}
    
    # Số cụm
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    metrics['n_clusters'] = n_clusters
    
    # Số điểm nhiễu
    n_noise = list(labels).count(-1)
    metrics['n_noise'] = n_noise
    
    # Tỷ lệ nhiễu
    metrics['noise_ratio'] = n_noise / len(labels) if len(labels) > 0 else 0
    
    # Silhouette Coefficient (chỉ tính nếu có ít nhất 2 cụm và không phải tất cả là noise)
    if n_clusters >= 2 and n_noise < len(labels):
        # Loại bỏ noise points (-1) khi tính silhouette
        mask = labels != -1
        if mask.sum() > 0:
            try:
                sc = silhouette_score(X[mask], labels[mask])
                metrics['silhouette_score'] = sc
            except:
                metrics['silhouette_score'] = None
    else:
        metrics['silhouette_score'] = None
    
    # Adjusted Rand Index (nếu có ground truth)
    if y_true is not None and len(y_true) == len(labels):
        ari = adjusted_rand_score(y_true, labels)
        metrics['adjusted_rand_index'] = ari
    
    # Core points statistics
    if 'Is_Core_Point' in df.columns:
        n_core = df['Is_Core_Point'].sum()
        metrics['n_core_points'] = int(n_core)
        metrics['core_ratio'] = n_core / len(df) if len(df) > 0 else 0
    
    return metrics


def print_clustering_summary(df: pd.DataFrame, metrics: dict = None):
    """
    In ra tóm tắt kết quả clustering
    
    Args:
        df: DataFrame sau khi clustering
        metrics: Dictionary chứa metrics (nếu có)
    """
    if df.empty:
        print("DataFrame rỗng!")
        return
    
    if 'Cluster_ID' not in df.columns:
        print("Chưa thực hiện clustering!")
        return
    
    print("\n" + "="*60)
    print("DBSCAN CLUSTERING SUMMARY")
    print("="*60)
    
    if metrics:
        print(f"Số cụm: {metrics.get('n_clusters', 'N/A')}")
        print(f"Số điểm nhiễu: {metrics.get('n_noise', 'N/A')}")
        print(f"Tỷ lệ nhiễu: {metrics.get('noise_ratio', 0):.2%}")
        
        if 'n_core_points' in metrics:
            print(f"Số core points: {metrics['n_core_points']}")
            print(f"Tỷ lệ core points: {metrics.get('core_ratio', 0):.2%}")
        
        if metrics.get('silhouette_score') is not None:
            print(f"Silhouette Score: {metrics['silhouette_score']:.4f}")
        
        if 'adjusted_rand_index' in metrics:
            print(f"Adjusted Rand Index: {metrics['adjusted_rand_index']:.4f}")
    
    print("\nPhân bố điểm theo cụm:")
    cluster_counts = df['Cluster_ID'].value_counts().sort_index()
    for cluster_id, count in cluster_counts.items():
        if cluster_id == -1:
            print(f"  Noise (ID=-1): {count} điểm")
        else:
            print(f"  Cluster {cluster_id}: {count} điểm")
    
    print("="*60 + "\n")


def auto_tune_eps(df: pd.DataFrame, min_samples: int = 10, 
                  percentile: float = 90.0) -> float:
    """
    Tự động tìm eps tối ưu dựa trên k-distance graph
    
    Args:
        df: DataFrame chứa dữ liệu
        min_samples: Số điểm tối thiểu (k)
        percentile: Percentile để chọn eps (mặc định 90%)
        
    Returns:
        eps tối ưu
    """
    from scipy.spatial import distance_matrix
    
    if df.empty:
        return 0.3
    
    X = df[['longitude', 'latitude']].values
    
    # Tính ma trận khoảng cách
    dist_mat = distance_matrix(X, X)
    
    # Với mỗi điểm, tìm khoảng cách đến k-nearest neighbor
    k = min_samples
    k_distances = []
    
    for i in range(len(X)):
        # Sắp xếp khoảng cách và lấy điểm thứ k (bỏ qua chính nó)
        distances = np.sort(dist_mat[i])
        if len(distances) > k:
            k_distances.append(distances[k])
    
    # Lấy percentile của k-distances
    eps = np.percentile(k_distances, percentile)
    
    return eps
