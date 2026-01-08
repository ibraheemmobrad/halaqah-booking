from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.models import (
    db, Session, Booking, Student, Break, MessageTemplate, Setting, ActivityLog
)
from app.utils import (
    calculate_expected_time, get_next_order_number, format_date_arabic,
    format_time_arabic, sanitize_input, generate_whatsapp_link,
    generate_whatsapp_group_link, prepare_message, get_setting, update_setting
)
from datetime import datetime, date, time
import json

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def log_activity(action, details=None):
    """تسجيل النشاط"""
    log = ActivityLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        action=action,
        details=details,
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()


@admin_bp.before_request
@login_required
def check_admin():
    """التحقق من أن المستخدم مدير"""
    if current_user.role != 'admin':
        flash('ليس لديك صلاحيات كافية', 'danger')
        return redirect(url_for('main.index'))


@admin_bp.route('/dashboard')
def dashboard():
    """لوحة التحكم"""
    today = date.today()
    
    # إحصائيات
    total_students = Student.query.filter_by(active=True).count()
    active_sessions = Session.query.filter_by(status='active').count()
    today_sessions = Session.query.filter(Session.date == today).count()
    total_bookings = Booking.query.count()
    
    # الحلقات القادمة
    upcoming_sessions = Session.query.filter(
        Session.status.in_(['scheduled', 'active']),
        Session.date >= today
    ).order_by(Session.date, Session.start_time).limit(5).all()
    
    # الحلقة النشطة
    active_session = Session.query.filter_by(status='active').first()
    
    stats = {
        'total_students': total_students,
        'active_sessions': active_sessions,
        'today_sessions': today_sessions,
        'total_bookings': total_bookings
    }
    
    return render_template('admin/dashboard.html',
                         stats=stats,
                         upcoming_sessions=upcoming_sessions,
                         active_session=active_session)


@admin_bp.route('/sessions')
def sessions():
    """إدارة الحلقات"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    sessions = Session.query.order_by(
        Session.date.desc(),
        Session.start_time.desc()
    ).paginate(page=page, per_page=per_page)
    
    return render_template('admin/sessions.html', sessions=sessions)


@admin_bp.route('/session/new', methods=['GET', 'POST'])
def new_session():
    """إنشاء حلقة جديدة"""
    if request.method == 'POST':
        date_str = request.form.get('date')
        start_time_str = request.form.get('start_time')
        link = sanitize_input(request.form.get('link', ''))
        notes = sanitize_input(request.form.get('notes', ''))
        
        try:
            session_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            session_start_time = datetime.strptime(start_time_str, '%H:%M').time()
            
            session = Session(
                date=session_date,
                start_time=session_start_time,
                link=link,
                notes=notes,
                status='scheduled',
                created_by=current_user.id
            )
            
            db.session.add(session)
            db.session.commit()
            
            log_activity('إنشاء حلقة جديدة', f'التاريخ: {date_str}, الوقت: {start_time_str}')
            flash('تم إنشاء الحلقة بنجاح', 'success')
            return redirect(url_for('admin.session_detail', session_id=session.id))
        except Exception as e:
            flash(f'خطأ: {str(e)}', 'danger')
    
    return render_template('admin/new_session.html')


@admin_bp.route('/session/<int:session_id>')
def session_detail(session_id):
    """تفاصيل الحلقة"""
    session = Session.query.get_or_404(session_id)
    
    bookings = Booking.query.filter_by(session_id=session_id).order_by(
        Booking.order_number
    ).all()
    
    # إضافة معلومات الطالب والوقت المتوقع
    for booking in bookings:
        if not booking.expected_time:
            booking.expected_time = calculate_expected_time(session_id, booking.order_number)
    
    breaks = Break.query.filter_by(session_id=session_id).order_by(
        Break.start_time
    ).all()
    
    available_students = Student.query.filter(
        Student.active == True,
        ~Student.id.in_([b.student_id for b in bookings])
    ).order_by(Student.name).all()
    
    return render_template('admin/session_detail.html',
                         session=session,
                         bookings=bookings,
                         breaks=breaks,
                         available_students=available_students)


@admin_bp.route('/session/<int:session_id>/start', methods=['POST'])
def start_session(session_id):
    """بدء الحلقة"""
    session = Session.query.get_or_404(session_id)
    session.status = 'active'
    db.session.commit()
    
    log_activity('بدء حلقة', f'معرف الحلقة: {session_id}')
    flash('تم بدء الحلقة بنجاح', 'success')
    
    return redirect(url_for('admin.session_detail', session_id=session_id))


@admin_bp.route('/session/<int:session_id>/end', methods=['POST'])
def end_session(session_id):
    """إنهاء الحلقة"""
    session = Session.query.get_or_404(session_id)
    session.status = 'completed'
    session.end_time = datetime.now().time()
    db.session.commit()
    
    log_activity('إنهاء حلقة', f'معرف الحلقة: {session_id}')
    flash('تم إنهاء الحلقة بنجاح', 'success')
    
    return redirect(url_for('admin.session_detail', session_id=session_id))


@admin_bp.route('/session/<int:session_id>/delete', methods=['POST'])
def delete_session(session_id):
    """حذف الحلقة"""
    session = Session.query.get_or_404(session_id)
    db.session.delete(session)
    db.session.commit()
    
    log_activity('حذف حلقة', f'معرف الحلقة: {session_id}')
    flash('تم حذف الحلقة بنجاح', 'success')
    
    return redirect(url_for('admin.sessions'))


@admin_bp.route('/session/<int:session_id>/add-booking', methods=['POST'])
def add_booking(session_id):
    """إضافة حجز يدوي"""
    session = Session.query.get_or_404(session_id)
    
    student_id = request.form.get('student_id', type=int)
    student = Student.query.get_or_404(student_id)
    
    # التحقق من عدم وجود حجز سابق
    existing = Booking.query.filter_by(
        session_id=session_id,
        student_id=student_id
    ).first()
    
    if existing:
        flash('الطالب مسجل بالفعل في هذه الحلقة', 'danger')
        return redirect(url_for('admin.session_detail', session_id=session_id))
    
    order_number = get_next_order_number(session_id)
    expected_time = calculate_expected_time(session_id, order_number)
    
    booking = Booking(
        session_id=session_id,
        student_id=student_id,
        order_number=order_number,
        expected_time=expected_time,
        status='booked'
    )
    
    db.session.add(booking)
    db.session.commit()
    
    log_activity('إضافة حجز', f'الطالب: {student.name}, الحلقة: {session_id}')
    flash(f'تم إضافة {student.name} بنجاح', 'success')
    
    return redirect(url_for('admin.session_detail', session_id=session_id))


@admin_bp.route('/booking/<int:booking_id>/delete', methods=['POST'])
def delete_booking(booking_id):
    """حذف حجز"""
    booking = Booking.query.get_or_404(booking_id)
    session_id = booking.session_id
    
    db.session.delete(booking)
    db.session.commit()
    
    log_activity('حذف حجز', f'معرف الحجز: {booking_id}')
    flash('تم حذف الحجز بنجاح', 'success')
    
    return redirect(url_for('admin.session_detail', session_id=session_id))


@admin_bp.route('/booking/<int:booking_id>/status', methods=['POST'])
def update_booking_status(booking_id):
    """تحديث حالة الحجز"""
    booking = Booking.query.get_or_404(booking_id)
    session_id = booking.session_id
    
    new_status = request.form.get('status')
    if new_status in ['booked', 'completed', 'cancelled', 'absent']:
        booking.status = new_status
        db.session.commit()
        
        log_activity('تحديث حالة حجز', f'معرف الحجز: {booking_id}, الحالة: {new_status}')
        flash('تم تحديث حالة الحجز بنجاح', 'success')
    
    return redirect(url_for('admin.session_detail', session_id=session_id))


@admin_bp.route('/students')
def students():
    """إدارة الطلاب"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    students = Student.query.order_by(Student.name).paginate(
        page=page, per_page=per_page
    )
    
    return render_template('admin/students.html', students=students)


@admin_bp.route('/student/new', methods=['GET', 'POST'])
def new_student():
    """إضافة طالب جديد"""
    if request.method == 'POST':
        name = sanitize_input(request.form.get('name', ''))
        phone = sanitize_input(request.form.get('phone', ''))
        duration = request.form.get('duration', 10, type=int)
        notes = sanitize_input(request.form.get('notes', ''))
        
        if not name or not phone:
            flash('يرجى إدخال الاسم والهاتف', 'danger')
            return redirect(url_for('admin.new_student'))
        
        student = Student(
            name=name,
            phone=phone,
            average_duration=duration,
            notes=notes,
            active=True
        )
        
        db.session.add(student)
        db.session.commit()
        
        log_activity('إضافة طالب جديد', f'الاسم: {name}, الهاتف: {phone}')
        flash('تم إضافة الطالب بنجاح', 'success')
        return redirect(url_for('admin.students'))
    
    return render_template('admin/new_student.html')


@admin_bp.route('/student/<int:student_id>/edit', methods=['GET', 'POST'])
def edit_student(student_id):
    """تعديل بيانات الطالب"""
    student = Student.query.get_or_404(student_id)
    
    if request.method == 'POST':
        student.name = sanitize_input(request.form.get('name', ''))
        student.phone = sanitize_input(request.form.get('phone', ''))
        student.average_duration = request.form.get('duration', 10, type=int)
        student.notes = sanitize_input(request.form.get('notes', ''))
        
        db.session.commit()
        
        log_activity('تعديل بيانات طالب', f'معرف الطالب: {student_id}')
        flash('تم تحديث بيانات الطالب بنجاح', 'success')
        return redirect(url_for('admin.students'))
    
    return render_template('admin/edit_student.html', student=student)


@admin_bp.route('/student/<int:student_id>/delete', methods=['POST'])
def delete_student(student_id):
    """حذف الطالب"""
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    
    log_activity('حذف طالب', f'معرف الطالب: {student_id}')
    flash('تم حذف الطالب بنجاح', 'success')
    
    return redirect(url_for('admin.students'))


@admin_bp.route('/messages')
def messages():
    """صفحة الرسائل والتواصل"""
    sessions = Session.query.filter(
        Session.status.in_(['active', 'scheduled'])
    ).order_by(Session.date.desc(), Session.start_time.desc()).all()
    
    templates = MessageTemplate.query.all()
    
    return render_template('admin/messages.html',
                         sessions=sessions,
                         templates=templates)


@admin_bp.route('/api/send-whatsapp', methods=['POST'])
def send_whatsapp():
    """إرسال رسالة WhatsApp"""
    data = request.get_json()
    
    message_type = data.get('type')  # individual, group
    session_id = data.get('session_id')
    template_id = data.get('template_id')
    booking_ids = data.get('booking_ids', [])
    
    session = Session.query.get(session_id)
    template = MessageTemplate.query.get(template_id)
    
    if not session or not template:
        return jsonify({'success': False, 'message': 'بيانات غير صحيحة'}), 400
    
    links = []
    
    if message_type == 'individual':
        for booking_id in booking_ids:
            booking = Booking.query.get(booking_id)
            if booking:
                message = prepare_message(
                    template.content,
                    name=booking.student.name,
                    order_number=booking.order_number,
                    time=booking.expected_time.strftime('%H:%M') if booking.expected_time else '',
                    link=session.link or '',
                    date=format_date_arabic(session.date)
                )
                
                whatsapp_link = generate_whatsapp_link(booking.student.phone, message)
                links.append({
                    'student': booking.student.name,
                    'phone': booking.student.phone,
                    'link': whatsapp_link
                })
    
    elif message_type == 'group':
        # جمع رسالة المجموعة
        bookings = Booking.query.filter(
            Booking.session_id == session_id,
            Booking.id.in_(booking_ids)
        ).all()
        
        message = template.content
        message = message.replace('[الرابط]', session.link or '')
        message = message.replace('[التاريخ]', format_date_arabic(session.date))
        
        whatsapp_link = generate_whatsapp_group_link(message)
        links.append({
            'type': 'group',
            'link': whatsapp_link
        })
    
    log_activity('إرسال رسائل WhatsApp', f'النوع: {message_type}, الحلقة: {session_id}')
    
    return jsonify({
        'success': True,
        'message': 'تم إنشاء الروابط بنجاح',
        'links': links
    })


@admin_bp.route('/settings')
def settings():
    """إعدادات النظام"""
    settings_data = Setting.query.all()
    
    return render_template('admin/settings.html', settings=settings_data)


@admin_bp.route('/settings/update', methods=['POST'])
def update_settings():
    """تحديث الإعدادات"""
    for key, value in request.form.items():
        update_setting(key, value)
    
    log_activity('تحديث الإعدادات', 'تم تحديث إعدادات النظام')
    flash('تم تحديث الإعدادات بنجاح', 'success')
    
    return redirect(url_for('admin.settings'))
