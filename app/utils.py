from datetime import datetime, time, timedelta
from app.models import db, Booking, Break, Session, Setting
import re

# ============ وظائف التاريخ والوقت ============

def format_date(date_obj):
    """تنسيق التاريخ"""
    if isinstance(date_obj, str):
        date_obj = datetime.strptime(date_obj, '%Y-%m-%d').date()
    return date_obj.strftime('%Y-%m-%d')


def format_time(time_obj):
    """تنسيق الوقت"""
    if isinstance(time_obj, str):
        return time_obj
    return time_obj.strftime('%H:%M')


def format_datetime(dt):
    """تنسيق التاريخ والوقت"""
    if isinstance(dt, str):
        return dt
    return dt.strftime('%Y-%m-%d %H:%M')


def format_date_arabic(date_obj):
    """تحويل التاريخ إلى الصيغة العربية"""
    if isinstance(date_obj, str):
        date_obj = datetime.strptime(date_obj, '%Y-%m-%d').date()
    
    months = [
        'يناير', 'فبراير', 'مارس', 'إبريل', 'مايو', 'يونيو',
        'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'
    ]
    
    days = [
        'الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'
    ]
    
    day_name = days[date_obj.weekday()]
    day_num = date_obj.day
    month_name = months[date_obj.month - 1]
    year = date_obj.year
    
    return f'{day_name} {day_num} {month_name} {year}'


def format_time_arabic(time_obj):
    """تحويل الوقت إلى الصيغة العربية"""
    if isinstance(time_obj, str):
        time_obj = datetime.strptime(time_obj, '%H:%M').time()
    
    hour = time_obj.hour
    minute = time_obj.minute
    ampm = 'ص' if hour < 12 else 'م'
    
    # تحويل الساعة إلى صيغة 12 ساعة
    if hour > 12:
        hour = hour - 12
    elif hour == 0:
        hour = 12
    
    return f'{hour}:{minute:02d} {ampm}'


# ============ وظائف حساب الوقت ============

def calculate_expected_time(session_id, order_number):
    """
    حساب الوقت المتوقع للدور
    """
    session = Session.query.get(session_id)
    if not session:
        return None
    
    # وقت بداية الحلقة
    session_datetime = datetime.combine(session.date, session.start_time)
    expected_time = session_datetime
    
    # الحصول على جميع الأدوار السابقة
    previous_bookings = Booking.query.filter(
        Booking.session_id == session_id,
        Booking.order_number < order_number
    ).order_by(Booking.order_number.asc()).all()
    
    # الحصول على الاستراحات
    breaks = Break.query.filter(
        Break.session_id == session_id
    ).order_by(Break.start_time.asc()).all()
    
    # حساب الوقت المتوقع
    for booking in previous_bookings:
        # إضافة مدة الدور السابق
        duration = booking.duration or booking.student.average_duration
        expected_time += timedelta(minutes=duration)
        
        # التحقق من الاستراحات
        for break_obj in breaks:
            break_datetime = datetime.combine(session.date, break_obj.start_time)
            
            # إذا كان وقت الاستراحة قد مر
            if break_datetime <= expected_time:
                expected_time += timedelta(minutes=break_obj.duration)
    
    return expected_time.time()


def get_next_order_number(session_id):
    """الحصول على رقم الدور التالي"""
    last_booking = Booking.query.filter(
        Booking.session_id == session_id
    ).order_by(Booking.order_number.desc()).first()
    
    return (last_booking.order_number + 1) if last_booking else 1


# ============ وظائف الحالة والألوان ============

def session_status_text(status):
    """تحويل حالة الحلقة إلى نص عربي"""
    status_map = {
        'scheduled': 'مجدولة',
        'active': 'نشطة',
        'completed': 'مكتملة',
        'cancelled': 'ملغاة'
    }
    return status_map.get(status, status)


def booking_status_text(status):
    """تحويل حالة الحجز إلى نص عربي"""
    status_map = {
        'booked': 'محجوز',
        'completed': 'مكتمل',
        'cancelled': 'ملغى',
        'absent': 'غائب'
    }
    return status_map.get(status, status)


def session_status_color(status):
    """الحصول على لون حالة الحلقة"""
    color_map = {
        'scheduled': 'info',
        'active': 'success',
        'completed': 'primary',
        'cancelled': 'danger'
    }
    return color_map.get(status, 'secondary')


def booking_status_color(status):
    """الحصول على لون حالة الحجز"""
    color_map = {
        'booked': 'info',
        'completed': 'success',
        'cancelled': 'danger',
        'absent': 'warning'
    }
    return color_map.get(status, 'secondary')


# ============ وظائف التحقق والتنظيف ============

def sanitize_input(value):
    """تنظيف المدخلات"""
    if isinstance(value, str):
        return value.strip()
    return value


def validate_date(date_str, date_format='%Y-%m-%d'):
    """التحقق من صحة التاريخ"""
    try:
        datetime.strptime(date_str, date_format)
        return True
    except ValueError:
        return False


def validate_time(time_str, time_format='%H:%M'):
    """التحقق من صحة الوقت"""
    try:
        datetime.strptime(time_str, time_format)
        return True
    except ValueError:
        return False


def format_phone_number(phone):
    """تحويل رقم الهاتف إلى صيغة دولية"""
    # إزالة جميع الأحرف غير الرقمية
    phone = re.sub(r'\D', '', phone)
    
    # إضافة رمز الدولة إذا لم يكن موجوداً
    if len(phone) == 9 and phone.startswith('5'):
        phone = '966' + phone
    elif len(phone) == 10 and phone.startswith('05'):
        phone = '966' + phone[1:]
    
    return phone


# ============ وظائف الإعدادات ============

def get_setting(key, default=None):
    """الحصول على إعداد محدد"""
    setting = Setting.query.filter_by(key=key).first()
    return setting.value if setting else default


def update_setting(key, value):
    """تحديث إعداد"""
    setting = Setting.query.filter_by(key=key).first()
    if setting:
        setting.value = value
    else:
        setting = Setting(key=key, value=value)
        db.session.add(setting)
    db.session.commit()


# ============ وظائف WhatsApp ============

def generate_whatsapp_link(phone, message):
    """إنشاء رابط WhatsApp"""
    # تنسيق رقم الهاتف
    phone = format_phone_number(phone)
    
    # ترميز الرسالة
    import urllib.parse
    encoded_message = urllib.parse.quote(message)
    
    return f'https://wa.me/{phone}?text={encoded_message}'


def generate_whatsapp_group_link(message):
    """إنشاء رابط WhatsApp للمجموعة"""
    import urllib.parse
    encoded_message = urllib.parse.quote(message)
    return f'https://wa.me/?text={encoded_message}'


# ============ وظائف الرسائل ============

def prepare_message(template_content, **kwargs):
    """تحضير الرسالة من القالب"""
    message = template_content
    
    # استبدال المتغيرات
    replacements = {
        '[الاسم]': kwargs.get('name', ''),
        '[الدور]': str(kwargs.get('order_number', '')),
        '[الوقت]': kwargs.get('time', ''),
        '[الرابط]': kwargs.get('link', ''),
        '[التاريخ]': kwargs.get('date', ''),
    }
    
    for placeholder, value in replacements.items():
        message = message.replace(placeholder, value)
    
    return message
