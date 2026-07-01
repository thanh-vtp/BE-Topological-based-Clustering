Mình nghĩ đây là hướng phù hợp hơn rất nhiều cho Smart Route.

Nhìn dưới góc độ người dùng:

* Người dùng không quan tâm ranh giới chính xác của cluster.
* Người dùng chỉ muốn biết:

  * Khu vực nào đang có nhiều sự cố.
  * Khu vực đó nguy hiểm ở mức nào.
  * Khu vực đó rộng khoảng bao nhiêu.

Vì vậy **vẽ vòng tròn hotspot quanh tâm cụm** thường trực quan hơn polygon rất nhiều.

---

## Với dữ liệu hiện tại

Cluster 0:

```json
{
  "incident_count": 14,
  "centroid": {
    "lat": 12.28457445,
    "lng": 109.17903612
  },
  "radius_m": 418.21
}
```

Nếu vẽ:

```dart
center = centroid
radius = 418m
```

thì sẽ ra một vòng tròn rất lớn.

Vấn đề là:

👉 radius hiện tại đang được tính từ điểm xa nhất đến centroid.

Do cluster này bị DBSCAN nối 2 nhóm cách nhau gần 450m nên:

```text
radius = 418m
```

là quá lớn.

Kết quả sẽ thành:

```text
      🔴
   🔴🔴🔴
 🔴🔴🔴🔴🔴
   🔴🔴🔴
      🔴
```

bao phủ nguyên một vùng rộng.

Không đẹp lắm.

---

## Nên dùng "Hotspot Radius"

Thay vì:

```python
radius = max_distance_to_centroid
```

nên dùng:

```python
radius = percentile_80_distance
```

hoặc:

```python
radius = average_distance * 2
```

Ví dụ:

```python
distances = [...]

radius = np.percentile(distances, 80)
```

Lúc đó:

```text
13 điểm nằm sát nhau
1 điểm nằm rất xa
```

thì điểm xa không làm bán kính bị phình quá mức.

---

## Cách Google Maps và Waze hay làm

Họ thường không vẽ polygon.

Mà vẽ:

```text
      🔴
   🔴🔴🔴
 🔴🔴 14 🔴🔴
   🔴🔴🔴
      🔴
```

trong đó:

* Tâm = centroid
* Kích thước = severity hoặc density
* Màu = mức độ nguy hiểm

---

## Mình đề xuất cho Smart Route

### Cluster compact

```json
incident_count = 2
radius_m = 3
```

Hiển thị:

```text
🟢
```

hoặc vòng tròn nhỏ.

---

### Cluster medium

```json
incident_count = 5-10
```

Hiển thị:

```text
🟠
```

vòng tròn trung bình.

---

### Cluster high

```json
incident_count > 10
```

Hiển thị:

```text
🔴 14
```

vòng tròn lớn + số lượng report.

---

## Thậm chí có thể bỏ polygon hoàn toàn

Backend chỉ cần trả:

```json
{
  "cluster_id": 0,
  "center": {
    "lat": 12.28457,
    "lng": 109.17903
  },
  "incident_count": 14,
  "severity": "high",
  "radius_m": 120
}
```

Flutter:

```dart
final circle = GeometryEngine.bufferGeodetic(
  geometry: center,
  distance: cluster.radiusM,
  distanceUnit: LinearUnit.meters,
);
```

vẽ ra hotspot.

Khi người dùng bấm vào hotspot:

```text
🚨 14 báo cáo

🚦 Kẹt xe: 8
🚧 Công trình: 3
🚓 Tai nạn: 3
```

hoặc zoom vào để thấy từng incident.

---

Nếu mục tiêu của Smart Route là **hỗ trợ điều hướng và cảnh báo giao thông**, mình sẽ chọn:

```text
Circle Hotspot + Count Badge
```

thay vì Polygon.

Polygon chỉ nên giữ lại cho:

* Debug clustering.
* Admin dashboard.
* Phân tích dữ liệu GIS.

Còn với người dùng cuối, vòng tròn hotspot nhìn giống Google Maps/Waze và dễ hiểu hơn nhiều.
