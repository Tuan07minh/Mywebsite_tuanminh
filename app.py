from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import json
import os
from datetime import datetime
from functools import wraps
import secrets
import hashlib

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'  # Thay đổi key này khi deploy

# ==================== UTILITY FUNCTIONS ====================

def load_json(filename):
    """Đọc dữ liệu từ file JSON"""
    filepath = os.path.join('data', filename)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}

def save_json(filename, data):
    """Lưu dữ liệu vào file JSON"""
    filepath = os.path.join('data', filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def hash_password(password):
    """Mã hóa password bằng SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_user_id():
    """Tạo ID ngẫu nhiên cho user"""
    return 'user_' + secrets.token_hex(8)

def generate_otp():
    """Tạo mã OTP ngẫu nhiên"""
    return secrets.token_urlsafe(12).upper()[:10]

# ==================== DECORATORS ====================

def login_required(f):
    """Decorator yêu cầu đăng nhập"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vui lòng đăng nhập để tiếp tục', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator yêu cầu quyền admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Vui lòng đăng nhập để tiếp tục', 'warning')
            return redirect(url_for('login'))
        
        users_data = load_json('users.json')
        user = next((u for u in users_data.get('users', []) if u['id'] == session['user_id']), None)
        
        if not user or user.get('role') != 'admin':
            flash('Bạn không có quyền truy cập trang này', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Trang đăng nhập"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users_data = load_json('users.json')
        users = users_data.get('users', [])
        
        # Tìm user với username và password khớp
        hashed_pass = hash_password(password)
        user = next((u for u in users if u['username'] == username and u['password'] == hashed_pass), None)
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            flash(f'Chào mừng {username}!', 'success')
            
            # Redirect đến admin dashboard nếu là admin
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('home'))
        else:
            flash('Tên đăng nhập hoặc mật khẩu không đúng', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Trang đăng ký"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not all([username, email, password, confirm_password]):
            flash('Vui lòng điền đầy đủ thông tin', 'warning')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Mật khẩu xác nhận không khớp', 'danger')
            return render_template('register.html')
        
        users_data = load_json('users.json')
        users = users_data.get('users', [])
        
        # Kiểm tra username đã tồn tại
        if any(u['username'] == username for u in users):
            flash('Tên đăng nhập đã tồn tại', 'danger')
            return render_template('register.html')
        
        # Kiểm tra email đã tồn tại
        if any(u['email'] == email for u in users):
            flash('Email đã được sử dụng', 'danger')
            return render_template('register.html')
        
        # Tạo user mới
        new_user = {
            'id': generate_user_id(),
            'username': username,
            'email': email,
            'password': hash_password(password),
            'role': 'user',
            'created_at': datetime.now().isoformat()
        }
        
        users.append(new_user)
        users_data['users'] = users
        save_json('users.json', users_data)
        
        flash('Đăng ký thành công! Vui lòng đăng nhập', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """Đăng xuất"""
    session.clear()
    flash('Đã đăng xuất thành công', 'info')
    return redirect(url_for('login'))

# ==================== USER ROUTES ====================

@app.route('/')
@app.route('/home')
@login_required
def home():
    """Trang chủ"""
    return render_template('home.html')

@app.route('/encryption')
@login_required
def encryption():
    """Trang mã hóa ảnh"""
    return render_template('encryption.html')

@app.route('/projects/<category>')
@login_required
def projects(category):
    """Hiển thị dự án theo danh mục"""
    # Các category hợp lệ
    valid_categories = ['templates', 'chatbot', 'computer_vision']
    
    if category not in valid_categories:
        flash('Danh mục không tồn tại', 'danger')
        return redirect(url_for('home'))
    
    projects_data = load_json('projects.json')
    all_projects = projects_data.get('projects', [])
    
    # Lọc dự án theo category
    category_projects = [p for p in all_projects if p.get('category') == category]
    
    # Tên hiển thị cho category
    category_names = {
        'templates': 'Mẫu Templates',
        'chatbot': 'Chatbot',
        'computer_vision': 'Thị giác máy tính'
    }
    
    return render_template('projects.html', 
                         projects=category_projects, 
                         category=category,
                         category_name=category_names.get(category, category))

@app.route('/download/<project_id>', methods=['POST'])
@login_required
def download_project(project_id):
    """Xử lý tải dự án"""
    projects_data = load_json('projects.json')
    project = next((p for p in projects_data.get('projects', []) if p['id'] == project_id), None)
    
    if not project:
        return jsonify({'success': False, 'message': 'Dự án không tồn tại'})
    
    # Nếu dự án là public, cho tải luôn
    if project.get('type') == 'public':
        return jsonify({
            'success': True, 
            'link': project.get('link'),
            'message': 'Đang chuyển hướng đến link tải...'
        })
    
    # Nếu dự án cần OTP
    if project.get('required_otp'):
        otp_code = request.form.get('otp')
        
        if not otp_code:
            return jsonify({'success': False, 'message': 'Vui lòng nhập mã OTP'})
        
        otps_data = load_json('otps.json')
        otps = otps_data.get('otps', [])
        
        # Tìm OTP khớp với project và chưa được sử dụng
        otp = next((o for o in otps 
                   if o['code'] == otp_code 
                   and o['project_id'] == project_id 
                   and not o['is_used']), None)
        
        if not otp:
            return jsonify({'success': False, 'message': 'Mã OTP không hợp lệ hoặc đã được sử dụng'})
        
        # Đánh dấu OTP đã sử dụng
        otp['is_used'] = True
        otp['used_at'] = datetime.now().isoformat()
        otp['used_by'] = session['user_id']
        save_json('otps.json', otps_data)
        
        return jsonify({
            'success': True, 
            'link': project.get('link'),
            'message': 'Mã OTP hợp lệ! Đang chuyển hướng...'
        })
    
    return jsonify({'success': False, 'message': 'Lỗi không xác định'})

# ==================== ADMIN ROUTES (Import từ admin.py) ====================

# Import admin routes
try:
    from admin import admin_dashboard, admin_projects, admin_add_project, admin_delete_project, admin_otps, admin_generate_otp
    
    # Register admin routes
    app.add_url_rule('/admin/dashboard', 'admin_dashboard', admin_dashboard, methods=['GET'])
    app.add_url_rule('/admin/projects', 'admin_projects', admin_projects, methods=['GET'])
    app.add_url_rule('/admin/projects/add', 'admin_add_project', admin_add_project, methods=['POST'])
    app.add_url_rule('/admin/projects/delete/<project_id>', 'admin_delete_project', admin_delete_project, methods=['POST'])
    app.add_url_rule('/admin/otps', 'admin_otps', admin_otps, methods=['GET'])
    app.add_url_rule('/admin/otps/generate', 'admin_generate_otp', admin_generate_otp, methods=['POST'])
except ImportError:
    print("Warning: admin.py chưa được tạo. Admin routes sẽ không khả dụng.")

# ==================== RUN APP ====================

if __name__ == '__main__':
    # Tạo thư mục data nếu chưa tồn tại
    if not os.path.exists('data'):
        os.makedirs('data')
    
    # Khởi tạo file JSON nếu chưa có
    for filename in ['users.json', 'projects.json', 'otps.json']:
        filepath = os.path.join('data', filename)
        if not os.path.exists(filepath):
            if filename == 'users.json':
                # Tạo tài khoản admin mặc định
                initial_data = {
                    'users': [{
                        'id': 'admin_001',
                        'username': 'admin',
                        'email': 'admin@example.com',
                        'password': hash_password('admin123'),  # Password: admin123
                        'role': 'admin',
                        'created_at': datetime.now().isoformat()
                    }]
                }
            else:
                initial_data = {filename.replace('.json', ''): []}
            
            save_json(filename, initial_data)
    
    app.run(debug=True, host='0.0.0.0', port=5000)