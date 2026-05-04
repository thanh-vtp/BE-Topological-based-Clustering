Tạo môi trường ảo (tên là venv):
python -m venv venv

Kích hoạt môi trường ảo:
.\venv\Scripts\activate

Cài đặt các thư viện cần thiết:
pip install fastapi uvicorn pandas numpy scipy scikit-learn requests python-dotenv

Cập nhật lại file requirements
pip freeze > requirements.txt

Tạo file .gitignore
echo "venv/`n__pycache__/`n.env" > .gitignore

-------------
fix

Tắt môi trường ảo:
deactivate

Xóa môi trường ảo bị hỏng
Remove-Item -Recurse -Force venv

Nâng cấp công cụ pip lên bản mới nhất
python -m pip install --upgrade pip



/// Chạy ứng dụng FastAPI trong môi trường ảo:
uvicorn main:app --reload


---SET UP FASTAPI APPLICATION---


Chúc mừng bạn đã hoàn thiện xong toàn bộ logic Backend! Bây giờ là lúc đưa nó lên Internet (Deploy) để App Flutter trên điện thoại thật có thể kết nối được ở bất cứ đâu, thay vì chỉ chạy ở `localhost` trên máy tính của bạn.

Vì dự án của bạn đang quản lý mã nguồn trên **GitHub**, cách dễ nhất, miễn phí và phổ biến nhất hiện nay cho Python FastAPI là sử dụng nền tảng **Render (render.com)**.

Dưới đây là hướng dẫn từng bước chi tiết để Deploy API của bạn lên Render:

### Bước 1: Chuẩn bị mã nguồn trên máy của bạn
Trước khi deploy, chúng ta phải đảm bảo Render biết file nào chạy chính và cần cài đặt những thư viện gì.

1. Bạn đã có sẵn file `requirements.txt`. Hãy mở nó ra và kiểm tra xem có dòng `uvicorn` chưa. Nếu chưa có, hãy tự gõ thêm chữ `uvicorn` vào một dòng mới trong file đó.
2. Đẩy toàn bộ code mới nhất lên GitHub (nếu bạn chưa đẩy):
   ```powershell
   git add .
   git commit -m "Ready for deployment"
   git push origin main
   ```
   *(Lưu ý: Git sẽ **không** đẩy file `.env` lên Github vì chúng ta đã chặn nó trong `.gitignore` để bảo mật. Điều này là đúng!)*

### Bước 2: Tạo Web Service trên Render
1. Truy cập vào trang web: [**https://render.com**](https://render.com) và đăng ký một tài khoản miễn phí (hãy chọn **Sign up with GitHub** cho nhanh).
2. Sau khi vào màn hình Dashboard, bấm nút **"New"** (hoặc dấu **+**) ở góc trên bên phải $\rightarrow$ Chọn **"Web Service"**.
3. Chọn **"Build and deploy from a Git repository"** $\rightarrow$ Bấm Next.
4. Render sẽ yêu cầu bạn cấp quyền truy cập GitHub. Bạn hãy chọn Repository `BE-Topological-based-Clustering` của bạn rồi bấm **Connect**.

### Bước 3: Cấu hình Server trên Render
Màn hình cấu hình hiện ra, bạn điền các thông tin sau:
*   **Name:** `smart-route-api` (hoặc tên gì tuỳ bạn, nó sẽ nằm trong đường link URL).
*   **Region:** Chọn `Singapore` (để server gần Việt Nam, tốc độ tải sẽ nhanh nhất).
*   **Branch:** `main` (hoặc `master` tùy nhánh của bạn).
*   **Runtime:** `Python 3`.
*   **Build Command:** `pip install -r requirements.txt` (Lệnh này Render sẽ dùng để cài thư viện).
*   **Start Command:** Điền đúng dòng lệnh này: 
    ```bash
    uvicorn main:app --host 0.0.0.0 --port 10000
    ```
*   **Instance Type:** Chọn **Free** (Miễn phí).

### Bước 4: Thiết lập Biến môi trường (RẤT QUAN TRỌNG)
Vì file `.env` của bạn nằm ở máy tính và không được đưa lên GitHub, Render hiện tại không biết `ARCGIS_LAYER_URL` là gì. Bạn phải tự nhập nó vào Render.

1. Cuộn trang cấu hình xuống dưới, tìm mục **Advanced** $\rightarrow$ Bấm nút **Add Environment Variable**.
2. Thêm các biến giống hệt file `.env` của bạn:
   *   *Dòng 1:* Key = `ARCGIS_LAYER_URL`, Value = `https://.../query` (Dán link thật của bạn vào).
   *   *Dòng 2:* Key = `ARCGIS_TOKEN`, Value = `(Dán token thật của bạn vào - nếu có)`.

### Bước 5: Deploy và lấy link API
1. Bấm nút **"Create Web Service"** ở dưới cùng.
2. Bây giờ bạn chỉ cần ngồi đợi. Bạn sẽ thấy một màn hình đen (Logs) chạy các lệnh cài đặt `scikit-learn`, `pandas`, `fastapi`... Quá trình này mất khoảng 2-3 phút.
3. Khi bạn thấy dòng chữ màu xanh lá `Your service is live 🎉`, nghĩa là đã thành công!

Ở góc trên cùng bên trái, bạn sẽ thấy một đường link dạng: 
`https://smart-route-api-xxxx.onrender.com`

👉 Đây chính là **URL thật của Backend**.

---

### Bước 6: Cập nhật lại Code bên Flutter
Bây giờ Server đã lên mạng, bạn hãy quay lại project Flutter, tìm đến file gọi API và thay đổi link:

**Sửa từ:**
`final String apiUrl = 'http://10.0.2.2:8000/api/cluster';` (hoặc localhost)
**Thành:**
`final String apiUrl = 'https://smart-route-api-xxxx.onrender.com/api/cluster';`

Bây giờ bạn có thể cài App Flutter ra điện thoại thật, bật 4G lên và bấm phân cụm thử. Thuật toán của bạn đã chính thức chạy trên Cloud!

*(**Lưu ý nhỏ về bản Free của Render:** Nếu sau 15 phút không có ai dùng App, Server sẽ tự động rơi vào trạng thái ngủ đông (Sleep). Khi có người mở App và gọi API lại, Server sẽ mất khoảng 30 - 50 giây để "thức dậy" cho lần request đầu tiên, các lần sau đó sẽ lại phản hồi nhanh dưới 1 giây. Đây là đặc thù của đồ miễn phí, nếu dùng làm đồ án/demo thì hoàn toàn ổn định).*