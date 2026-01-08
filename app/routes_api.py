from flask import Blueprint, request, jsonify
from app.models import db, Session, Booking, Student, Break
from app.utils import calculate_expected_time, get_next_order_number
from datetime import datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/sessions/<int:session_id>/bookings', methods=['GET'])
def get_session_bookings(session_id):
    """الحصول على أدوار الحلقة"""
    bookings = Booking.query.filter_by(session_id=session_id).order_by(
        Booking.order_number
    ).all()
    
    bookings_data = []
    for booking in bookings:
        if not booking.expected_time:
            booking.expected_time = calculate_expected_time(session_id, booking.order_number)
        
        bookings_data.append({
            'id': booking.id,
            'order_number': booking.order_number,
            'student_name': booking.student.name,
            'student_phone': booking.student.phone,
            'expected_time': booking.expected_time.strftime('%H:%M') if booking.expected_time else '',
            'status': booking.status,
            'duration': booking.duration or booking.student.average_duration
        })
    
    return jsonify(bookings_data)


@api_bp.route('/sessions/<int:session_id>/available-students', methods=['GET'])
def get_available_students(session_id):
    """الحصول على الطلاب المتاحين للحجز"""
    booked_students = db.session.query(Booking.student_id).filter(
        Booking.session_id == session_id
    ).all()
    
    booked_ids = [s[0] for s in booked_students]
    
    available = Student.query.filter(
        Student.active == True,
        ~Student.id.in_(booked_ids) if booked_ids else True
    ).order_by(Student.name).all()
    
    students_data = [
        {'id': s.id, 'name': s.name, 'phone': s.phone, 'duration': s.average_duration}
        for s in available
    ]
    
    return jsonify(students_data)


@api_bp.route('/sessions/<int:session_id>/breaks', methods=['GET'])
def get_session_breaks(session_id):
    """الحصول على استراحات الحلقة"""
    breaks = Break.query.filter_by(session_id=session_id).order_by(
        Break.start_time
    ).all()
    
    breaks_data = [
        {
            'id': b.id,
            'start_time': b.start_time.strftime('%H:%M'),
            'duration': b.duration,
            'notes': b.notes
        }
        for b in breaks
    ]
    
    return jsonify(breaks_data)


@api_bp.route('/sessions/<int:session_id>/add-break', methods=['POST'])
def add_break(session_id):
    """إضافة استراحة"""
    data = request.get_json()
    
    session = Session.query.get(session_id)
    if not session:
        return jsonify({'success': False, 'message': 'الحلقة غير موجودة'}), 404
    
    try:
        start_time = datetime.strptime(data.get('start_time'), '%H:%M').time()
        duration = int(data.get('duration', 10))
        notes = data.get('notes', '')
        
        break_obj = Break(
            session_id=session_id,
            start_time=start_time,
            duration=duration,
            notes=notes
        )
        
        db.session.add(break_obj)
        db.session.commit()
        
        # إعادة حساب الأوقات المتوقعة لجميع الأدوار
        bookings = Booking.query.filter_by(session_id=session_id).all()
        for booking in bookings:
            booking.expected_time = calculate_expected_time(session_id, booking.order_number)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم إضافة الاستراحة بنجاح',
            'break': {
                'id': break_obj.id,
                'start_time': break_obj.start_time.strftime('%H:%M'),
                'duration': break_obj.duration
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400


@api_bp.route('/breaks/<int:break_id>/delete', methods=['POST'])
def delete_break(break_id):
    """حذف استراحة"""
    break_obj = Break.query.get(break_id)
    
    if not break_obj:
        return jsonify({'success': False, 'message': 'الاستراحة غير موجودة'}), 404
    
    session_id = break_obj.session_id
    
    db.session.delete(break_obj)
    db.session.commit()
    
    # إعادة حساب الأوقات المتوقعة
    bookings = Booking.query.filter_by(session_id=session_id).all()
    for booking in bookings:
        booking.expected_time = calculate_expected_time(session_id, booking.order_number)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'تم حذف الاستراحة بنجاح'})


@api_bp.route('/bookings/<int:booking_id>/duration', methods=['POST'])
def update_booking_duration(booking_id):
    """تحديث مدة الحجز"""
    data = request.get_json()
    
    booking = Booking.query.get(booking_id)
    if not booking:
        return jsonify({'success': False, 'message': 'الحجز غير موجود'}), 404
    
    try:
        duration = int(data.get('duration', 0))
        booking.duration = duration
        db.session.commit()
        
        # إعادة حساب الأوقات المتوقعة للأدوار التالية
        session_id = booking.session_id
        bookings = Booking.query.filter(
            Booking.session_id == session_id,
            Booking.order_number >= booking.order_number
        ).all()
        
        for b in bookings:
            b.expected_time = calculate_expected_time(session_id, b.order_number)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'تم تحديث المدة بنجاح'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400
