# 🎯 API v2.1 Improvements - Centroid & Radius

## 📝 Tóm tắt

Dựa trên phân tích trong `markdown/context_2.md`, API đã được cải tiến để thêm **centroid** và **radius_m** cho mỗi cluster.

## ❌ Vấn đề trước đây

### 1. Thiếu Centroid (Trung tâm)
- Không có điểm trung tâm của cluster
- Flutter phải tự tính mean của polygon points
- Khó zoom chính xác vào hotspot
- Không có điểm anchor để hiển thị badge

### 2. Thiếu Radius (Bán kính)
- Không biết "độ lớn" của cluster
- Không thể vẽ Circle hotspot (chỉ có Convex Hull Polygon)
- Khó đánh giá mức độ nguy hiểm của vùng

### 3. Polygon Convex Hull không tối ưu cho giao thông
- Convex Hull tạo polygon rất lớn với nhiều khoảng trống
- Ví dụ: Cluster 0 có 17 incidents với radius ~2.8km
- Polygon bao phủ toàn bộ nhưng chỉ có sự cố ở một số điểm
- Không phản ánh chính xác "điểm nóng giao thông"

## ✅ Giải pháp

### 1. Thêm Centroid

```json
{
  "cluster_id": 0,
  "centroid": {
    "lat": 12.282025,
    "lng": 109.183075
  }
}
```

**Tính toán:**
```python
centroid_lng = cluster_points[:, 0].mean()
centroid_lat = cluster_points[:, 1].mean()
```

**Use cases:**
- ✅ Zoom vào trung tâm hotspot
- ✅ Hiển thị badge số sự cố tại trung tâm
- ✅ Anchor point cho Circle visualization
- ✅ Tính route tránh hotspot

### 2. Thêm Radius (mét)

```json
{
  "cluster_id": 0,
  "radius_m": 2777.36
}
```

**Tính toán:**
- Sử dụng Haversine distance (chính xác trên Trái Đất hình cầu)
- Radius = khoảng cách xa nhất từ centroid đến các điểm trong cluster

```python
def haversine_distance(lon1, lat1, lon2, lat2):
    R = 6371000  # Bán kính Trái Đất (mét)
    # ... công thức Haversine
    return distance_in_meters

max_distance = max(
    haversine_distance(centroid_lng, centroid_lat, point[0], point[1])
    for point in cluster_points
)
```

**Use cases:**
- ✅ Vẽ Circle hotspot thay vì Convex Hull Polygon
- ✅ Đánh giá mức độ nguy hiểm (radius lớn = vùng rộng)
- ✅ Tạo buffer zone cho route planning
- ✅ Filter high-risk clusters

### 3. Giữ lại Polygon (Backward Compatible)

```json
{
  "cluster_id": 0,
  "polygon": [...],
  "geometry": {
    "rings": [[...]],
    "spatialReference": {"wkid": 4326}
  }
}
```

**Lý do:**
- Tương thích ngược với Flutter code hiện tại
- Vẫn có thể dùng Polygon nếu muốn vùng chính xác
- Linh hoạt trong visualization

## 📊 Kết quả Test

### Cluster 0 (17 incidents)
```
Centroid: lat=12.282025, lng=109.183075
Radius: 2777.36 meters (~2.8 km)
Polygon: 9 points (Convex Hull)
```

### Cluster 1 (2 incidents)
```
Centroid: lat=11.992745, lng=109.127934
Radius: 2.83 meters (rất nhỏ, 2 điểm gần nhau)
```

## 🎨 Flutter Implementation

### Option 1: Circle Hotspot (Khuyến nghị cho giao thông)

```dart
void drawCircleHotspots(List<ClusterPolygon> clusters) {
  for (final cluster in clusters) {
    final centerPoint = ArcGISPoint(
      x: cluster.centerLng,
      y: cluster.centerLat,
      spatialReference: SpatialReference(wkid: 4326),
    );
    
    // Tạo circle từ centroid + radius_m
    final circle = GeometryEngine.bufferGeodetic(
      geometry: centerPoint,
      distance: cluster.radiusM,
      distanceUnit: LinearUnit.meters,
    );
    
    // Vẽ với màu theo số incidents
    final color = cluster.incidentCount > 10
        ? Colors.red.withOpacity(0.5)
        : Colors.orange.withOpacity(0.3);
    
    final symbol = SimpleFillSymbol(
      color: color,
      outline: SimpleLineSymbol(color: Colors.red, width: 2),
    );
    
    graphicsOverlay.graphics.add(
      Graphic(geometry: circle, symbol: symbol)
    );
  }
}
```

**Lợi ích Circle:**
- ✅ Trực quan hơn cho hotspot giao thông
- ✅ Rõ ràng phạm vi ảnh hưởng (radius)
- ✅ Không có khoảng trống như Convex Hull
- ✅ Giống ArcGIS Hotspot Analysis

### Option 2: Zoom to Centroid

```dart
void zoomToCluster(ClusterPolygon cluster) {
  final centerPoint = ArcGISPoint(
    x: cluster.centerLng,
    y: cluster.centerLat,
    spatialReference: SpatialReference(wkid: 4326),
  );
  
  // Scale dựa trên radius
  final scale = cluster.radiusM * 10;
  
  mapViewController.setViewpoint(
    Viewpoint.withCenterAndScale(
      center: centerPoint,
      scale: scale,
    ),
  );
}
```

### Option 3: Badge at Centroid

```dart
void addClusterBadges(List<ClusterPolygon> clusters) {
  for (final cluster in clusters) {
    final centerPoint = ArcGISPoint(
      x: cluster.centerLng,
      y: cluster.centerLat,
      spatialReference: SpatialReference(wkid: 4326),
    );
    
    final textSymbol = TextSymbol(
      text: cluster.incidentCount.toString(),
      color: Colors.white,
      size: 16,
    );
    
    graphicsOverlay.graphics.add(
      Graphic(geometry: centerPoint, symbol: textSymbol)
    );
  }
}
```

### Option 4: Route Barrier (Avoid Hotspot)

```dart
// Tạo barrier từ centroid + radius
final barriers = clusters.map((cluster) {
  final center = ArcGISPoint(
    x: cluster.centerLng,
    y: cluster.centerLat,
    spatialReference: SpatialReference(wkid: 4326),
  );
  
  return GeometryEngine.bufferGeodetic(
    geometry: center,
    distance: cluster.radiusM * 1.2, // Thêm 20% an toàn
    distanceUnit: LinearUnit.meters,
  );
}).toList();

routeParams.setPolygonBarriers(barriers);
```

## 📁 Files Modified

### 1. `dbscan_clustering.py`
- ✅ Thêm hàm `haversine_distance()` tính khoảng cách Haversine
- ✅ Cập nhật `create_cluster_polygons()` để tính centroid và radius_m
- ✅ Return thêm fields `centroid` và `radius_m`

### 2. `API_RESPONSE_GUIDE.md`
- ✅ Document centroid format
- ✅ Document radius_m format và ý nghĩa
- ✅ Thêm Flutter code examples cho Circle hotspot
- ✅ Thêm use cases: zoom, badge, route barrier
- ✅ Cập nhật Model class với centroid và radiusM

### 3. `test_centroid.py` (MỚI)
- ✅ Test script để verify centroid và radius_m
- ✅ Xuất JSON response sample
- ✅ Lưu output vào `output/test_centroid_response.json`

## 🔄 API Version

**Current: v2.1.0**
- v2.0.0: DBSCAN + Polygon
- v2.1.0: DBSCAN + Polygon + **Centroid + Radius**

## 📋 Checklist

### Backend ✅
- [x] Tính centroid (mean của cluster points)
- [x] Tính radius_m (Haversine distance)
- [x] Thêm vào response JSON
- [x] Test với data thật từ ArcGIS
- [x] Document trong API_RESPONSE_GUIDE.md

### Flutter (TODO)
- [ ] Parse centroid từ JSON
- [ ] Parse radius_m từ JSON
- [ ] Implement Circle hotspot visualization
- [ ] Implement zoom to centroid
- [ ] Implement badge at centroid
- [ ] Implement route barrier với centroid + radius

## 🚀 Next Steps

### 1. Cải thiện eps (Quan trọng!)
Như đã phân tích trong `context_2.md`, eps hiện tại (~0.061 ≈ 6.6km) quá lớn.

**Giải pháp:**
- Option A: Giảm percentile (từ 90% → 70-80%)
- Option B: Convert sang projected CRS (mét) trước khi clustering
- Option C: Dùng eps cố định phù hợp (ví dụ: 0.005 ≈ 500m)

```python
# Option A: Giảm percentile
eps = auto_tune_eps(df_raw, min_samples=2, percentile=75.0)

# Option C: Eps cố định
eps = 0.005  # ~500 meters
```

### 2. UI/UX Improvements
- Circle hotspot màu theo mức độ nguy hiểm (radius + incident_count)
- Animation khi zoom vào cluster
- Tap cluster badge → zoom + show incidents
- Filter high-risk clusters (incidentCount > 10 hoặc radiusM > 1000)

### 3. Performance
- Cache cluster response
- Update khi có incident mới
- Incremental clustering

## 📚 References

- `markdown/context_2.md` - Phân tích chi tiết vấn đề
- `API_RESPONSE_GUIDE.md` - Hướng dẫn sử dụng API
- `output/test_centroid_response.json` - Sample response
- Haversine formula: https://en.wikipedia.org/wiki/Haversine_formula
