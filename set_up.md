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