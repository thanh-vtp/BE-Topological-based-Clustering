from fastapi import FastAPI
import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN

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
    # TODO: Lấy dữ liệu từ ArcGIS, chạy DBSCAN và trả về kết quả
    # Tạm thời trả về data mẫu
    return {
        "status": "success",
        "params_received": {"lat": lat, "lng": lng, "radius_km": radius_km},
        "message": "API phân cụm đã sẵn sàng để code logic"
    }