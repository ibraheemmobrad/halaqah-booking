# نظام حجز أدوار الحلقة - Flask Version
# Halaqah Booking System - Flask Version

نظام متكامل لحجز أدوار الحلقات القرآنية مع واجهة إدارية وتكامل WhatsApp.

## المميزات الرئيسية

- **حجز تسلسلي**: يتم تعيين الأدوار تلقائياً بناءً على ترتيب الحجز
- **حساب الأوقات المتوقعة**: حساب تلقائي للوقت المتوقع لكل دور بناءً على المدة والاستراحات
- **واجهة إدارية**: لوحة تحكم شاملة لإدارة الحلقات والطلاب والرسائل
- **تكامل WhatsApp**: إرسال رسائل WhatsApp مباشرة دون استخدام API
- **إدارة الطلاب**: إضافة وتعديل وحذف الطلاب مع تحديد مدة التسميع
- **إدارة الحلقات**: إنشاء وتعديل وحذف الحلقات
- **الاستراحات**: إضافة استراحات وحساب تأثيرها على الأوقات المتوقعة
- **الإعدادات**: تخصيص إعدادات النظام

## المتطلبات

- Python 3.8+
- pip (مدير الحزم)
- SQLite (مدمج في Python)

## التثبيت المحلي

### 1. استنساخ المشروع
```bash
git clone <repository-url>
cd halaqah_flask
```

### 2. إنشاء بيئة افتراضية
```bash
python -m venv venv
source venv/bin/activate  # على Linux/Mac
# أو
venv\Scripts\activate  # على Windows
```

### 3. تثبيت المتطلبات
```bash
pip install -r requirements.txt
```

### 4. إعداد متغيرات البيئة
```bash
cp .env.example .env
# عدّل .env حسب احتياجاتك
```

### 5. إنشاء قاعدة البيانات
```bash
python run.py
# سيتم إنشاء قاعدة البيانات تلقائياً عند التشغيل الأول
```

### 6. تشغيل التطبيق
```bash
python run.py
```

التطبيق سيكون متاحاً على `http://localhost:5000`

## بيانات الدخول الافتراضية

- **المستخدم**: admin
- **كلمة المرور**: admin123

⚠️ **تنبيه أمني**: غيّر بيانات الدخول الافتراضية فوراً في بيئة الإنتاج

## هيكل المشروع

```
halaqah_flask/
├── app/
│   ├── __init__.py           # مصنع التطبيق
│   ├── models.py             # نماذج قاعدة البيانات
│   ├── utils.py              # دوال مساعدة
│   ├── routes_auth.py        # مسارات المصادقة
│   ├── routes_main.py        # المسارات الرئيسية
│   ├── routes_admin.py       # مسارات الإدارة
│   ├── routes_api.py         # مسارات API
│   ├── templates/            # قوالب HTML
│   └── static/               # ملفات ثابتة (CSS, JS)
├── config.py                 # إعدادات التطبيق
├── run.py                    # نقطة الدخول
├── requirements.txt          # المتطلبات
└── README.md                 # هذا الملف
```

## الاستخدام

### واجهة الحجز (للطلاب)
1. اذهب إلى الصفحة الرئيسية
2. اختر الطالب من القائمة المتاحة
3. انقر على "تأكيد الحجز"
4. سيتم تعيين الدور التالي تلقائياً

### لوحة الإدارة (للمدير)
1. سجّل الدخول بـ admin/admin123
2. اذهب إلى "لوحة التحكم"
3. أدِر الحلقات والطلاب والرسائل

### إرسال رسائل WhatsApp
1. اذهب إلى "الرسائل" في لوحة الإدارة
2. اختر الحلقة والقالب
3. اختر الطلاب
4. انقر على "إرسال"
5. ستظهر روابط WhatsApp مباشرة

## API Endpoints

### الحصول على أدوار الحلقة
```
GET /api/sessions/<session_id>/bookings
```

### الحصول على الطلاب المتاحين
```
GET /api/sessions/<session_id>/available-students
```

### إضافة استراحة
```
POST /api/sessions/<session_id>/add-break
Content-Type: application/json

{
    "start_time": "10:30",
    "duration": 15,
    "notes": "استراحة الشاي"
}
```

### إرسال رسائل WhatsApp
```
POST /api/send-whatsapp
Content-Type: application/json

{
    "type": "individual",
    "session_id": 1,
    "template_id": 1,
    "booking_ids": [1, 2, 3]
}
```

## النشر على الإنتاج

### على Heroku
```bash
# تثبيت Heroku CLI
# ثم:
heroku login
heroku create your-app-name
git push heroku main
```

### على PythonAnywhere
1. اذهب إلى https://www.pythonanywhere.com
2. اشترك في حساب جديد
3. حمّل الملفات
4. أضف Web app جديد
5. اختر Flask وPython 3.x

### على Render
1. اذهب إلى https://render.com
2. اشترك في حساب جديد
3. أنشئ Web Service جديد
4. ربط مستودع GitHub
5. اتبع التعليمات

## استكشاف الأخطاء

### خطأ: "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### خطأ: قاعدة البيانات مقفلة
```bash
rm halaqah.db
python run.py
```

### خطأ: رقم المنفذ مستخدم
```bash
python run.py --port 5001
```

## المساهمة

نرحب بالمساهمات! يرجى:
1. عمل Fork للمشروع
2. إنشاء فرع جديد
3. إرسال Pull Request

## الترخيص

هذا المشروع مرخص تحت MIT License

## التواصل

للأسئلة والاقتراحات، يرجى التواصل عبر:
- البريد الإلكتروني: support@example.com
- الموقع: https://example.com

---

تم التطوير بواسطة Manus AI
