from flask import Flask
from flask_login import LoginManager
from config import config
from app.models import db, User

login_manager = LoginManager()

def create_app(config_name='development'):
    """إنشاء تطبيق Flask"""
    app = Flask(__name__)
    
    # تحميل الإعدادات
    app.config.from_object(config[config_name])
    
    # تهيئة قاعدة البيانات
    db.init_app(app)
    
    # تهيئة نظام تسجيل الدخول
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'يرجى تسجيل الدخول أولاً'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # تسجيل المخططات (Blueprints)
    from app.routes import auth_bp, main_bp, admin_bp, api_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)
    
    # إنشاء جداول قاعدة البيانات
    with app.app_context():
        db.create_all()
        init_default_data()
    
    return app


def init_default_data():
    """تهيئة البيانات الافتراضية"""
    from app.models import User, MessageTemplate, Setting
    
    # إنشاء مستخدم افتراضي إذا لم يكن موجوداً
    if User.query.filter_by(username='admin').first() is None:
        admin = User(
            username='admin',
            name='مدير النظام',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
    
    # إنشاء قوالب الرسائل الافتراضية
    if MessageTemplate.query.count() == 0:
        templates = [
            MessageTemplate(
                name='ترحيب',
                content='السلام عليكم [الاسم]، هذا رابط الحلقة: [الرابط]'
            ),
            MessageTemplate(
                name='تذكير',
                content='تذكير: دورك رقم [الدور] في الحلقة، الوقت المتوقع [الوقت]، الرابط: [الرابط]'
            ),
        ]
        db.session.add_all(templates)
    
    # إنشاء الإعدادات الافتراضية
    default_settings = {
        'site_title': 'نظام حجز أدوار الحلقة',
        'default_session_duration': '120',
        'default_student_duration': '10',
        'admin_password': 'admin123',
    }
    
    for key, value in default_settings.items():
        if Setting.query.filter_by(key=key).first() is None:
            setting = Setting(key=key, value=value)
            db.session.add(setting)
    
    db.session.commit()
