Ý tưởng v2.5 đã tiến gần hơn nhu cầu thực tế của Smart Route, nhưng mình thấy có **2 điểm cần cân nhắc trước khi đưa vào production**.

# 1. Display Radius + Impact Radius = Hợp lý ✅

Mình đồng ý với việc tách:

```json
"display_radius_m": 65.79
"impact_radius_m": 418.21
```

vì đây là hai bài toán khác nhau:

| Mục đích         | Nên dùng                     |
| ---------------- | ---------------------------- |
| Hiển thị hotspot | display_radius_m             |
| Route avoidance  | impact_radius_m hoặc polygon |

Google Maps, Waze, ArcGIS Dashboard cũng thường tách:

* Visualization Geometry
* Analysis Geometry

nên hướng này rất ổn.

---

# 2. Polygon hiện tại có vấn đề ⚠️

Nhìn cluster 0:

```json
109.1784...
...
109.1826...
```

có 12 điểm rất sát nhau

và

```json
43
44
```

ở xa khoảng 418m.

Polygon hiện tại:

```text
12 điểm ---- kéo thẳng ---- 2 điểm xa
```

thành hình dạng:

```text
┌──────────────┐
│              │
│              │
└──────────────┘
```

thực tế bên trong gần như không có incident.

---

## Vấn đề

Nếu dùng:

```dart
routeParams.setPolygonBarriers(...)
```

thì ArcGIS coi toàn bộ vùng đó là cấm.

Kết quả:

```text
incident ●●●●●

=================
 vùng cấm rất lớn
=================

incident ●●
```

nhiều tuyến đường hợp lệ cũng bị chặn.

---

# 3. Cluster này thực ra là DBSCAN chain effect

Nhìn dữ liệu:

```text
12 incidents
↓
↓
↓
2 incidents
```

DBSCAN gom được vì:

```text
A gần B
B gần C
C gần D
```

chứ không phải toàn bộ 14 điểm tạo thành một hotspot thực sự.

Đây gọi là:

```text
Density Reachability Chain
```

rất phổ biến trong DBSCAN.

---

# 4. Mình sẽ không dùng impact_radius = 418m ❌

Ví dụ:

```json
impact_radius_m = 418
```

thì route barrier:

```text
       OOOOOOO
    OOOOOOOOOOO
  OOOOOOOOOOOOOOO
 OOOOOOOOOOOOOOOOO
OOOOOOOO X OOOOOOO
 OOOOOOOOOOOOOOOOO
  OOOOOOOOOOOOOOO
```

bán kính gần nửa km.

Đối với đường nội thành:

```text
418m
```

có thể chặn 5-10 tuyến đường xung quanh.

Rất dễ sinh route vòng quá xa.

---

# 5. Giải pháp GIS thường dùng hơn 🚀

Thay vì:

```json
1 cluster
1 polygon
```

nên tách:

## Display

```json
display_radius_m
```

vẽ hotspot đẹp.

## Routing

Dùng từng incident làm barrier.

Ví dụ:

```dart
for (incident in incidents)
{
   createBuffer(
      incident.location,
      20m
   );
}
```

Kết quả:

```text
● 20m
● 20m
● 20m
● 20m
```

chính xác hơn nhiều.

---

# 6. Giải pháp tốt nhất cho Smart Route

Mình sẽ thiết kế API như:

```json
{
  "cluster_id": 0,

  "display_radius_m": 66,

  "centroid": {...},

  "incident_count": 14,

  "incident_object_ids": [...],

  "routing_geometry": {
      "type": "multipoint"
  }
}
```

Flutter:

### Map

```dart
drawCircle(
   centroid,
   displayRadiusM
);
```

### Routing

```dart
for each incident
    buffer 20-30m
```

hoặc

```dart
MultiPoint Barrier
```

---

# Với Smart Route hiện tại

Mình sẽ xếp hạng:

### Visualization

```text
Display Radius Circle
10/10
```

### Route Avoidance

```text
Polygon hiện tại
6/10
```

### Impact Radius 418m

```text
5/10
```

### Buffer từng incident

```text
9.5/10
```

### MultiPoint + buffer nhỏ

```text
10/10
```

Nói ngắn gọn: **v2.5 đúng ở chỗ tách display và routing**, nhưng mình chưa khuyến nghị dùng polygon hoặc impact radius 418m làm route barrier chính. Với Smart Route, route solver sẽ cho kết quả tự nhiên hơn nếu tránh **từng incident (buffer 20–50m)** thay vì tránh cả cluster rộng 418m.
