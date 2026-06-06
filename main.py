from fastapi import FastAPI, HTTPException
import pandas as pd
import numpy as np

from arcgis_service import fetch_data_from_arcgis
from dbscan_clustering import dbscan_clustering, auto_tune_eps, create_cluster_polygons

# Khởi tạo App FastAPI
app = FastAPI(
    title="Smart Route Finder API",
    description="API xử lý phân cụm dựa trên DBSCAN cho ứng dụng Flutter",
    version="2.3.1"
)

# API Test xem Server có chạy không
@app.get("/")
def read_root():
    return {"status": "success", "message": "Backend Python đang hoạt động bình thường!"}

# API xử lý phân cụm
@app.get("/api/cluster")
def calculate_clusters(lat: float = 0.0, lng: float = 0.0, radius_km: float = 1.0):
    try:
        # Bước 1: Lấy dữ liệu thô từ ArcGIS
        df_raw = fetch_data_from_arcgis()
        
        # Kiểm tra nếu không có dữ liệu
        if df_raw.empty:
            return {
                "status": "success", 
                "message": "Không có dữ liệu sự cố nào từ ArcGIS",
                "total_records": 0,
                "data": []
            }

        # Bước 2: Auto-tune eps và thực hiện DBSCAN clustering
        # Giảm percentile xuống 70% để eps nhỏ hơn (phù hợp với giao thông đô thị)
        eps = auto_tune_eps(df_raw, min_samples=2, percentile=70.0)
        
        # Đảm bảo eps không quá lớn (tối đa ~500m)
        max_eps = 0.005  # ~500 meters in degrees
        if eps > max_eps:
            eps = max_eps
        
        df_clustered = dbscan_clustering(df_raw, eps=eps, min_samples=2)
        
        # Bước 3: Tiền xử lý trước khi trả về JSON
        # JSON không hỗ trợ định dạng NaN (Not a Number) của Pandas/Numpy
        # Ta phải chuyển đổi tất cả NaN thành None (tương đương null trong JSON/Dart)
        df_clustered = df_clustered.replace({np.nan: None})
        
        # Chuyển đổi boolean sang int cho Is_Core_Point
        if 'Is_Core_Point' in df_clustered.columns:
            df_clustered['Is_Core_Point'] = df_clustered['Is_Core_Point'].astype(int)
        
        # Chỉ lấy các cột cần thiết
        required_columns = ['OBJECTID', 'longitude', 'latitude', 'Cluster_ID', 'Is_Core_Point']
        df_result = df_clustered[required_columns]
        
        # Chuyển đổi DataFrame thành dạng List of Dictionaries
        result_data = df_result.to_dict(orient="records")

        # Thống kê
        n_clusters = len(set(df_clustered['Cluster_ID'])) - (1 if -1 in df_clustered['Cluster_ID'].values else 0)
        n_noise = list(df_clustered['Cluster_ID']).count(-1)
        n_core = df_clustered['Is_Core_Point'].sum() if 'Is_Core_Point' in df_clustered.columns else 0

        # Tạo polygons cho mỗi cluster
        cluster_polygons = create_cluster_polygons(df_clustered)

        # Bước 4: Trả kết quả về cho Flutter
        return {
            "status": "success",
            "message": "Phân cụm thành công",
            "total_records": len(result_data),
            "clustering_info": {
                "algorithm": "DBSCAN",
                "n_clusters": int(n_clusters),
                "n_noise": int(n_noise),
                "n_core_points": int(n_core),
                "eps": float(eps)
            },
            "clusters": cluster_polygons,
            "params_received": {"lat": lat, "lng": lng, "radius_km": radius_km},
            "data": result_data
        }

    except Exception as e:
        # Nếu có lỗi bất ngờ xảy ra (mất mạng, thuật toán lỗi...), trả về lỗi 500
        print(f"Lỗi API: {e}")
        raise HTTPException(status_code=500, detail=str(e))

