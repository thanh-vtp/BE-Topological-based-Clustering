# 📊 PHÂN TÍCH SO SÁNH: test_centroid_response.json vs dbscan_results.json

## 📅 Date: June 13, 2026

---

## 1️⃣ SỰ KHÁC BIỆT CHÍNH GIỮA 2 FILE JSON

### 🔢 **Số lượng dữ liệu**

| File                          | Total Records | N_Clusters | N_Noise |
| ----------------------------- | ------------- | ---------- | ------- |
| `test_centroid_response.json` | **19**        | **3**      | N/A     |
| `dbscan_results.json`         | **66**        | **7**      | **19**  |

**→ Khác biệt:** `dbscan_results.json` có **nhiều dữ liệu hơn** (66 vs 19
records) và **chi tiết metrics hơn**.

---

### 📋 **Cấu trúc clustering_info**

#### test_centroid_response.json:

```json
"clustering_info": {
  "algorithm": "DBSCAN",
  "eps": 0.004181991286425576
}
```

**→ Chỉ có:** algorithm và eps

---

#### dbscan_results.json:

```json
"clustering_info": {
  "algorithm": "DBSCAN",
  "n_clusters": 7,
  "n_noise": 19,
  "n_core_points": 47,
  "noise_ratio": 0.2879,
  "silhouette_score": 0.9289731925444688
}
```

**→ Có thêm:**

- ✅ `n_clusters`: Số cụm
- ✅ `n_noise`: Số điểm nhiễu
- ✅ `n_core_points`: Số core points
- ✅ `noise_ratio`: Tỷ lệ nhiễu (28.79%)
- ✅ `silhouette_score`: Đánh giá chất lượng clustering (0.93 - rất tốt!)
- ❌ Không có `eps` (có thể là vì không cần thiết cho frontend)

**→ dbscan_results.json có metrics ĐÁNH GIÁ CHẤT LƯỢNG clustering tốt hơn!**

---

### 🎯 **Cluster 0 - So sánh chi tiết**

#### test_centroid_response.json - Cluster 0:

```json
{
  "cluster_id": 0,
  "incident_count": 14,
  "centroid": {
    "lat": 12.284574449999996,
    "lng": 109.17903612142857
  },
  "display_radius_m": 65.79,
  "impact_radius_m": 418.21,   ← QUAN TRỌNG!
  "avg_radius_m": 111.34,
  "density": 1029.62,
  "severity": "high",
  "cluster_type": "dispersed"    ← dispersed!
}
```

**Đặc điểm:**

- ✅ 14 incidents
- ⚠️ `impact_radius_m`: **418m** (rất lớn!)
- ⚠️ `cluster_type`: **dispersed** (cluster kéo dài, không tập trung)
- ⚠️ Có 2 điểm xa (OBJECTID 43, 44) cách nhóm chính ~418m

**→ Đây là cluster có "DBSCAN chain effect" mà context_8.md đã nhắc:**

```text
12 điểm gần nhau
↓ (chain)
2 điểm xa 418m
```

---

#### dbscan_results.json - Cluster 0:

```json
{
  "cluster_id": 0,
  "incident_count": 18,
  "centroid": {
    "lat": 12.284367516666665,
    "lng": 109.17848155000001
  },
  "display_radius_m": 50.0,      ← Min threshold!
  "impact_radius_m": 100.0,      ← Min threshold!
  "avg_radius_m": 2.31,          ← Rất nhỏ!
  "density": 2291.83,            ← Mật độ cao hơn!
  "severity": "high",
  "cluster_type": "compact"       ← compact!
}
```

**Đặc điểm:**

- ✅ 18 incidents (nhiều hơn 4)
- ✅ `avg_radius_m`: **2.31m** (cực kỳ nhỏ - tất cả điểm ở cùng 1 vị trí!)
- ✅ `display_radius_m`: **50m** (hit minimum threshold)
- ✅ `impact_radius_m`: **100m** (hit minimum threshold)
- ✅ `density`: **2291.83** incidents/km² (gấp đôi cluster cũ!)
- ✅ `cluster_type`: **compact** (tập trung)

**→ Cluster này KHÔNG có "chain effect", tất cả điểm gần nhau!**

---

### 🔍 **Tại sao khác nhau?**

#### Lý do 1: **eps khác nhau**

| File           | eps                 | Kết quả                         |
| -------------- | ------------------- | ------------------------------- |
| test_centroid  | **0.00418** (~418m) | Gom 14 incidents (có 2 điểm xa) |
| dbscan_results | **0.00002** (~2m)   | Gom 18 incidents (chỉ điểm gần) |

**→ `dbscan_results.json` dùng eps RẤT NHỎ (~2m)** nên chỉ gom các incident
**gần sát nhau**.

**→ `test_centroid_response.json` dùng eps LỚN (~418m)** nên gom cả incident xa
→ tạo "chain effect".

---

#### Lý do 2: **Dữ liệu khác nhau**

- `test_centroid`: 19 records (có thể là subset hoặc test data)
- `dbscan_results`: 66 records (production data)

**→ Khi có nhiều dữ liệu hơn, DBSCAN tạo nhiều cluster hơn (7 vs 3).**

---

#### Lý do 3: **Auto-tune eps khác nhau**

**test_centroid_response.json** (có thể dùng):

```python
eps = auto_tune_eps(df, min_samples=2, percentile=70.0)
# Kết quả: eps = 0.00418 (~418m)
```

**dbscan_results.json** (có thể dùng):

```python
eps = auto_tune_eps(df, min_samples=2, percentile=70.0)
eps = min(eps, 0.005)  # Giới hạn max
# Kết quả: eps = 0.00002 (~2m)
```

**→ `dbscan_results.json` có logic giới hạn eps tối đa!**

---

### 🆕 **Trường mới trong dbscan_results.json**

#### ✅ Có trường `data` array:

```json
"data": [
  {
    "OBJECTID": 5,
    "longitude": 109.1784719,
    "latitude": 12.284359300000002,
    "GlobalID": "...",
    "incident_uuid": "...",
    "incident_type": "crash",
    "severity": "low",
    "status": "fake",
    "Cluster_ID": 0,           ← Cluster ID
    "Is_Core_Point": true      ← Core point indicator
  },
  ...
]
```

**→ Chi tiết TỪNG INCIDENT với:**

- ✅ `Cluster_ID`: Thuộc cluster nào (-1 = noise)
- ✅ `Is_Core_Point`: Có phải core point không
- ✅ Metadata đầy đủ (incident_type, severity, status, etc.)

**→ `test_centroid_response.json` KHÔNG có trường này!**

---

### 📊 **Cluster quality comparison**

#### test_centroid_response.json - Cluster 0:

```text
Type: dispersed
Radius: 65.79m (display) / 418.21m (impact)
Polygon: 9 vertices (chain shape)

Vấn đề:
⚠️ 2 điểm xa → polygon kéo dài 418m
⚠️ Không phù hợp route avoidance (context_8.md)
```

---

#### dbscan_results.json - Cluster 0:

```text
Type: compact
Radius: 50m (display) / 100m (impact)
Polygon: 5 vertices (compact shape)

Ưu điểm:
✅ Tất cả điểm sát nhau
✅ Phù hợp route avoidance
✅ Theo best practice (context_8.md)
```

---

## 2️⃣ PHÂN TÍCH CÁC HÀM TRONG dbscan_clustering.py

### 📂 **Cấu trúc file**

```text
dbscan_clustering.py
│
├── 1. dbscan_clustering()           ← Core clustering
├── 2. auto_tune_eps()                ← Tự động tìm eps
├── 3. get_clustering_metrics()       ← Tính metrics
├── 4. print_clustering_summary()     ← In kết quả
├── 5. create_cluster_polygons()      ← Tạo polygon & metrics
│   ├── haversine_distance()          ← Tính khoảng cách
│   ├── calculate_severity()          ← Tính severity
│   └── calculate_cluster_type()      ← Xác định cluster type
```

---

## 3️⃣ CHI TIẾT TỪNG HÀM

### 🔵 **1. dbscan_clustering()**

**Mục đích:** Thực hiện DBSCAN clustering trên DataFrame

**Input:**

```python
df: pd.DataFrame         # DataFrame với longitude, latitude
eps: float = 0.3         # Bán kính epsilon
min_samples: int = 10    # Số điểm tối thiểu
normalize: bool = False  # Có chuẩn hóa không
```

**Output:**

```python
pd.DataFrame với:
- Cluster_ID: int (-1 = noise)
- Is_Core_Point: bool
```

**Flow:**

```text
1. Lọc dữ liệu thiếu tọa độ
2. Extract X = [longitude, latitude]
3. (Optional) StandardScaler chuẩn hóa
4. Gọi sklearn.cluster.DBSCAN
5. Gán Cluster_ID và Is_Core_Point vào DataFrame
6. Return DataFrame
```

**Ví dụ:**

```python
df_clustered = dbscan_clustering(
    df_raw, 
    eps=0.00002,      # ~2m
    min_samples=2
)
```

---

### 🔵 **2. auto_tune_eps()**

**Mục đích:** Tự động tìm eps tối ưu dựa trên k-distance graph

**Input:**

```python
df: pd.DataFrame
min_samples: int = 10     # k-nearest neighbor
percentile: float = 90.0  # Percentile để chọn eps
```

**Output:**

```python
eps: float  # Eps tối ưu
```

**Thuật toán:**

```text
1. Tính ma trận khoảng cách giữa TẤT CẢ các điểm
2. Với mỗi điểm:
   - Sắp xếp khoảng cách
   - Lấy k-th distance (k = min_samples)
3. Lấy percentile của tất cả k-distances
4. Return eps
```

**Ví dụ:**

```python
eps = auto_tune_eps(df, min_samples=2, percentile=70.0)
# Kết quả: eps = 0.00002 (nếu dữ liệu gần nhau)
# hoặc eps = 0.00418 (nếu có điểm xa)
```

**⚠️ Lưu ý:**

- **Percentile 70%** (không phải 90%) theo best practice
- **Max eps = 0.005** (~500m) để tránh cluster quá lớn

---

### 🔵 **3. get_clustering_metrics()**

**Mục đích:** Tính toán metrics đánh giá chất lượng clustering

**Input:**

```python
df: pd.DataFrame          # DataFrame sau khi clustering
y_true: np.ndarray = None # Ground truth (nếu có)
```

**Output:**

```python
{
  "n_clusters": int,
  "n_noise": int,
  "noise_ratio": float,
  "n_core_points": int,
  "core_ratio": float,
  "silhouette_score": float,      ← Quan trọng!
  "adjusted_rand_index": float    ← Nếu có y_true
}
```

**Metrics:**

#### 1. **n_clusters**: Số cụm (không tính noise)

```python
n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
```

#### 2. **n_noise**: Số điểm nhiễu

```python
n_noise = list(labels).count(-1)
```

#### 3. **noise_ratio**: Tỷ lệ nhiễu

```python
noise_ratio = n_noise / len(labels)
```

#### 4. **silhouette_score**: Đánh giá chất lượng clustering

```text
Giá trị: -1 đến 1
- Gần 1: Cluster rất tốt
- Gần 0: Cluster overlap
- Âm: Cluster sai
```

**Ví dụ:**

```json
"silhouette_score": 0.9290  ← Rất tốt!
```

#### 5. **adjusted_rand_index**: So sánh với ground truth

```text
Chỉ tính nếu có y_true
Giá trị: 0 đến 1
```

---

### 🔵 **4. print_clustering_summary()**

**Mục đích:** In ra console để debug

**Input:**

```python
df: pd.DataFrame
metrics: dict
```

**Output:**

```text
======================================================================
DBSCAN CLUSTERING SUMMARY
======================================================================
Số cụm: 7
Số điểm nhiễu: 19
Tỷ lệ nhiễu: 28.79%
Số core points: 47
Tỷ lệ core points: 71.21%
Silhouette Score: 0.9290

Phân bố điểm theo cụm:
  Cluster 0: 18 điểm
  Cluster 1: 10 điểm
  ...
  Noise (ID=-1): 19 điểm
======================================================================
```

---

### 🔵 **5. create_cluster_polygons()** ⭐ QUAN TRỌNG NHẤT!

**Mục đích:** Tạo polygon (Convex Hull) cho mỗi cluster + tính metrics

**Input:**

```python
df: pd.DataFrame  # DataFrame sau clustering
```

**Output:**

```python
List[Dict] với mỗi cluster:
{
  "cluster_id": int,
  "incident_count": int,
  "incident_object_ids": List[int],
  "centroid": {"lat": float, "lng": float},
  "display_radius_m": float,
  "impact_radius_m": float,
  "avg_radius_m": float,
  "density": float,
  "severity": str,
  "cluster_type": str,
  "bbox": dict,
  "polygon": List[List[float]],
  "geometry": dict
}
```

**Flow:**

```text
1. Với mỗi cluster (bỏ qua noise):
   
   2. Tính centroid (trung tâm)
   
   3. Tính khoảng cách từ centroid đến tất cả điểm
      → haversine_distance()
   
   4. Tính 3 loại radius:
      - display_radius_m: percentile 80% hoặc avg × 1.5 (min 50m)
      - impact_radius_m: max distance (min 100m)
      - avg_radius_m: average distance
   
   5. Tính density (incidents/km²)
      → Dùng display_radius_m với min 50m threshold
   
   6. Tính severity (high/medium/low)
      → calculate_severity()
      → Ưu tiên incident_count > density
   
   7. Tính bounding box
   
   8. Tính cluster_type (compact/linear/dispersed)
      → calculate_cluster_type()
   
   9. Tạo Convex Hull polygon
      → Sắp xếp counter-clockwise từ centroid
      → Dùng atan2 để tính góc
   
   10. Return cluster info
```

---

### 🔵 **5.1. haversine_distance()**

**Mục đích:** Tính khoảng cách Haversine giữa 2 điểm (mét)

**Input:**

```python
lon1, lat1, lon2, lat2: float  # Kinh độ, vĩ độ
```

**Output:**

```python
distance: float  # Khoảng cách (mét)
```

**Công thức:**

```text
R = 6,371,000m (Bán kính Trái Đất)

a = sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)
c = 2 × atan2(√a, √(1-a))
distance = R × c
```

**Ví dụ:**

```python
distance = haversine_distance(
    109.178467, 12.284416,  # Point 1
    109.178513, 12.284392   # Point 2
)
# Kết quả: ~5.5m
```

---

### 🔵 **5.2. calculate_severity()**

**Mục đích:** Tính severity của cluster (high/medium/low)

**Input:**

```python
incident_count: int   # Số incidents
density: float        # Mật độ
radius_m: float       # Bán kính
```

**Logic:**

```text
Ưu tiên incident_count (nghiệp vụ giao thông):

1. incident_count >= 10 → "high"
2. incident_count >= 5  → "medium"
3. incident_count < 5:
   - Nếu count >= 3 AND density >= 20 AND radius < 100m
     → "medium"
   - Ngược lại → "low"
```

**Output:**

```python
severity: str  # "high", "medium", "low"
```

**Ví dụ:**

```python
calculate_severity(18, 2291.83, 50.0)  # → "high"
calculate_severity(4, 509.30, 50.0)    # → "low"
calculate_severity(5, 636.62, 50.0)    # → "medium"
```

---

### 🔵 **5.3. calculate_cluster_type()**

**Mục đích:** Xác định hình dạng cluster

**Input:**

```python
cluster_points: np.ndarray  # Array các điểm
bbox: dict                  # Bounding box
```

**Logic:**

```text
1. Tính aspect ratio của bbox:
   aspect_ratio = max(width, height) / min(width, height)

2. Phân loại:
   - aspect_ratio > 3.0  → "linear" (dọc theo đường)
   - aspect_ratio < 2.0  → "compact" (hình tròn/vuông)
   - 2.0 <= ratio <= 3.0 → "dispersed" (trung gian)
```

**Output:**

```python
cluster_type: str  # "compact", "linear", "dispersed"
```

**Ví dụ:**

```text
Cluster với bbox: width=0.0001, height=0.0001
→ aspect_ratio = 1.0
→ "compact"

Cluster với bbox: width=0.0001, height=0.0004
→ aspect_ratio = 4.0
→ "linear"
```

---

## 4️⃣ LUỒNG HOẠT ĐỘNG (WORKFLOW)

### 🎯 **Flow trong test_dbscan_visualization.py**

```text
START
│
├─ 1. fetch_data_from_arcgis()
│    └─> df_raw (66 records)
│
├─ 2. auto_tune_eps()
│    ├─ Tính k-distance graph
│    ├─ Lấy percentile 70%
│    └─> eps = 0.00002
│
├─ 3. dbscan_clustering(df_raw, eps=0.00002, min_samples=2)
│    ├─ Gọi sklearn.DBSCAN
│    ├─ Gán Cluster_ID, Is_Core_Point
│    └─> df_clustered
│
├─ 4. get_clustering_metrics(df_clustered)
│    ├─ Tính n_clusters, n_noise, noise_ratio
│    ├─ Tính silhouette_score
│    └─> metrics
│
├─ 5. create_cluster_polygons(df_clustered)
│    ├─ Với mỗi cluster:
│    │   ├─ Tính centroid
│    │   ├─ Tính radius (display, impact, avg)
│    │   ├─ Tính density
│    │   ├─ Tính severity (calculate_severity)
│    │   ├─ Tính cluster_type (calculate_cluster_type)
│    │   ├─ Tạo Convex Hull polygon
│    │   └─ Return cluster info
│    └─> clusters (List[Dict])
│
├─ 6. plot_dbscan_clusters(df_clustered)
│    ├─ Vẽ scatter plot
│    ├─ Core points: đậm, lớn
│    ├─ Border points: nhạt, nhỏ
│    ├─ Noise: màu đen
│    └─> Save: dbscan_visualization.png
│
├─ 7. save_json_results(clusters, df_clustered, metrics)
│    ├─ Tạo response object
│    ├─ Chuyển DataFrame thành records
│    └─> Save: dbscan_results.json
│
END
```

---

### 🎯 **Flow trong main.py API**

```text
START (API Request)
│
├─ 1. GET /cluster
│
├─ 2. fetch_data_from_arcgis()
│    └─> df_raw
│
├─ 3. auto_tune_eps(df_raw)
│    └─> eps
│
├─ 4. dbscan_clustering(df_raw, eps, min_samples=2)
│    └─> df_clustered
│
├─ 5. create_cluster_polygons(df_clustered)
│    └─> clusters
│
├─ 6. Return JSON response
│    └─> {status, clusters, data}
│
END
```

---

## 5️⃣ KẾT LUẬN & BEST PRACTICES

### ✅ **dbscan_results.json tốt hơn vì:**

1. **Metrics chi tiết hơn:**
   - ✅ n_clusters, n_noise, noise_ratio
   - ✅ silhouette_score (0.93 = rất tốt!)

2. **Cluster chất lượng hơn:**
   - ✅ Compact (không dispersed)
   - ✅ Radius nhỏ (50m vs 418m)
   - ✅ Không có chain effect

3. **Data chi tiết hơn:**
   - ✅ Có trường `data` array với từng incident
   - ✅ Cluster_ID và Is_Core_Point

---

### 📋 **Khuyến nghị:**

#### 1. **Luôn dùng auto_tune_eps() với:**

```python
eps = auto_tune_eps(df, min_samples=2, percentile=70.0)
max_eps = 0.005  # ~500m
if eps > max_eps:
    eps = max_eps
```

#### 2. **Luôn tính metrics để đánh giá:**

```python
metrics = get_clustering_metrics(df_clustered)
if metrics['silhouette_score'] < 0.5:
    # Clustering quality kém, cần điều chỉnh eps
```

#### 3. **Luôn dùng display_radius_m cho visualization:**

```dart
drawCircle(cluster.displayRadiusM)  // ✅
```

#### 4. **Luôn buffer individual incidents cho routing:**

```dart
for (incident in incidents) {
    buffer(incident, 25m)  // ✅
}
```

#### 5. **KHÔNG dùng polygon hoặc impact_radius_m cho routing:**

```dart
// ❌ KHÔNG NÊN
setPolygonBarriers([cluster.geometry])
bufferGeodetic(centroid, cluster.impactRadiusM)
```

---

## 📚 **Tham khảo:**

- `context_6.md` - Circle visualization
- `context_7.md` - Display vs Impact radius
- **`context_8.md`** - Route avoidance best practices 🏆
- `PRODUCTION_GUIDE_v2.5.1.md` - Production implementation

---

**🎉 READY TO USE!**
