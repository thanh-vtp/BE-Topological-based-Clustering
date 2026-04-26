from fastapi import FastAPI, HTTPException
import pandas as pd
import numpy as np

from arcgis_service import fetch_data_from_arcgis
from clustering import topological_clustering

# Khởi tạo App FastAPI
app = FastAPI(
    title="Smart Route Finder API",
    description="API xử lý phân cụm dựa trên Topology cho ứng dụng Flutter",
    version="1.0.0"
)

# API Test xem Server có chạy không
@app.get("/")
def read_root():
    return {"status": "success", "message": "Backend Python đang hoạt động bình thường!"}

# Khung API xử lý phân cụm (Bạn sẽ thêm logic ArcGIS vào đây sau)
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
                "data":[]
            }

        # Bước 2: Truyền dữ liệu vào thuật toán phân cụm
        df_clustered = topological_clustering(df_raw)
        
        # Bước 3: Tiền xử lý trước khi trả về JSON
        # JSON không hỗ trợ định dạng NaN (Not a Number) của Pandas/Numpy
        # Ta phải chuyển đổi tất cả NaN thành None (tương đương null trong JSON/Dart)
        df_clustered = df_clustered.replace({np.nan: None})
        
        # Chuyển đổi DataFrame thành dạng List of Dictionaries
        # Ví dụ:[{'OBJECTID': 1, 'latitude': 10.0, 'longitude': 106.0, 'Cluster_ID': 0}, ...]
        result_data = df_clustered.to_dict(orient="records")

        # Bước 4: Trả kết quả về cho Flutter
        return {
            "status": "success",
            "message": "Phân cụm thành công",
            "total_records": len(result_data),
            "params_received": {"lat": lat, "lng": lng, "radius_km": radius_km},
            "data": result_data
        }

    except Exception as e:
        # Nếu có lỗi bất ngờ xảy ra (mất mạng, thuật toán lỗi...), trả về lỗi 500
        print(f"Lỗi API: {e}")
        raise HTTPException(status_code=500, detail=str(e))

