# 📚 API Response Guide - DBSCAN Clustering với Polygon

## 🎯 Mục đích

API trả về **polygon geometry** cho mỗi cluster để Flutter app có thể:
- Vẽ trực tiếp polygon lên map (không cần tự tính)
- Hiển thị hotspot/vùng nóng của incidents
- Tương thích với ArcGIS Flutter SDK

## 📊 Response Format

### Cấu trúc JSON

```json
{
  "status": "success",
  "message": "Phân cụm thành công",
  "total_records": 19,
  "clustering_info": {
    "algorithm": "DBSCAN",
    "n_clusters": 2,
    "n_noise": 0,
    "n_core_points": 19,
    "eps": 0.06088979477527975
  },
  "clusters": [
    {
      "cluster_id": 0,
      "incident_count": 14,
      "centroid": {
        "lat": 12.2846,
        "lng": 109.1790
      },
      "radius_m": 418.21,
      "density": 25.48,
      "severity": "high",
      "bbox": {
        "xmin": 109.1785,
        "ymin": 12.2843,
        "xmax": 109.1827,
        "ymax": 12.2858
      },
      "polygon": [
        [109.1785, 12.2843],
        [109.1827, 12.2858],
        [109.1821, 12.2858],
        [109.1785, 12.2844],
        [109.1785, 12.2843]
      ],
      "geometry": {
        "rings": [
          [
            [109.1785, 12.2843],
            [109.1827, 12.2858],
            [109.1821, 12.2858],
            [109.1785, 12.2844],
            [109.1785, 12.2843]
          ]
        ],
        "spatialReference": {
          "wkid": 4326
        }
      }
    },
    {
      "cluster_id": 1,
      "incident_count": 2,
      "centroid": {
        "lat": 11.9927,
        "lng": 109.1279
      },
      "radius_m": 2.83,
      "density": 79764.74,
      "severity": "high",
      "bbox": {
        "xmin": 109.1279,
        "ymin": 11.9927,
        "xmax": 109.1279,
        "ymax": 11.9928
      },
      "polygon": [...],
      "geometry": {...}
    }
  ],
  "data": [
    {
      "OBJECTID": 1,
      "longitude": 109.183586600387,
      "latitude": 12.2259176998212,
      "Cluster_ID": 0,
      "Is_Core_Point": 1
    }
  ]
}
```

## 🔑 Fields Explanation

### Top Level

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | Trạng thái API ("success" hoặc "error") |
| `message` | string | Thông báo chi tiết |
| `total_records` | int | Tổng số incidents |
| `clustering_info` | object | Thông tin về clustering |
| `clusters` | array | **Danh sách polygon cho mỗi cluster** |
| `data` | array | Danh sách incidents chi tiết |

### Clustering Info

| Field | Type | Description |
|-------|------|-------------|
| `algorithm` | string | Thuật toán sử dụng ("DBSCAN") |
| `n_clusters` | int | Số cụm tìm được |
| `n_noise` | int | Số điểm noise (không thuộc cụm nào) |
| `n_core_points` | int | Số core points |
| `eps` | float | Bán kính eps đã sử dụng |

### Clusters Array (MỚI - QUAN TRỌNG)

Mỗi cluster object chứa:

| Field | Type | Description |
|-------|------|-------------|
| `cluster_id` | int | ID của cluster |
| `incident_count` | int | Số incidents trong cluster |
| `centroid` | object | **Trung tâm cluster (lat, lng)** |
| `radius_m` | float | **Bán kính cluster (mét)** |
| `density` | float | **Mật độ (incidents/km²)** |
| `severity` | string | **Mức độ nghiêm trọng (high/medium/low)** |
| `bbox` | object | **Bounding box (xmin, ymin, xmax, ymax)** |
| `polygon` | array | **Tọa độ polygon (Convex Hull)** |
| `geometry` | object | **Geometry format ArcGIS** |

#### Density Format

```json
"density": 25.48
```

**Ý nghĩa:**
- Mật độ sự cố: incidents/km²
- Tính = `incident_count / area` (area = π × radius_m²)
- Dùng để phân biệt hotspot thực sự vs cluster rải rác

**Use case trong UI:**
```dart
Color getColorBySeverity(String severity) {
  switch (severity) {
    case 'high':
      return Colors.red.withOpacity(0.5);
    case 'medium':
      return Colors.orange.withOpacity(0.4);
    case 'low':
      return Colors.yellow.withOpacity(0.3);
    default:
      return Colors.grey.withOpacity(0.2);
  }
}
```

#### Severity Format

```json
"severity": "high"
```

**Các giá trị:**
- `"high"`: Nhiều sự cố (≥15) HOẶC mật độ cao (≥10/km²) HOẶC bán kính lớn (≥2000m)
- `"medium"`: Trung bình (≥5 incidents HOẶC ≥3/km² HOẶC ≥500m)
- `"low"`: Ít sự cố

**Use case:** Backend đã tính sẵn, Flutter chỉ render theo màu

#### BBox Format

```json
"bbox": {
  "xmin": 109.1785,
  "ymin": 12.2843,
  "xmax": 109.1827,
  "ymax": 12.2858
}
```

**Ý nghĩa:**
- Bounding box của cluster
- Dùng để zoom chính xác với `setViewpointGeometry()`

**Use case:**
```dart
void zoomToClusterBBox(ClusterPolygon cluster) {
  final bbox = cluster.bbox;
  final envelope = Envelope(
    xMin: bbox['xmin']!,
    yMin: bbox['ymin']!,
    xMax: bbox['xmax']!,
    yMax: bbox['ymax']!,
    spatialReference: SpatialReference(wkid: 4326),
  );
  
  mapViewController.setViewpointGeometry(
    envelope,
    padding: 50,
  );
}
```

#### Centroid Format

```json
"centroid": {
  "lat": 12.2790,
  "lng": 109.1910
}
```

**Ý nghĩa:**
- Trung tâm của cluster (mean của tất cả điểm)
- Dùng để zoom vào hotspot
- Hiển thị badge số sự cố
- Tính route tránh hotspot

#### Radius Format

```json
"radius_m": 2847.3
```

**Ý nghĩa:**
- Bán kính cluster tính bằng mét
- Khoảng cách xa nhất từ centroid đến các điểm trong cluster
- Dùng để vẽ Circle hotspot thay vì Polygon (trực quan hơn cho giao thông)

#### Polygon Format

```json
"polygon": [
  [lng1, lat1],  // Điểm 1
  [lng2, lat2],  // Điểm 2
  [lng3, lat3],  // Điểm 3
  ...
  [lng1, lat1]   // Đóng polygon (= điểm đầu)
]
```

#### Geometry Format (ArcGIS Compatible)

```json
"geometry": {
  "rings": [
    [
      [lng1, lat1],
      [lng2, lat2],
      ...
    ]
  ],
  "spatialReference": {
    "wkid": 4326  // WGS84
  }
}
```

## 🎨 Flutter Implementation

### Model Class

```dart
class ClusterPolygon {
  final int clusterId;
  final int incidentCount;
  final Map<String, double> centroid;
  final double radiusM;
  final double density;
  final String severity;
  final Map<String, double> bbox;
  final List<List<double>> polygon;
  final Map<String, dynamic> geometry;

  ClusterPolygon({
    required this.clusterId,
    required this.incidentCount,
    required this.centroid,
    required this.radiusM,
    required this.density,
    required this.severity,
    required this.bbox,
    required this.polygon,
    required this.geometry,
  });

  factory ClusterPolygon.fromJson(Map<String, dynamic> json) {
    return ClusterPolygon(
      clusterId: json['cluster_id'],
      incidentCount: json['incident_count'],
      centroid: Map<String, double>.from(json['centroid']),
      radiusM: json['radius_m'].toDouble(),
      density: json['density'].toDouble(),
      severity: json['severity'],
      bbox: Map<String, double>.from(json['bbox']),
      polygon: List<List<double>>.from(
        json['polygon'].map((coord) => List<double>.from(coord))
      ),
      geometry: json['geometry'],
    );
  }
  
  // Getters tiện lợi
  double get centerLat => centroid['lat']!;
  double get centerLng => centroid['lng']!;
  
  // Helper methods
  bool get isHighRisk => severity == 'high';
  bool get isMediumRisk => severity == 'medium';
  bool get isLowRisk => severity == 'low';
}
```

### Parse Response

```dart
class ClusterResponse {
  final String status;
  final int totalRecords;
  final Map<String, dynamic> clusteringInfo;
  final List<ClusterPolygon> clusters;
  final List<Incident> data;

  ClusterResponse.fromJson(Map<String, dynamic> json)
      : status = json['status'],
        totalRecords = json['total_records'],
        clusteringInfo = json['clustering_info'],
        clusters = (json['clusters'] as List)
            .map((c) => ClusterPolygon.fromJson(c))
            .toList(),
        data = (json['data'] as List)
            .map((d) => Incident.fromJson(d))
            .toList();
}
```

### Vẽ Polygon lên ArcGIS Map

```dart
void drawClusterPolygons(List<ClusterPolygon> clusters) {
  final graphicsOverlay = GraphicsOverlay();
  
  for (final cluster in clusters) {
    // Tạo polygon từ geometry
    final polygonGeometry = Polygon.fromJson(
      jsonEncode(cluster.geometry)
    );
    
    // Tạo symbol
    final fillSymbol = SimpleFillSymbol(
      color: Colors.red.withOpacity(0.3),
      outline: SimpleLineSymbol(
        color: Colors.red,
        width: 2,
      ),
    );
    
    // Tạo graphic
    final graphic = Graphic(
      geometry: polygonGeometry,
      symbol: fillSymbol,
      attributes: {
        'cluster_id': cluster.clusterId,
        'incident_count': cluster.incidentCount,
      },
    );
    
    graphicsOverlay.graphics.add(graphic);
  }
  
  // Add overlay to map
  mapViewController.graphicsOverlays.add(graphicsOverlay);
}
```

### Hoặc dùng PolygonBuilder (Simple)

```dart
void drawClusterPolygonsSimple(List<ClusterPolygon> clusters) {
  final graphicsOverlay = GraphicsOverlay();
  
  for (final cluster in clusters) {
    // Tạo polygon builder
    final builder = PolygonBuilder(
      spatialReference: SpatialReference(wkid: 4326)
    );
    
    // Add points từ polygon coordinates
    for (final coord in cluster.polygon) {
      builder.addPoint(
        ArcGISPoint(
          x: coord[0], // longitude
          y: coord[1], // latitude
          spatialReference: SpatialReference(wkid: 4326),
        ),
      );
    }
    
    // Tạo polygon
    final polygon = builder.toGeometry();
    
    // Tạo symbol
    final symbol = SimpleFillSymbol(
      color: getColorForCluster(cluster.clusterId),
      outline: SimpleLineSymbol(
        color: Colors.black,
        width: 2,
      ),
    );
    
    // Tạo graphic
    final graphic = Graphic(
      geometry: polygon,
      symbol: symbol,
    );
    
    graphicsOverlay.graphics.add(graphic);
  }
  
  mapViewController.graphicsOverlays.add(graphicsOverlay);
}

Color getColorForCluster(int clusterId) {
  final colors = [
    Colors.red.withOpacity(0.3),
    Colors.blue.withOpacity(0.3),
    Colors.green.withOpacity(0.3),
    Colors.orange.withOpacity(0.3),
  ];
  return colors[clusterId % colors.length];
}
```

## 🎯 Use Cases

### 1. Zoom to Cluster Centroid

```dart
// Zoom vào trung tâm của cluster khi tap vào badge
void zoomToCluster(ClusterPolygon cluster) {
  final centerPoint = ArcGISPoint(
    x: cluster.centerLng,
    y: cluster.centerLat,
    spatialReference: SpatialReference(wkid: 4326),
  );
  
  // Zoom với viewpoint scale dựa trên radius
  final scale = cluster.radiusM * 10; // Điều chỉnh tùy UX
  
  mapViewController.setViewpoint(
    Viewpoint.withCenterAndScale(
      center: centerPoint,
      scale: scale,
    ),
  );
}
```

### 2. Display Badge at Centroid

```dart
// Hiển thị badge số sự cố tại trung tâm cluster
void addClusterBadges(List<ClusterPolygon> clusters) {
  final graphicsOverlay = GraphicsOverlay();
  
  for (final cluster in clusters) {
    final centerPoint = ArcGISPoint(
      x: cluster.centerLng,
      y: cluster.centerLat,
      spatialReference: SpatialReference(wkid: 4326),
    );
    
    // Text symbol
    final textSymbol = TextSymbol(
      text: cluster.incidentCount.toString(),
      color: Colors.white,
      size: 16,
      horizontalAlignment: HorizontalAlignment.center,
      verticalAlignment: VerticalAlignment.middle,
    );
    
    final graphic = Graphic(
      geometry: centerPoint,
      symbol: textSymbol,
      attributes: {'cluster_id': cluster.clusterId},
    );
    
    graphicsOverlay.graphics.add(graphic);
  }
  
  mapViewController.graphicsOverlays.add(graphicsOverlay);
}
```

### 3. Circle Hotspot (Thay vì Polygon)

```dart
// Vẽ Circle hotspot với màu theo severity
// Trực quan hơn cho bài toán giao thông
void drawCircleHotspots(List<ClusterPolygon> clusters) {
  final graphicsOverlay = GraphicsOverlay();
  
  for (final cluster in clusters) {
    // Tạo tâm circle
    final centerPoint = ArcGISPoint(
      x: cluster.centerLng,
      y: cluster.centerLat,
      spatialReference: SpatialReference(wkid: 4326),
    );
    
    // Tạo circle geometry từ centroid và radius_m
    final circleGeometry = GeometryEngine.bufferGeodetic(
      geometry: centerPoint,
      distance: cluster.radiusM,
      distanceUnit: LinearUnit.meters,
      maxDeviation: double.nan,
      curveType: GeodeticCurveType.geodesic,
    );
    
    // Màu theo severity (backend đã tính sẵn)
    final fillColor = getColorBySeverity(cluster.severity);
    
    // Symbol
    final fillSymbol = SimpleFillSymbol(
      color: fillColor,
      outline: SimpleLineSymbol(
        color: Colors.red,
        width: 2,
      ),
    );
    
    final graphic = Graphic(
      geometry: circleGeometry,
      symbol: fillSymbol,
      attributes: {
        'cluster_id': cluster.clusterId,
        'incident_count': cluster.incidentCount,
        'severity': cluster.severity,
        'density': cluster.density,
      },
    );
    
    graphicsOverlay.graphics.add(graphic);
  }
  
  mapViewController.graphicsOverlays.add(graphicsOverlay);
}

Color getColorBySeverity(String severity) {
  switch (severity) {
    case 'high':
      return Colors.red.withOpacity(0.5);
    case 'medium':
      return Colors.orange.withOpacity(0.4);
    case 'low':
      return Colors.yellow.withOpacity(0.3);
    default:
      return Colors.grey.withOpacity(0.2);
  }
}
```

### 4. Hotspot Visualization (Polygon)

```dart
// Vẽ các vùng nóng với màu theo số incidents
for (final cluster in clusters) {
  final color = cluster.incidentCount > 10
      ? Colors.red.withOpacity(0.5)
      : Colors.orange.withOpacity(0.3);
  
  // Draw polygon với color
}
```

### 5. Interactive Polygons

```dart
// Tap vào polygon để xem thông tin
mapViewController.onTap = (offset) async {
  final result = await mapViewController.identifyGraphicsOverlay(
    graphicsOverlay,
    screenPoint: offset,
    tolerance: 12,
  );
  
  if (result.graphics.isNotEmpty) {
    final clusterId = result.graphics.first.attributes['cluster_id'];
    final count = result.graphics.first.attributes['incident_count'];
    
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Cluster $clusterId'),
        content: Text('$count incidents in this area'),
      ),
    );
  }
};
```

### 6. Route Planning (Avoid Hotspot)

```dart
// Sử dụng centroid để tính route tránh hotspot
Future<void> calculateRouteAvoidingHotspots(
  ArcGISPoint start,
  ArcGISPoint end,
  List<ClusterPolygon> clusters,
) async {
  // Tạo polygon barriers từ clusters
  final barriers = clusters.map((cluster) {
    final centerPoint = ArcGISPoint(
      x: cluster.centerLng,
      y: cluster.centerLat,
      spatialReference: SpatialReference(wkid: 4326),
    );
    
    // Tạo buffer circle từ centroid + radius_m
    return GeometryEngine.bufferGeodetic(
      geometry: centerPoint,
      distance: cluster.radiusM * 1.2, // Thêm 20% an toàn
      distanceUnit: LinearUnit.meters,
    );
  }).toList();
  
  // Routing với barriers
  final routeTask = RouteTask.withUrl(routingServiceUrl);
  final routeParams = await routeTask.createDefaultParameters();
  
  routeParams.setStops([
    Stop(start),
    Stop(end),
  ]);
  
  routeParams.setPolygonBarriers(barriers);
  
  final routeResult = await routeTask.solveRoute(routeParams);
  
  // Display route
  if (routeResult.routes.isNotEmpty) {
    final route = routeResult.routes.first;
    final routeGraphic = Graphic(
      geometry: route.routeGeometry,
      symbol: SimpleLineSymbol(
        color: Colors.blue,
        width: 4,
      ),
    );
    
    graphicsOverlay.graphics.add(routeGraphic);
  }
}
```

### 7. Filter High-Risk Clusters

```dart
// Lọc các cluster có severity = high
List<ClusterPolygon> getHighRiskClusters(List<ClusterPolygon> clusters) {
  return clusters.where((cluster) => cluster.isHighRisk).toList();
}

// Hoặc filter theo density
List<ClusterPolygon> getHighDensityClusters(
  List<ClusterPolygon> clusters, {
  double minDensity = 20.0,
}) {
  return clusters.where((cluster) => cluster.density >= minDensity).toList();
}

// Hiển thị cảnh báo
void showHighRiskWarning(List<ClusterPolygon> highRiskClusters) {
  for (final cluster in highRiskClusters) {
    print('⚠️ High Risk Area:');
    print('   Cluster ${cluster.clusterId}');
    print('   ${cluster.incidentCount} incidents');
    print('   Density: ${cluster.density.toStringAsFixed(2)}/km²');
    print('   Radius: ${cluster.radiusM.toStringAsFixed(0)}m');
    print('   Center: ${cluster.centerLat}, ${cluster.centerLng}');
  }
}
```

### 8. Zoom sử dụng BBox (Nhanh và chính xác)

```dart
// Zoom vào cluster sử dụng bounding box
// Tự động tính padding phù hợp
void zoomToClusterBBox(ClusterPolygon cluster) {
  final bbox = cluster.bbox;
  
  final envelope = Envelope(
    xMin: bbox['xmin']!,
    yMin: bbox['ymin']!,
    xMax: bbox['xmax']!,
    yMax: bbox['ymax']!,
    spatialReference: SpatialReference(wkid: 4326),
  );
  
  // ArcGIS tự động zoom với padding
  mapViewController.setViewpointGeometry(
    envelope,
    padding: 50,
  );
}

// Tap vào cluster badge → zoom
void onClusterTap(ClusterPolygon cluster) {
  zoomToClusterBBox(cluster);
  
  // Show info
  showDialog(
    context: context,
    builder: (context) => AlertDialog(
      title: Text('Cluster ${cluster.clusterId}'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Incidents: ${cluster.incidentCount}'),
          Text('Density: ${cluster.density.toStringAsFixed(2)}/km²'),
          Text('Severity: ${cluster.severity}'),
          Text('Radius: ${cluster.radiusM.toStringAsFixed(0)}m'),
        ],
      ),
    ),
  );
}
```
```

## 🔧 Backend Algorithm

### Convex Hull

API sử dụng **Convex Hull** để tạo polygon:

```python
from scipy.spatial import ConvexHull

# Lấy tất cả điểm trong cluster
cluster_points = [[lng1, lat1], [lng2, lat2], ...]

# Tính Convex Hull
hull = ConvexHull(cluster_points)

# Lấy các điểm của hull
polygon_coords = cluster_points[hull.vertices]
```

**Lợi ích Convex Hull:**
- Bao quanh tất cả điểm trong cluster
- Hình dạng tự nhiên, không có góc lõm
- Diện tích nhỏ nhất có thể
- Hiệu quả tính toán

### Fallback: Bounding Box

Nếu cluster có < 3 điểm:

```python
# Tạo bounding box
min_lng, min_lat = points.min()
max_lng, max_lat = points.max()

polygon = [
  [min_lng, min_lat],
  [max_lng, min_lat],
  [max_lng, max_lat],
  [min_lng, max_lat],
  [min_lng, min_lat]  # Đóng polygon
]
```

## 📝 Notes

### 1. Polygon luôn đóng (Closed)

Điểm cuối = Điểm đầu:
```json
[
  [109.1784, 12.2843],  // Start
  [109.1826, 12.2858],
  [109.2042, 12.2680],
  [109.1784, 12.2843]   // End = Start ✅
]
```

### 2. Coordinate Order

**[longitude, latitude]** (x, y) - QUAN TRỌNG!

❌ SAI: `[lat, lng]`
✅ ĐÚNG: `[lng, lat]`

### 3. Spatial Reference

Luôn dùng WGS84 (WKID: 4326):
```json
"spatialReference": {
  "wkid": 4326
}
```

### 4. Noise Points

Noise points (Cluster_ID = -1) **KHÔNG có polygon** trong `clusters` array.

Chỉ có trong `data` array.

## ✅ Checklist

### Backend
- [x] Tính Convex Hull cho mỗi cluster
- [x] Format polygon coordinates
- [x] Format ArcGIS geometry
- [x] Handle edge cases (< 3 points)

### Flutter
- [ ] Parse `clusters` array
- [ ] Tạo Polygon từ coordinates
- [ ] Vẽ lên map với GraphicsOverlay
- [ ] Style polygons (màu, opacity)
- [ ] Handle tap events

## 🚀 Summary

**Version 2.2.0 Improvements:**

✅ **Centroid (Trung tâm)**
- Tính mean của tất cả điểm trong cluster
- Dùng để zoom, hiển thị badge, tính route
- Format: `{"lat": 12.2846, "lng": 109.1790}`

✅ **Radius (Bán kính)**
- Tính bằng mét (Haversine distance)
- Khoảng cách xa nhất từ centroid đến các điểm
- Dùng để vẽ Circle hotspot (trực quan hơn Polygon)

✅ **Density (Mật độ)**
- Tính = `incident_count / area` (incidents/km²)
- Phân biệt hotspot thực sự vs cluster rải rác
- Ví dụ: 25.48 incidents/km²

✅ **Severity (Mức độ nghiêm trọng)**
- Backend tính sẵn: `high`, `medium`, `low`
- Dựa trên incident_count, density, radius_m
- Flutter chỉ render theo màu

✅ **BBox (Bounding Box)**
- Format: `{"xmin": ..., "ymin": ..., "xmax": ..., "ymax": ...}`
- Dùng `setViewpointGeometry()` để zoom nhanh
- Không phải tự tính

✅ **Eps Optimization**
- Giảm từ ~6.6km xuống ~400-500m
- Phù hợp với giao thông đô thị
- Cluster nhỏ và chính xác hơn

✅ **Polygon (Convex Hull)**
- Vẫn giữ để tương thích
- Dùng cho debug hoặc xem chi tiết

**Workflow:**

**Trước đây (v2.1):**
```
API → Polygon + Centroid + Radius → Flutter chọn Circle/Polygon → Vẽ
```

**Bây giờ (v2.2):**
```
API → Centroid + Radius + Density + Severity + BBox + Polygon
    → Flutter render theo severity (màu sẵn)
    → Zoom bằng bbox (nhanh)
    → Circle hotspot (trực quan)
    ✅
```

**Lợi ích:**
- ✅ Severity sẵn → UI chỉ render (không phải tính logic)
- ✅ Density → Phân biệt hotspot thực vs cluster rải rác
- ✅ BBox → Zoom nhanh với `setViewpointGeometry()`
- ✅ Eps tối ưu → Cluster chính xác hơn (400m thay vì 6km)
- ✅ Circle hotspot → Trực quan cho giao thông
- ✅ GIS-compliant → Format chuẩn ArcGIS

**Visualization Options:**

| Option | Use Case | Code |
|--------|----------|------|
| **Circle (Khuyến nghị)** | Hotspot giao thông | `GeometryEngine.bufferGeodetic(centroid, radius_m)` + màu theo `severity` |
| **Polygon** | Debug/Chi tiết | `Polygon.fromJson(geometry)` |
| **Badge** | Số sự cố | `TextSymbol` tại `centroid` |
| **Route Barrier** | Tránh hotspot | `setPolygonBarriers([buffer(centroid)])` |
| **Zoom BBox** | Zoom nhanh | `setViewpointGeometry(envelope)` |

**Test Results (Cải thiện rõ rệt):**

| Metric | Before (v2.1) | After (v2.2) |
|--------|---------------|--------------|
| Clusters | 2 | 3 |
| Cluster 0 radius | ~2.8 km | ~418 m |
| Cluster 0 incidents | 17 | 14 |
| Eps | ~6.6 km | ~418 m |
| Accuracy | ❌ Quá rộng | ✅ Chính xác |
