"""
DBSCAN Clustering Implementation
Theo thuật toán từ sklearn.cluster.DBSCAN
"""
import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score
from scipy.spatial import ConvexHull
from typing import List, Dict, Any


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



def create_cluster_polygons(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Tạo polygon (Convex Hull) cho mỗi cluster với centroid, radius, density, severity, và bbox
    
    Args:
        df: DataFrame sau khi clustering (có cột Cluster_ID, longitude, latitude)
        
    Returns:
        List of cluster polygons với format ArcGIS-compatible
    """
    from math import radians, cos, sin, sqrt, atan2, pi
    
    def haversine_distance(lon1, lat1, lon2, lat2):
        """Tính khoảng cách Haversine giữa 2 điểm (đơn vị: mét)"""
        R = 6371000  # Bán kính Trái Đất (mét)
        
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        return R * c
    
    def calculate_severity(incident_count: int, density: float, radius_m: float) -> str:
        """
        Tính mức độ nghiêm trọng của cluster
        
        Ưu tiên incident_count (nghiệp vụ giao thông: số tai nạn quan trọng hơn mật độ)
        
        Args:
            incident_count: Số sự cố
            density: Mật độ (incidents/km²) - dùng làm yếu tố phụ
            radius_m: Bán kính (mét)
        
        Returns:
            'high', 'medium', hoặc 'low'
        """
        # Ưu tiên incident_count (nghiệp vụ giao thông)
        if incident_count >= 10:
            return "high"
        elif incident_count >= 5:
            return "medium"
        else:
            # Với cluster nhỏ (< 5 incidents), xem xét density và radius
            # Chỉ nâng lên medium nếu thực sự dày đặc
            if incident_count >= 3 and density >= 20.0 and radius_m < 100:
                return "medium"
            else:
                return "low"
    
    def calculate_cluster_type(cluster_points: np.ndarray, bbox: dict) -> str:
        """
        Xác định hình dạng cluster: compact, linear, hoặc dispersed
        
        Args:
            cluster_points: Array các điểm (longitude, latitude)
            bbox: Bounding box {xmin, ymin, xmax, ymax}
        
        Returns:
            'compact', 'linear', hoặc 'dispersed'
        """
        if len(cluster_points) < 3:
            return "compact"
        
        # Tính aspect ratio của bbox
        width = bbox['xmax'] - bbox['xmin']
        height = bbox['ymax'] - bbox['ymin']
        
        # Tránh chia cho 0
        if width < 1e-10 and height < 1e-10:
            return "compact"
        
        aspect_ratio = max(width, height) / (min(width, height) + 1e-10)
        
        # Linear: dài và hẹp (ví dụ: dọc theo đường)
        if aspect_ratio > 3.0:
            return "linear"
        # Compact: gần hình vuông/tròn
        elif aspect_ratio < 2.0:
            return "compact"
        # Dispersed: trung gian
        else:
            return "dispersed"
    
    if df.empty or 'Cluster_ID' not in df.columns:
        return []
    
    clusters = []
    
    # Lấy unique cluster IDs (bỏ qua noise = -1)
    cluster_ids = df[df['Cluster_ID'] != -1]['Cluster_ID'].unique()
    
    for cluster_id in sorted(cluster_ids):
        # Lấy tất cả điểm trong cluster này
        cluster_points = df[df['Cluster_ID'] == cluster_id][['longitude', 'latitude']].values
        
        # Tính centroid (trung tâm)
        centroid_lng = float(cluster_points[:, 0].mean())
        centroid_lat = float(cluster_points[:, 1].mean())
        
        # Tính tất cả khoảng cách từ centroid đến các điểm
        distances = []
        for point in cluster_points:
            distance = haversine_distance(centroid_lng, centroid_lat, point[0], point[1])
            distances.append(distance)
        
        # Tính các loại radius khác nhau
        max_distance = max(distances) if distances else 0.0
        avg_distance = sum(distances) / len(distances) if distances else 0.0
        
        # Display radius: để hiển thị Circle hotspot (đẹp, gọn)
        # Dùng percentile 80% hoặc average * 1.5 (tùy nào nhỏ hơn)
        p80_distance = float(np.percentile(distances, 80)) if distances else 0.0
        avg_x_1_5 = avg_distance * 1.5
        display_radius_m = min(p80_distance, avg_x_1_5)
        
        # Impact radius: để route avoidance (bao phủ toàn bộ cluster)
        # Dùng max distance
        impact_radius_m = float(max_distance)
        
        # Nếu display radius quá nhỏ, dùng min 50m
        if display_radius_m < 50.0:
            display_radius_m = 50.0
        
        # Nếu impact radius quá nhỏ, dùng min 100m
        if impact_radius_m < 100.0:
            impact_radius_m = 100.0
        
        # Tính area (diện tích circle, đơn vị: km²)
        # Dùng display_radius_m cho density calculation
        # QUAN TRỌNG: Thêm ngưỡng tối thiểu để tránh density bùng nổ
        min_radius_m = 50.0  # Tối thiểu 50m
        effective_radius_m = max(display_radius_m, min_radius_m)
        area_km2 = (pi * effective_radius_m * effective_radius_m) / 1_000_000
        
        # Tính density (mật độ: incidents/km²)
        incident_count = len(cluster_points)
        density = incident_count / area_km2 if area_km2 > 0 else 0.0
        
        # Tính severity (mức độ nghiêm trọng) - ưu tiên incident_count
        # Dùng impact_radius_m để đánh giá cluster có quá rộng không
        severity = calculate_severity(incident_count, density, impact_radius_m)
        
        # Tính bounding box
        min_lng = float(cluster_points[:, 0].min())
        max_lng = float(cluster_points[:, 0].max())
        min_lat = float(cluster_points[:, 1].min())
        max_lat = float(cluster_points[:, 1].max())
        
        bbox = {
            "xmin": min_lng,
            "ymin": min_lat,
            "xmax": max_lng,
            "ymax": max_lat
        }
        
        # Tính cluster type (compact/linear/dispersed)
        cluster_type = calculate_cluster_type(cluster_points, bbox)
        
        # Lấy danh sách OBJECTID của incidents trong cluster
        incident_object_ids = df[df['Cluster_ID'] == cluster_id]['OBJECTID'].tolist()
        
        if len(cluster_points) < 3:
            # Nếu ít hơn 3 điểm, không thể tạo polygon
            # Trả về bounding box đơn giản
            polygon_coords = [
                [min_lng, min_lat],
                [max_lng, min_lat],
                [max_lng, max_lat],
                [min_lng, max_lat],
                [min_lng, min_lat]  # Đóng polygon
            ]
        else:
            # Tính Convex Hull
            try:
                hull = ConvexHull(cluster_points)
                # Lấy các điểm của hull
                hull_points = cluster_points[hull.vertices]
                
                # QUAN TRỌNG: Sắp xếp các điểm theo thứ tự counter-clockwise
                # Tính góc từ centroid đến mỗi điểm
                from math import atan2
                angles = []
                for point in hull_points:
                    angle = atan2(point[1] - centroid_lat, point[0] - centroid_lng)
                    angles.append(angle)
                
                # Sắp xếp điểm theo góc
                sorted_indices = np.argsort(angles)
                hull_points_sorted = hull_points[sorted_indices]
                
                # Chuyển sang list và thêm điểm đầu vào cuối để đóng polygon
                polygon_coords = hull_points_sorted.tolist()
                polygon_coords.append(polygon_coords[0])
            except Exception as e:
                # Fallback: dùng bounding box
                polygon_coords = [
                    [min_lng, min_lat],
                    [max_lng, min_lat],
                    [max_lng, max_lat],
                    [min_lng, max_lat],
                    [min_lng, min_lat]
                ]
        
        # Tạo cluster info
        cluster_info = {
            "cluster_id": int(cluster_id),
            "incident_count": incident_count,
            "incident_object_ids": [int(oid) for oid in incident_object_ids],
            "centroid": {
                "lat": centroid_lat,
                "lng": centroid_lng
            },
            "display_radius_m": round(display_radius_m, 2),  # Cho visualization (Circle đẹp)
            "impact_radius_m": round(impact_radius_m, 2),    # Cho route avoidance (toàn bộ cluster)
            "avg_radius_m": round(avg_distance, 2),          # Average distance (reference)
            "density": round(density, 2),
            "severity": severity,
            "cluster_type": cluster_type,
            "bbox": bbox,
            "polygon": polygon_coords,  # Dùng cho route avoidance (chính xác hơn circle)
            "geometry": {
                "rings": [polygon_coords],
                "spatialReference": {"wkid": 4326}
            }
        }
        
        clusters.append(cluster_info)
    
    return clusters
