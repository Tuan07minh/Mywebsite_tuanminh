from flask import render_template, request, redirect, url_for, flash, jsonify, session
import json
import os
from datetime import datetime
import secrets

# ==================== ADMIN DASHBOARD ====================

def admin_dashboard():
    """Trang dashboard admin - Hiển thị thống kê"""
    from app import load_json, save_json
    
    users_data = load_json('users.json')
    projects_data = load_json('projects.json')
    otps_data = load_json('otps.json')
    
    users = users_data.get('users', [])
    projects = projects_data.get('projects', [])
    otps = otps_data.get('otps', [])
    
    # Thống kê tổng quan
    total_users = len([u for u in users if u['role'] == 'user'])
    total_projects = len(projects)
    total_otps = len(otps)
    used_otps = len([o for o in otps if o['is_used']])
    
    # Thống kê dự án theo category
    projects_by_category = {
        'templates': len([p for p in projects if p.get('category') == 'templates']),
        'chatbot': len([p for p in projects if p.get('category') == 'chatbot']),
        'computer_vision': len([p for p in projects if p.get('category') == 'computer_vision'])
    }
    
    # Thống kê dự án theo loại
    public_projects = len([p for p in projects if p.get('type') == 'public'])
    private_projects = len([p for p in projects if p.get('required_otp')])
    
    # Lấy 5 user mới nhất
    recent_users = sorted(users, key=lambda x: x.get('created_at', ''), reverse=True)[:5]
    
    stats = {
        'total_users': total_users,
        'total_projects': total_projects,
        'total_otps': total_otps,
        'used_otps': used_otps,
        'unused_otps': total_otps - used_otps,
        'projects_by_category': projects_by_category,
        'public_projects': public_projects,
        'private_projects': private_projects,
        'recent_users': recent_users
    }
    
    return render_template('admin_dashboard.html', stats=stats)

# ==================== QUẢN LÝ DỰ ÁN ====================

def admin_projects():
    """Trang quản lý dự án"""
    from app import load_json
    
    projects_data = load_json('projects.json')
    projects = projects_data.get('projects', [])
    
    # Sắp xếp theo ngày tạo mới nhất
    projects = sorted(projects, key=lambda x: x.get('created_at', ''), reverse=True)
    
    return render_template('admin_projects.html', projects=projects)

def admin_add_project():
    """Thêm dự án mới"""
    from app import load_json, save_json
    
    title = request.form.get('title')
    category = request.form.get('category')
    description = request.form.get('description')
    link = request.form.get('link')
    project_type = request.form.get('type')
    
    # Validation
    if not all([title, category, description, link, project_type]):
        flash('Vui lòng điền đầy đủ thông tin', 'warning')
        return redirect(url_for('admin_projects'))
    
    valid_categories = ['templates', 'chatbot', 'computer_vision']
    if category not in valid_categories:
        flash('Danh mục không hợp lệ', 'danger')
        return redirect(url_for('admin_projects'))
    
    projects_data = load_json('projects.json')
    projects = projects_data.get('projects', [])
    
    project_id = 'proj_' + secrets.token_hex(8)
    
    new_project = {
        'id': project_id,
        'title': title,
        'category': category,
        'description': description,
        'link': link,
        'type': project_type,
        'required_otp': project_type == 'private',
        'created_at': datetime.now().isoformat(),
        'created_by': session['username']
    }
    
    projects.append(new_project)
    projects_data['projects'] = projects
    save_json('projects.json', projects_data)
    
    flash(f'Đã thêm dự án "{title}" thành công!', 'success')
    return redirect(url_for('admin_projects'))

def admin_delete_project(project_id):
    """Xóa dự án"""
    from app import load_json, save_json
    
    projects_data = load_json('projects.json')
    projects = projects_data.get('projects', [])
    
    project = next((p for p in projects if p['id'] == project_id), None)
    
    if not project:
        return jsonify({'success': False, 'message': 'Dự án không tồn tại'})
    
    projects = [p for p in projects if p['id'] != project_id]
    projects_data['projects'] = projects
    save_json('projects.json', projects_data)
    
    # Xóa các OTP liên quan
    otps_data = load_json('otps.json')
    otps = otps_data.get('otps', [])
    otps = [o for o in otps if o.get('project_id') != project_id]
    otps_data['otps'] = otps
    save_json('otps.json', otps_data)
    
    return jsonify({'success': True, 'message': f'Đã xóa dự án "{project["title"]}"'})

def admin_edit_project(project_id):
    """Chỉnh sửa dự án"""
    from app import load_json, save_json
    
    title = request.form.get('title')
    category = request.form.get('category')
    description = request.form.get('description')
    link = request.form.get('link')
    project_type = request.form.get('type')
    
    projects_data = load_json('projects.json')
    projects = projects_data.get('projects', [])
    
    project = next((p for p in projects if p['id'] == project_id), None)
    
    if not project:
        flash('Dự án không tồn tại', 'danger')
        return redirect(url_for('admin_projects'))
    
    project['title'] = title
    project['category'] = category
    project['description'] = description
    project['link'] = link
    project['type'] = project_type
    project['required_otp'] = project_type == 'private'
    project['updated_at'] = datetime.now().isoformat()
    
    save_json('projects.json', projects_data)
    
    flash(f'Đã cập nhật dự án "{title}" thành công!', 'success')
    return redirect(url_for('admin_projects'))

# ==================== QUẢN LÝ OTP ====================

def admin_otps():
    """Trang quản lý OTP"""
    from app import load_json
    
    otps_data = load_json('otps.json')
    otps = otps_data.get('otps', [])
    
    projects_data = load_json('projects.json')
    projects = projects_data.get('projects', [])
    
    users_data = load_json('users.json')
    users = users_data.get('users', [])
    
    private_projects = [p for p in projects if p.get('required_otp')]
    normal_users = [u for u in users if u.get('role') == 'user']
    
    otps = sorted(otps, key=lambda x: x.get('created_at', ''), reverse=True)
    
    for otp in otps:
        project = next((p for p in projects if p['id'] == otp.get('project_id')), None)
        otp['project_name'] = project['title'] if project else 'N/A'
        
        user = next((u for u in users if u['id'] == otp.get('created_for_user')), None)
        otp['user_name'] = user['username'] if user else 'N/A'
    
    return render_template('admin_otps.html', 
                         otps=otps, 
                         private_projects=private_projects,
                         users=normal_users)

def admin_generate_otp():
    """Tạo mã OTP mới"""
    from app import load_json, save_json, generate_otp
    
    project_id = request.form.get('project_id')
    user_id = request.form.get('user_id')
    
    if not all([project_id, user_id]):
        flash('Vui lòng chọn đầy đủ dự án và người dùng', 'warning')
        return redirect(url_for('admin_otps'))
    
    projects_data = load_json('projects.json')
    project = next((p for p in projects_data.get('projects', []) if p['id'] == project_id), None)
    
    users_data = load_json('users.json')
    user = next((u for u in users_data.get('users', []) if u['id'] == user_id), None)
    
    if not project or not user:
        flash('Dự án hoặc người dùng không tồn tại', 'danger')
        return redirect(url_for('admin_otps'))
    
    otps_data = load_json('otps.json')
    otps = otps_data.get('otps', [])
    
    otp_code = generate_otp()
    otp_id = 'otp_' + secrets.token_hex(8)
    
    new_otp = {
        'id': otp_id,
        'code': otp_code,
        'project_id': project_id,
        'created_for_user': user_id,
        'is_used': False,
        'created_at': datetime.now().isoformat(),
        'used_at': None,
        'used_by': None
    }
    
    otps.append(new_otp)
    otps_data['otps'] = otps
    save_json('otps.json', otps_data)
    
    flash(f'Đã tạo mã OTP "{otp_code}" cho user "{user["username"]}" - Dự án "{project["title"]}"', 'success')
    return redirect(url_for('admin_otps'))

def admin_delete_otp(otp_id):
    """Xóa OTP"""
    from app import load_json, save_json
    
    otps_data = load_json('otps.json')
    otps = otps_data.get('otps', [])
    
    otp = next((o for o in otps if o['id'] == otp_id), None)
    
    if not otp:
        return jsonify({'success': False, 'message': 'OTP không tồn tại'})
    
    otps = [o for o in otps if o['id'] != otp_id]
    otps_data['otps'] = otps
    save_json('otps.json', otps_data)
    
    return jsonify({'success': True, 'message': f'Đã xóa mã OTP "{otp["code"]}"'})

# ==================== API ENDPOINTS ====================

def api_admin_stats():
    """API lấy thống kê cho biểu đồ"""
    from app import load_json
    from collections import defaultdict
    
    users_data = load_json('users.json')
    projects_data = load_json('projects.json')
    otps_data = load_json('otps.json')
    
    users = users_data.get('users', [])
    projects = projects_data.get('projects', [])
    otps = otps_data.get('otps', [])
    
    users_by_month = defaultdict(int)
    
    for user in users:
        if user.get('role') == 'user':
            created_date = user.get('created_at', '')
            if created_date:
                month = created_date[:7]
                users_by_month[month] += 1
    
    return jsonify({
        'total_users': len([u for u in users if u['role'] == 'user']),
        'total_projects': len(projects),
        'total_otps': len(otps),
        'users_by_month': dict(users_by_month),
        'projects_by_category': {
            'templates': len([p for p in projects if p.get('category') == 'templates']),
            'chatbot': len([p for p in projects if p.get('category') == 'chatbot']),
            'computer_vision': len([p for p in projects if p.get('category') == 'computer_vision'])
        }
    })

# ==================== REGISTER ROUTES ====================

def register_admin_routes(app):
    """Đăng ký tất cả admin routes với app"""
    from app import admin_required
    
    # Dashboard
    app.add_url_rule('/admin/dashboard', 'admin_dashboard', 
                     admin_required(admin_dashboard), methods=['GET'])
    
    # Projects
    app.add_url_rule('/admin/projects', 'admin_projects', 
                     admin_required(admin_projects), methods=['GET'])
    app.add_url_rule('/admin/projects/add', 'admin_add_project', 
                     admin_required(admin_add_project), methods=['POST'])
    app.add_url_rule('/admin/projects/delete/<project_id>', 'admin_delete_project', 
                     admin_required(admin_delete_project), methods=['POST'])
    app.add_url_rule('/admin/projects/edit/<project_id>', 'admin_edit_project', 
                     admin_required(admin_edit_project), methods=['POST'])
    
    # OTPs
    app.add_url_rule('/admin/otps', 'admin_otps', 
                     admin_required(admin_otps), methods=['GET'])
    app.add_url_rule('/admin/otps/generate', 'admin_generate_otp', 
                     admin_required(admin_generate_otp), methods=['POST'])
    app.add_url_rule('/admin/otps/delete/<otp_id>', 'admin_delete_otp', 
                     admin_required(admin_delete_otp), methods=['POST'])
    
    # API
    app.add_url_rule('/api/admin/stats', 'api_admin_stats', 
                     admin_required(api_admin_stats), methods=['GET'])