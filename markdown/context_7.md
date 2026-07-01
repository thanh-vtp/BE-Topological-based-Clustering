Ý tưởng **vẽ Circle từ centroid + radius** để hiển thị hotspot là hợp lý hơn polygon đối với bài toán Smart Route của bạn, nhưng mình không đồng ý hoàn toàn với cách tính `radius_m = percentile 80%` như trong tài liệu v2.4.

## Vấn đề trong dữ liệu hiện tại

Cluster 0 của bạn:

* 12 điểm nằm rất sát nhau (~ vài mét)
* 2 điểm nằm xa:

  * OBJECTID 43
  * OBJECTID 44

Nhìn dữ liệu có thể thấy DBSCAN đã gom:

```text
[Nhóm chính]
109.17846x - 109.17848x

↓

[Cầu nối DBSCAN]

↓

109.1821274
109.1826586
```

Đây là hiện tượng rất phổ biến của DBSCAN gọi là:

**Density-reachable chain**

Tức là:

```text
A gần B
B gần C
C gần D

=> DBSCAN cho A và D cùng cluster
mặc dù A và D rất xa nhau
```

Vì vậy:

```text
cluster_id = 0
```

không có nghĩa:

```text
hotspot hình tròn
```

---

## Radius 66m có thể gây hiểu nhầm

Hiện tại:

```json
radius_m = 65.7m
max_radius_m = 418m
```

Nếu Flutter vẽ:

```dart
Circle(center, radius: 66m)
```

thì:

```text
🔴
```

sẽ KHÔNG bao phủ:

```text
OBJECTID 43
OBJECTID 44
```

ngay cả khi chúng thuộc cluster.

Người dùng nhìn vào sẽ nghĩ:

> Chỉ có hotspot ở đây

trong khi thực tế còn 2 incident ở xa.

---

# Theo góc nhìn routing

Ứng dụng của bạn là:

```text
Smart Route
```

Mục tiêu cuối cùng là:

```text
Tránh khu vực nguy hiểm
```

chứ không phải:

```text
Hiển thị hình học cluster đẹp nhất
```

Do đó mình sẽ tách làm 2 khái niệm.

---

# 1. Visualization Radius

Dùng để hiển thị

```json
display_radius_m
```

Ví dụ:

```python
display_radius_m = percentile(distances, 80)
```

hoặc

```python
display_radius_m = avg_distance * 1.5
```

Kết quả:

```json
"display_radius_m": 66
```

=> Circle đẹp.

---

# 2. Impact Radius

Dùng cho route avoidance

```json
impact_radius_m
```

Ví dụ:

```python
impact_radius_m = max_distance
```

Kết quả:

```json
"impact_radius_m": 418
```

=> Route engine biết vùng ảnh hưởng thực sự.

---

# Mình đề xuất response

```json
{
  "cluster_id": 0,

  "display_radius_m": 66,

  "impact_radius_m": 418,

  "avg_radius_m": 111,

  "centroid": {...}
}
```

Flutter:

```dart
drawCircle(
  radius: cluster.displayRadiusM,
);
```

Routing:

```dart
avoidArea(
  center: cluster.centroid,
  radius: cluster.impactRadiusM,
);
```

---

# Còn một cách tốt hơn nữa

Với Smart Route mình sẽ không dùng:

```text
1 centroid
+
1 radius
```

để làm barrier.

Mình sẽ dùng:

```json
polygon
```

cho routing.

Ví dụ:

```text
Cluster 0
```

có dạng kéo dài theo một tuyến đường.

Nếu biến thành:

```text
circle 418m
```

thì route bị chặn quá nhiều.

Nếu dùng:

```text
convex hull polygon
```

thì route chỉ tránh đúng vùng nguy hiểm.

Đây là cách các GIS system thường làm.

---

# Khuyến nghị cho Smart Route

## Hiển thị trên map

Dùng Circle:

```json
display_radius_m
```

* đẹp
* dễ hiểu
* giống Google Maps

## Khi user tap

Hiện:

* số vụ việc
* severity
* polygon thực

## Khi tính đường

Dùng:

```json
geometry.polygon
```

hoặc

```json
impact_radius_m
```

không dùng `display_radius_m`.

---

Nếu nhìn riêng bộ dữ liệu cluster 0 mà bạn gửi, mình còn nghi ngờ rằng 14 incidents đó thực chất nên được tách thành:

```text
Cluster A = 12 incidents

Cluster B = 2 incidents
```

thay vì một cluster 14 incidents.

Điều này liên quan trực tiếp tới tham số `eps` của DBSCAN. Nếu muốn, mình có thể phân tích cụ thể khoảng cách giữa 14 điểm này để xem DBSCAN hiện tại có đang **gộp cluster quá mức (over-clustering)** hay không.
