#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
تطبيق نظام حجز أدوار الحلقة
Halaqah Booking System
"""

import os
from app import create_app, db
from app.models import User, Student, Session, Booking, Break, MessageTemplate, Setting

# تحديد بيئة التطبيق
env = os.environ.get('FLASK_ENV', 'development')

# إنشاء التطبيق
app = create_app(env)

@app.shell_context_processor
def make_shell_context():
    """إضافة نماذج قاعدة البيانات إلى Flask shell"""
    return {
        'db': db,
        'User': User,
        'Student': Student,
        'Session': Session,
        'Booking': Booking,
        'Break': Break,
        'MessageTemplate': MessageTemplate,
        'Setting': Setting
    }

@app.errorhandler(404)
def not_found(error):
    """معالج خطأ 404"""
    return {'error': 'الصفحة غير موجودة'}, 404

@app.errorhandler(500)
def internal_error(error):
    """معالج خطأ 500"""
    db.session.rollback()
    return {'error': 'حدث خطأ في الخادم'}, 500

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=(env == 'development')
    )
