my_website/
│
├── app.py                          # File chính - Routes User + Authentication
│
├── admin.py                        # Routes Admin (dashboard, quản lý projects, OTPs)
│
├── requirements.txt                # Các thư viện Python cần cài đặt
│
├── data/                           # Thư mục chứa dữ liệu JSON
│   ├── users.json                  # Dữ liệu người dùng
│   ├── projects.json               # Dữ liệu dự án
│   └── otps.json                   # Dữ liệu mã OTP
│
├── static/                         # Thư mục static files
│   ├── style.css                   # CSS duy nhất cho toàn bộ web
│   ├── script.js                   # JS duy nhất cho toàn bộ web
│   └── images/                     # Thư mục chứa hình ảnh
│       └── .gitkeep                # (Để git track thư mục rỗng)
│
└── templates/                      # Thư mục HTML templates
    ├── base.html                   # Template gốc (header, footer, menu chung)
    ├── login.html                  # Đăng nhập
    ├── register.html               # Đăng ký
    ├── home.html                   # Trang chủ
    ├── encryption.html             # Mã hóa ảnh
    ├── projects.html               # Hiển thị dự án (dùng chung 3 category)
    ├── admin_dashboard.html        # Admin - Dashboard + biểu đồ
    ├── admin_projects.html         # Admin - Quản lý dự án
    └── admin_otps.html             # Admin - Quản lý OTP


# CẤU TRÚC DỮ LIỆU JSON:

## 1. data/users.json
{
  "users": [
    {
      "id": "user_001",
      "username": "admin",
      "email": "admin@example.com",
      "password": "hashed_password_here",
      "role": "admin",
      "created_at": "2025-01-01T10:00:00"
    },
    {
      "id": "user_002",
      "username": "user1",
      "email": "user1@example.com",
      "password": "hashed_password_here",
      "role": "user",
      "created_at": "2025-01-02T14:30:00"
    }
  ]
}

## 2. data/projects.json
{
  "projects": [
    {
      "id": "proj_001",
      "title": "Chatbot AI",
      "category": "chatbot",
      "description": "Chatbot sử dụng NLP",
      "link": "https://github.com/username/chatbot",
      "type": "public",
      "created_at": "2025-01-05T09:00:00",
      "created_by": "admin"
    },
    {
      "id": "proj_002",
      "title": "Face Recognition",
      "category": "computer_vision",
      "description": "Nhận diện khuôn mặt",
      "link": "https://drive.google.com/file/d/xxxxx",
      "type": "private",
      "required_otp": true,
      "created_at": "2025-01-06T11:20:00",
      "created_by": "admin"
    }
  ]
}

## 3. data/otps.json
{
  "otps": [
    {
      "id": "otp_001",
      "code": "ABC123XYZ",
      "project_id": "proj_002",
      "created_for_user": "user_002",
      "is_used": false,
      "created_at": "2025-01-07T10:00:00",
      "used_at": null
    }
  ]
}


# REQUIREMENTS.TXT:
Flask==3.0.0
Werkzeug==3.0.1
bcrypt==4.1.2
python-dotenv==1.0.0


# ROUTES CHÍNH TRONG APP.PY:

# Authentication Routes:
- GET/POST /login
- GET/POST /register
- GET /logout

# User Routes:
- GET / hoặc /home
- GET /encryption (Mã hóa ảnh)
- GET /projects/<category> (templates, chatbot, computer_vision)
- POST /download/<project_id> (Kiểm tra OTP nếu cần)

# Admin Routes:
- GET /admin/dashboard
- GET/POST /admin/projects (Quản lý dự án)
- POST /admin/projects/add
- DELETE /admin/projects/<id>
- GET/POST /admin/otps (Quản lý OTP)
- POST /admin/otps/generate
############
tôi có ý tưởng tạo 1 website cho bản thân nó sẽ có các chức năng sau:  đầu tiên đăng nhập đănng  kí  phân quyền người dùng với admin ( tài khoản admin được cấp sẵn),  sẽ có các chức năng sau, menu có, home, mã hóa trong mã hóa có mã hóa ảnh, dự án thì có 3 mục phụ mẫu templates, chatbot, thị giác máy tính( cái này admin sẽ up project lên và user phải có mã otp mã này dùng 1 lần được admin cấp) Admin sẽ có 1 trang quản lí có biểu đồ hiện thị số lượng người dùng quản lí upload hoặc xóa mã nguồn( mã nguồn sẽ dưới dạng link github hoặc link gg drive)  và cả chức năng nhả opt để cung cấp cho user để dowload mã  nguồn về, chỗ admin upload có 2 , 1 là upload dự án có mã opt và uplaod dự án ko có pass người dùng có thể dowload dự án về mà không cần pass