from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from app.models import db, Session, Booking, Student, Break
from app.utils import (
    calculate_expected_time, get_next_order_number, format_date_arabic,
    format_time_arabic, sanitize_input, get_setting
)
from datetime import datetime, date

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """الصفحة الرئيسية - واجهة الحجز"""
    # الحصول على الحلقة النشطة أو القادمة
    today = date.today()
    active_session = Session.query.filter(
        Session.status.in_(['active', 'scheduled']),
        Session.date >= today
    ).order_by(Session.date, Session.start_time).first()
    
    if not active_session:
        return render_template('main/no_session.html')
    
    # الحصول على الأدوار المحجوزة
    bookings = Booking.query.filter_by(session_id=active_session.id).order_by(
        Booking.order_number
    ).all()
    
    # إضافة معلومات الطالب والوقت المتوقع
    for booking in bookings:
        if not booking.expected_time:
            booking.expected_time = calculate_expected_time(active_session.id, booking.order_number)
    
    # الحصول على الطلاب المتاحين للحجز
    booked_student_ids = [b.student_id for b in bookings]
    available_students = Student.query.filter(
        Student.active == True,
        ~Student.id.in_(booked_student_ids) if booked_student_ids else True
    ).order_by(Student.name).all()
    
    return render_template('main/index.html',
                         session=active_session,
                         bookings=bookings,
                         available_students=available_students)


@main_bp.route('/api/book', methods=['POST'])
def book_slot():
    """حجز دور"""
    data = request.get_json()
    
    session_id = data.get('session_id')
    student_id = data.get('student_id')
    
    # التحقق من البيانات
    if not session_id or not student_id:
        return jsonify({'success': False, 'message': 'بيانات غير كاملة'}), 400
    
    session = Session.query.get(session_id)
    student = Student.query.get(student_id)
    
    if not session or not student:
        return jsonify({'success': False, 'message': 'الحلقة أو الطالب غير موجود'}), 404
    
    # التحقق من عدم وجود حجز سابق
    existing_booking = Booking.query.filter_by(
        session_id=session_id,
        student_id=student_id
    ).first()
    
    if existing_booking:
        return jsonify({'success': False, 'message': 'الطالب مسجل بالفعل في هذه الحلقة'}), 400
    
    # الحصول على رقم الدور التالي
    order_number = get_next_order_number(session_id)
    
    # حساب الوقت المتوقع
    expected_time = calculate_expected_time(session_id, order_number)
    
    # إنشاء الحجز
    booking = Booking(
        session_id=session_id,
        student_id=student_id,
        order_number=order_number,
        expected_time=expected_time,
        status='booked'
    )
    
    db.session.add(booking)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'تم حجز الدور رقم {order_number} بنجاح',
        'booking': {
            'id': booking.id,
            'order_number': booking.order_number,
            'student_name': student.name,
            'expected_time': booking.expected_time.strftime('%H:%M') if booking.expected_time else 'غير محدد'
        }
    })


@main_bp.route('/api/cancel-booking/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    """إلغاء حجز"""
    booking = Booking.query.get(booking_id)
    
    if not booking:
        return jsonify({'success': False, 'message': 'الحجز غير موجود'}), 404
    
    # حذف الحجز
    db.session.delete(booking)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'تم إلغاء الحجز بنجاح'})


@main_bp.route('/sessions')
def sessions_list():
    """قائمة الحلقات"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    sessions = Session.query.order_by(
        Session.date.desc(),
        Session.start_time.desc()
    ).paginate(page=page, per_page=per_page)
    
    return render_template('main/sessions_list.html', sessions=sessions)


@main_bp.route('/session/<int:session_id>')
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
    
    return render_template('main/session_detail.html',
                         session=session,
                         bookings=bookings,
                         breaks=breaks)
