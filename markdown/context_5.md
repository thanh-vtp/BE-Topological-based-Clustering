Nhìn vào JSON và các ảnh, vấn đề không nằm ở Flutter hay ArcGIS render sai, mà nằm ở **dữ liệu polygon mà backend DBSCAN đang tạo ra**.

### Cluster 0 (14 điểm)

Polygon trả về:

```json
[
 [109.1784842, 12.2843452],
 [109.1826586, 12.2858462],
 [109.1821274, 12.2857638],
 [109.1784675, 12.2844162],
 [109.1784592, 12.2843951],
 [109.1784719, 12.2843593],
 [109.1784781, 12.2843464],
 [109.1784811, 12.2843453],
 [109.1784842, 12.2843452]
]
```

Khi nối các điểm theo đúng thứ tự này:

```text
A -> B -> C -> D -> E -> F -> G -> H -> A
```

thì polygon tạo thành một hình rất méo:

```text
        B------C
       /
      /
     /
A---D
|   |
|   |
E---F---G---H
```

=> Chính là hình màu đỏ lớn trong ảnh đầu tiên.

---

## Nguyên nhân gốc

DBSCAN chỉ tạo ra:

```text
Cluster ID
```

chứ không tạo polygon.

Backend của bạn đang lấy các điểm cluster rồi tự dựng polygon.

Rất có thể đang làm kiểu:

```python
polygon = points.tolist()
```

hoặc

```python
polygon = hull_points.tolist()
```

nhưng **không sắp xếp lại thứ tự đỉnh**.

---

## Dấu hiệu nhận biết

Trong cluster 0:

```json
incident_count = 14
radius_m = 418m
```

Nhưng các điểm thực tế nằm khá sát nhau.

Trong khi polygon lại phủ diện tích rất lớn.

Điều này chứng tỏ:

```text
polygon không phải hình bao tối ưu
```

mà chỉ là các điểm được nối theo thứ tự ngẫu nhiên.

---

# Cluster 1 và 2

Ví dụ cluster 1:

```json
[
 [109.1279335,11.9927199],
 [109.1279347,11.9927199],
 [109.1279347,11.9927707],
 [109.1279335,11.9927707],
 [109.1279335,11.9927199]
]
```

Đây là hình chữ nhật.

Nhưng:

```text
2 điểm sự cố
```

lại được vẽ thành:

```text
┌─────┐
│     │
└─────┘
```

rất giả tạo.

---

# Vấn đề UX

Người dùng nhìn vào sẽ hiểu rằng:

```text
Toàn bộ vùng tô màu
=
vùng nguy hiểm
```

Trong khi thực tế:

```text
chỉ có 14 điểm sự cố
```

---

# Với ứng dụng Smart Route

Mình không khuyên vẽ polygon như hiện tại.

Thay vào đó nên dùng:

### Cách 1 (tốt nhất)

Vẽ:

```text
• tâm cụm
• vòng tròn bán kính radius_m
```

Ví dụ:

```dart
CircleGeometry(
   center,
   radiusM
)
```

Kết quả giống:

```text
      ◯
   ◯◯◯◯◯
```

Người dùng hiểu ngay:

```text
Đây là hotspot
```

---

### Cách 2

Convex Hull

Ví dụ backend:

```python
from scipy.spatial import ConvexHull
```

hoặc

```python
from shapely.geometry import MultiPoint
```

```python
hull = MultiPoint(points).convex_hull
```

Kết quả:

```text
bao quanh toàn bộ điểm
```

nhưng không bị các cạnh cắt lung tung.

---

### Cách 3 (đẹp nhất cho bản đồ giao thông)

Heatmap

ArcGIS hỗ trợ:

```text
đỏ -> cam -> vàng
```

giống Google Maps traffic.

Ví dụ:

```text
🔴 hotspot rất cao
🟠 hotspot trung bình
🟡 hotspot thấp
```

Đây là cách các app giao thông thực tế hay dùng.

---

# Mình còn thấy một vấn đề nữa

Cluster 0:

```json
radius_m = 418
```

nhưng các điểm:

```text
OBJECTID 35
109.2042271
12.2679998
```

đã bị loại thành:

```json
Cluster_ID = -1
```

(noise)

=> đúng.

Tuy nhiên bán kính:

```json
418m
```

vẫn khá lớn so với 14 điểm.

Mình nghi backend đang tính:

```python
max distance from centroid
```

hoặc bbox diagonal

chứ không phải hotspot radius thực sự.

Nên kiểm tra đoạn code tính:

```python
radius_m
```

vì giá trị này có vẻ đang bị phóng đại.

---

Kết luận:

**Map render đúng.**
**Dữ liệu cluster cũng parse đúng.**

Cái "xấu" nằm ở thuật toán sinh polygon:

1. Polygon cluster 0 được tạo từ các điểm chưa được sắp xếp hình học.
2. Cluster 1 và 2 dùng bounding box nên trông như hình chữ nhật giả tạo.
3. Polygon không phản ánh trực quan vùng nguy hiểm.

Nếu Thanh cho mình xem đoạn Python tạo trường:

```python
polygon
geometry
radius_m
cluster_type
```

ở backend DBSCAN, mình có thể chỉ ra chính xác chỗ cần sửa và đề xuất cách tạo hotspot đẹp hơn cho ứng dụng giao thông.
