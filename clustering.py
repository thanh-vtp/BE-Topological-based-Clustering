import pandas as pd
import numpy as np
from scipy.spatial import distance_matrix
from sklearn.cluster import DBSCAN
import time

def topological_clustering(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
        
    print("2. Bắt đầu tiền xử lý dữ liệu...")
    # Lọc bỏ các dòng bị thiếu tọa độ
    df = df.dropna(subset=['latitude', 'longitude'])
    
    # Chuyển đổi kiểu dữ liệu tọa độ sang float (đề phòng string)
    df['latitude'] = df['latitude'].astype(float)
    df['longitude'] = df['longitude'].astype(float)
    
    # Lấy tọa độ (Đổi NEAR_X, NEAR_Y thành longitude, latitude)
    coords = df[['longitude', 'latitude']].values
    
    print(f"Tổng số điểm dữ liệu hợp lệ: {len(coords)}")
    
    print("3. Đang tính toán mảng khoảng cách Láng giềng gần nhất...")
    start_time = time.time()
    
    # Tính ma trận khoảng cách giữa tất cả các điểm
    dist_mat = distance_matrix(coords, coords)
    
    # Lấy khoảng cách đến láng giềng gần nhất (bỏ qua khoảng cách = 0 của chính nó)
    np.fill_diagonal(dist_mat, np.inf)
    min_distances = dist_mat.min(axis=1)
    
    # Sắp xếp mảng khoảng cách và loại bỏ các giá trị trùng lặp
    unique_sorted_dists = np.unique(np.sort(min_distances))
    
    # Lấy giá trị r tối ưu 
    optimal_index = int(len(unique_sorted_dists) * 0.90) 
    r_optimal = unique_sorted_dists[optimal_index] / 2.0
    
    print(f"   -> Bán kính r tối ưu (theo độ khoảng cách): {r_optimal:.6f}")
    
    print("4. Đang thực hiện mở rộng và gộp cụm (DBSCAN)...")
    eps_threshold = 2 * r_optimal
    
    clustering = DBSCAN(eps=eps_threshold, min_samples=2).fit(coords)
    
    # Gán nhãn cụm vào DataFrame (ép kiểu int để JSON dễ serialize)
    df['Cluster_ID'] = clustering.labels_.astype(int)
    
    end_time = time.time()
    
    # Thống kê
    n_clusters = len(set(clustering.labels_)) - (1 if -1 in clustering.labels_ else 0)
    n_noise = list(clustering.labels_).count(-1)
    
    print(f"5. Hoàn thành! Thời gian chạy phân cụm: {end_time - start_time:.4f} giây")
    print(f" -> Bán kính r tối ưu: {r_optimal:.6f}")
    print(f"   -> Tổng số cụm: {n_clusters}")
    print(f"   -> Tổng số điểm nhiễu: {n_noise}")
    print("--- DỮ LIỆU SAU KHI PHÂN CỤM (5 dòng đầu) ---")
    # Hiển thị các cột quan trọng
    print(df[['OBJECTID', 'latitude', 'longitude', 'Cluster_ID']].head().to_string())
    print("-" * 50)
    
    return df