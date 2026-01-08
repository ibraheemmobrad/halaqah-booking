#!/bin/bash

# نظام حجز أدوار الحلقة - سكريبت النشر
# Halaqah Booking System - Deployment Script

echo "=========================================="
echo "نظام حجز أدوار الحلقة - سكريبت النشر"
echo "Halaqah Booking System - Deployment Script"
echo "=========================================="
echo ""

# تثبيت المتطلبات
echo "📦 تثبيت المتطلبات..."
pip install -r requirements.txt

# إنشاء قاعدة البيانات
echo ""
echo "🗄️ إعداد قاعدة البيانات..."
python3 << 'EOF'
from app import create_app
from app.models import db

app = create_app('production')
with app.app_context():
    db.create_all()
    print("✓ تم إنشاء قاعدة البيانات بنجاح")
EOF

echo ""
echo "✅ تم إعداد التطبيق بنجاح!"
echo ""
echo "لتشغيل التطبيق محلياً:"
echo "  python run.py"
echo ""
echo "للنشر على Heroku:"
echo "  heroku create your-app-name"
echo "  git push heroku master"
echo ""
echo "للنشر على Render:"
echo "  1. اذهب إلى https://render.com"
echo "  2. ربط مستودع GitHub"
echo "  3. اختر Flask كـ Runtime"
echo ""
