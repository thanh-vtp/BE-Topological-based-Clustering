# arcgis_service.py
import requests
import pandas as pd
import os
from dotenv import load_dotenv
from arcgis_models import parse_arcgis_response

load_dotenv()
ARCGIS_LAYER_URL = os.getenv("ARCGIS_LAYER_URL")
ARCGIS_TOKEN = os.getenv("ARCGIS_TOKEN")

def fetch_data_from_arcgis() -> pd.DataFrame:
    """
    Lấy dữ liệu từ ArcGIS Feature Service và chuyển đổi sang DataFrame
    
    Returns:
        pd.DataFrame: DataFrame chứa dữ liệu từ ArcGIS, hoặc DataFrame rỗng nếu có lỗi
    """
    if not ARCGIS_LAYER_URL:
        print("LỖI: Chưa cấu hình ARCGIS_LAYER_URL trong file .env")
        return pd.DataFrame()
        
    params = {
        "where": "status = 'active' OR status = 'fake'",
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": "4326",
        "token": ARCGIS_TOKEN,
        "f": "json"
    }
    
    try:
        response = requests.get(ARCGIS_LAYER_URL, params=params)
        response.raise_for_status()
        
        raw_data = response.json()
        
        # Parse bằng Pydantic model
        arcgis_response = parse_arcgis_response(raw_data)
        
        # Kiểm tra lỗi từ ArcGIS
        if arcgis_response.has_error():
            print(f"Lỗi từ ArcGIS: {arcgis_response.error.message}")
            return pd.DataFrame()
        
        # Kiểm tra nếu không có features
        if not arcgis_response.features:
            return pd.DataFrame()
        
        # Chuyển đổi sang DataFrame
        records = arcgis_response.to_dataframe_records()
        df = pd.DataFrame(records)
        
        return df
        
    except Exception as e:
        print(f"Lỗi khi kết nối ArcGIS: {e}")
        return pd.DataFrame()