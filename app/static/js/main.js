/**
 * نظام حجز أدوار الحلقة - JavaScript Utilities
 * Halaqah Booking System - JavaScript Utilities
 */

// Utility Functions
const Utils = {
    /**
     * عرض رسالة نجاح
     */
    showSuccess: function(message) {
        this.showAlert(message, 'success');
    },

    /**
     * عرض رسالة خطأ
     */
    showError: function(message) {
        this.showAlert(message, 'danger');
    },

    /**
     * عرض رسالة تنبيه
     */
    showWarning: function(message) {
        this.showAlert(message, 'warning');
    },

    /**
     * عرض رسالة معلومات
     */
    showInfo: function(message) {
        this.showAlert(message, 'info');
    },

    /**
     * عرض تنبيه
     */
    showAlert: function(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.role = 'alert';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        const container = document.querySelector('main') || document.body;
        container.insertBefore(alertDiv, container.firstChild);
        
        // إزالة التنبيه بعد 5 ثوان
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    },

    /**
     * تحويل التاريخ إلى صيغة معينة
     */
    formatDate: function(date, format = 'YYYY-MM-DD') {
        if (typeof date === 'string') {
            date = new Date(date);
        }
        
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        const hours = String(date.getHours()).padStart(2, '0');
        const minutes = String(date.getMinutes()).padStart(2, '0');
        
        return format
            .replace('YYYY', year)
            .replace('MM', month)
            .replace('DD', day)
            .replace('HH', hours)
            .replace('mm', minutes);
    },

    /**
     * تحويل الوقت إلى صيغة 12 ساعة
     */
    formatTime12: function(time) {
        if (typeof time === 'string') {
            const [hours, minutes] = time.split(':');
            const hour = parseInt(hours);
            const ampm = hour >= 12 ? 'م' : 'ص';
            const hour12 = hour % 12 || 12;
            return `${hour12}:${minutes} ${ampm}`;
        }
        return time;
    },

    /**
     * التحقق من صحة البريد الإلكتروني
     */
    validateEmail: function(email) {
        const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return regex.test(email);
    },

    /**
     * التحقق من صحة رقم الهاتف
     */
    validatePhone: function(phone) {
        const regex = /^[\d\s\-\+\(\)]+$/;
        return regex.test(phone) && phone.replace(/\D/g, '').length >= 9;
    },

    /**
     * تحميل البيانات عبر AJAX
     */
    fetchData: async function(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Fetch error:', error);
            throw error;
        }
    },

    /**
     * إرسال بيانات عبر AJAX
     */
    postData: async function(url, data = {}) {
        return this.fetchData(url, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },

    /**
     * تحويل الكائن إلى معاملات URL
     */
    objectToParams: function(obj) {
        return Object.keys(obj)
            .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(obj[key])}`)
            .join('&');
    },

    /**
     * تأخير التنفيذ
     */
    delay: function(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
};

// Document Ready
document.addEventListener('DOMContentLoaded', function() {
    // تفعيل Tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // تفعيل Popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
});

// Export for use in other scripts
window.Utils = Utils;
