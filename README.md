# BE-Topological-based-Clustering

## Giới thiệu
Kho này chứa backend cho thuật toán phân cụm dựa trên Topological (DBSCAN + xử lý không gian). Tài liệu dưới đây hướng dẫn nhanh cách chuẩn bị môi trường, thêm biến môi trường, chạy test và deploy FastAPI trên Render.

## **Tạo file .env**
- Vị trí: đặt file `.env` tại thư mục gốc của repository (cùng cấp với `main.py` và `requirements.txt`).
- **Cách tạo theo mẫu:**
  1. Sao chép file `.env.example` để tạo file `.env`:

```bash
cp .env.example .env
```

  2. Mở file `.env` vừa tạo và thay thế các giá trị placeholder:
     - `ARCGIS_LAYER_URL`: Thay bằng URL thực tế từ ArcGIS Service.
     - `ARCGIS_TOKEN`: Thay bằng token xác thực (nếu có).
  3. **Liên hệ tác giả** để nhận URL và Token cụ thể cho dự án.

- **Nội dung mẫu** (xem file [`.env.example`](.env.example)):

```
ARCGIS_LAYER_URL=https://your_arcgis_url_here/query
ARCGIS_TOKEN=your_arcgis_token_here
```

- **Lưu ý:** `.env` đã được thêm vào `.gitignore` để tránh đẩy lên remote. Không commit file này lên GitHub.

## **Tạo và kích hoạt môi trường ảo (venv)**
- Tạo venv:

```powershell
python -m venv venv
```

- Kích hoạt (Windows PowerShell):

```powershell
.\venv\Scripts\Activate
```

- Kích hoạt (macOS / Linux):

```bash
source venv/bin/activate
```

- Cài đặt phụ thuộc:

```bash
pip install -r requirements.txt
```

## **Chạy ứng dụng FastAPI cục bộ**
- Lệnh khởi chạy trong môi trường phát triển:

```bash
uvicorn main:app --reload
```

Hoặc chỉ định host/port:

```bash
uvicorn main:app --host 0.0.0.0 --port 10000
```

## **Chạy test**
- Repo có một số file test (ví dụ `test_centroid.py`, `test_dbscan_visualization.py`, `quick_test.py`). Để chạy tất cả test với `pytest`:

```bash
pip install pytest
pytest -q
```

- Chạy 1 file test cụ thể:

```bash
pytest test_centroid.py -q
```

Xem kết quả trên terminal; các file `outputs/` có một số dữ liệu/ảnh minh họa được tạo khi chạy một số script.

## **Deploy FastAPI trên Render (tóm tắt)**
- Chi tiết đầy đủ trong `set_up.md`.
- Tóm tắt ngắn:
	- Trên Render chọn **New → Web Service** và kết nối repository `BE-Topological-based-Clustering`.
	- Branch: `main`.
	- Build command: `pip install -r requirements.txt`.
	- Start command: `uvicorn main:app --host 0.0.0.0 --port 10000`.
	- Thêm các Environment Variables giống file `.env` (ví dụ: `ARCGIS_LAYER_URL`, `ARCGIS_TOKEN`).

## **Ghi chú quan trọng**
- Không đẩy file `.env` lên GitHub.
- Nếu cần khôi phục các file đã bị xóa khỏi remote trong quá trình cập nhật ` .gitignore`, liên hệ để mình hỗ trợ revert commit cụ thể.

---
Xem thêm hướng dẫn chi tiết deploy ở [set_up.md](set_up.md#L1-L200).