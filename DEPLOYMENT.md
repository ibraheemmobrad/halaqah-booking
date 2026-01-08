# نظام حجز أدوار الحلقة - دليل النشر
# Halaqah Booking System - Deployment Guide

## نظرة عامة على خيارات النشر

يمكن نشر هذا التطبيق على عدة منصات استضافة مختلفة. اختر المنصة التي تناسب احتياجاتك:

| المنصة | التكلفة | المميزات | الصعوبة |
|--------|--------|---------|--------|
| Heroku | مجاني (مع قيود) | سهل جداً، لا يحتاج تكوين | سهل |
| PythonAnywhere | مجاني/مدفوع | واجهة ويب سهلة | سهل |
| Render | مجاني/مدفوع | سريع، موثوق | متوسط |
| Railway | مجاني/مدفوع | بسيط وقوي | متوسط |
| DigitalOcean | مدفوع | قوي وموثوق | متقدم |

---

## 1. النشر على Heroku (الأسهل)

### المتطلبات
- حساب Heroku مجاني: https://www.heroku.com
- Heroku CLI مثبت: https://devcenter.heroku.com/articles/heroku-cli

### خطوات النشر

#### الخطوة 1: تسجيل الدخول إلى Heroku
```bash
heroku login
```

#### الخطوة 2: إنشاء تطبيق جديد
```bash
heroku create your-app-name
```

#### الخطوة 3: تعيين متغيرات البيئة
```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key-here
```

#### الخطوة 4: نشر التطبيق
```bash
git push heroku main
```

#### الخطوة 5: إنشاء قاعدة البيانات
```bash
heroku run python
>>> from app import create_app
>>> app = create_app('production')
>>> exit()
```

#### الخطوة 6: فتح التطبيق
```bash
heroku open
```

### عرض السجلات
```bash
heroku logs --tail
```

---

## 2. النشر على PythonAnywhere

### المتطلبات
- حساب PythonAnywhere: https://www.pythonanywhere.com
- لا يحتاج أي برامج إضافية

### خطوات النشر

#### الخطوة 1: تسجيل الدخول
اذهب إلى https://www.pythonanywhere.com وسجل دخول

#### الخطوة 2: رفع الملفات
1. اذهب إلى "Files"
2. اضغط "Upload a file"
3. حمّل ملف ZIP للمشروع
4. استخرج الملفات

#### الخطوة 3: إنشاء Web App
1. اذهب إلى "Web"
2. اضغط "Add a new web app"
3. اختر "Python 3.11"
4. اختر "Flask"

#### الخطوة 4: تكوين WSGI
1. عدّل ملف WSGI
2. أشر إلى `run.py`

#### الخطوة 5: إعادة تحميل
1. اضغط "Reload"
2. افتح الرابط المعطى

---

## 3. النشر على Render

### المتطلبات
- حساب Render: https://render.com
- مستودع GitHub

### خطوات النشر

#### الخطوة 1: ربط GitHub
1. اذهب إلى https://render.com
2. اضغط "New +"
3. اختر "Web Service"
4. ربط مستودع GitHub

#### الخطوة 2: تكوين الخدمة
- **Name**: اسم التطبيق
- **Environment**: Python 3
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn run:app`

#### الخطوة 3: متغيرات البيئة
أضف في "Environment":
```
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
```

#### الخطوة 4: النشر
اضغط "Create Web Service"

---

## 4. النشر على Railway

### المتطلبات
- حساب Railway: https://railway.app
- مستودع GitHub

### خطوات النشر

#### الخطوة 1: إنشاء مشروع
1. اذهب إلى https://railway.app
2. اضغط "New Project"
3. اختر "Deploy from GitHub"

#### الخطوة 2: ربط المستودع
1. اختر المستودع
2. اختر الفرع الرئيسي

#### الخطوة 3: متغيرات البيئة
أضف:
```
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
```

#### الخطوة 4: النشر
سيتم النشر تلقائياً

---

## 5. النشر على DigitalOcean (متقدم)

### المتطلبات
- حساب DigitalOcean
- بطاقة ائتمان
- معرفة بـ Linux

### خطوات النشر

#### الخطوة 1: إنشاء Droplet
1. اذهب إلى https://www.digitalocean.com
2. أنشئ Droplet جديد
3. اختر Ubuntu 22.04
4. اختر حجم مناسب

#### الخطوة 2: الاتصال بـ SSH
```bash
ssh root@your-droplet-ip
```

#### الخطوة 3: تثبيت المتطلبات
```bash
apt update
apt install python3-pip python3-venv nginx
```

#### الخطوة 4: استنساخ المشروع
```bash
git clone your-repo-url
cd halaqah_flask
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### الخطوة 5: تكوين Gunicorn
```bash
pip install gunicorn
gunicorn run:app
```

#### الخطوة 6: تكوين Nginx
أنشئ ملف `/etc/nginx/sites-available/halaqah`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### الخطوة 7: تفعيل الموقع
```bash
ln -s /etc/nginx/sites-available/halaqah /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

---

## إعدادات الإنتاج المهمة

### 1. تغيير SECRET_KEY
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 2. تعطيل DEBUG
```
FLASK_ENV=production
FLASK_DEBUG=False
```

### 3. استخدام قاعدة بيانات قوية
بدلاً من SQLite، استخدم PostgreSQL:
```
pip install psycopg2-binary
DATABASE_URL=postgresql://user:password@host/dbname
```

### 4. إضافة SSL/HTTPS
على Heroku:
```bash
heroku certs:auto:enable
```

### 5. النسخ الاحتياطية
قم بعمل نسخ احتياطية منتظمة من قاعدة البيانات

---

## استكشاف الأخطاء

### خطأ: "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### خطأ: "Port already in use"
```bash
lsof -i :5000
kill -9 <PID>
```

### خطأ: "Database locked"
```bash
rm halaqah.db
# أعد تشغيل التطبيق
```

### خطأ: "Permission denied"
```bash
chmod +x run.py
```

---

## مراقبة التطبيق

### السجلات
```bash
# Heroku
heroku logs --tail

# SSH
tail -f /var/log/nginx/error.log
```

### الأداء
- استخدم أدوات مراقبة المنصة
- راقب استخدام الذاكرة والمعالج
- تحقق من سرعة الاستجابة

---

## تحديثات التطبيق

### تحديث الكود
```bash
git push heroku main
```

### تحديث المتطلبات
```bash
pip install -r requirements.txt
git add requirements.txt
git commit -m "Update dependencies"
git push heroku main
```

---

## الدعم والمساعدة

للمساعدة والدعم:
- تحقق من السجلات
- اقرأ التوثيق الرسمية للمنصة
- ابحث عن الخطأ على Google
- اطلب المساعدة من المجتمع

---

تم التطوير بواسطة Manus AI
