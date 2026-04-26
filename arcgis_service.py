# arcgis_service.py
import requests
import pandas as pd
import os
import json
from dotenv import load_dotenv

load_dotenv()
ARCGIS_LAYER_URL = os.getenv("ARCGIS_LAYER_URL")
ARCGIS_TOKEN = os.getenv("ARCGIS_TOKEN")

def fetch_data_from_arcgis() -> pd.DataFrame:
    print("\n[1/2] Đang gọi API lấy dữ liệu từ ArcGIS...")
    
    if not ARCGIS_LAYER_URL:
        print("LỖI: Chưa cấu hình ARCGIS_LAYER_URL trong file .env")
        return pd.DataFrame()
        
    params = {
        "where": "1=1",
        "outFields": "OBJECTID",
        "returnGeometry": "true",
        "outSR": "4326",
        "token": ARCGIS_TOKEN,
        "f": "json"
    }
    
    try:
        response = requests.get(ARCGIS_LAYER_URL, params=params)
        response.raise_for_status() 
        
        # Lấy raw JSON
        data = response.json()
        
        # ---------------------------------------------------------
        # ==================== KHU VỰC DEBUG ======================
        # ---------------------------------------------------------
        print("\n" + "="*50)
        print("🛠️ DEBUG: RAW JSON TỪ ARCGIS 🛠️")
        
        # 1. Kiểm tra xem ArcGIS có báo lỗi gì không (ví dụ: Token expired, invalid URL...)
        if 'error' in data:
            print("❌ LỖI TỪ ARCGIS:")
            print(json.dumps(data['error'], indent=2, ensure_ascii=False))
            print("="*50 + "\n")
            return pd.DataFrame()
            
        # 2. Xem các Object keys chính trả về là gì
        print(f"📦 Các thành phần chính trong response: {list(data.keys())}")
        
        # 3. Xem chi tiết cấu trúc của 1 phần tử đầu tiên
        features = data.get('features',[])
        print(f"📊 Tổng số features kéo về được: {len(features)}")
        
        if len(features) > 0:
            print("🔍 Cấu trúc của BẢN GHI ĐẦU TIÊN:")
            # json.dumps giúp in JSON ra màn hình đẹp, thụt lề dễ nhìn
            print(json.dumps(features[0], indent=4, ensure_ascii=False))
        else:
            print("⚠️ Cảnh báo: Mảng 'features' rỗng[]!")
            # In thử toàn bộ xem nó trả về cái gì nếu không có features
            print(json.dumps(data, indent=2, ensure_ascii=False)[:500])
            
        print("="*50 + "\n")
        # ---------------------------------------------------------
        
        if not features:
            return pd.DataFrame()
            
        # Code Parse dữ liệu (Tạm giữ nguyên)
        records =[]
        for feature in features:
            attr = feature.get('attributes', {})
            geom = feature.get('geometry', {})
            
            if 'x' in geom and 'y' in geom:
                attr['longitude'] = geom['x']
                attr['latitude'] = geom['y']
            # Đề phòng trường hợp tọa độ nằm luôn trong attributes
            elif 'longitude' in attr and 'latitude' in attr:
                pass # Đã có sẵn, không cần làm gì
                
            records.append(attr)
            
        df = pd.DataFrame(records)
        return df
        
    except Exception as e:
        print(f"❌ Lỗi hệ thống khi kết nối: {e}")
        return pd.DataFrame()