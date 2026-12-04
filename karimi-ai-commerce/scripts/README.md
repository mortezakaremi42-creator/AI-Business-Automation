# KARIMI AI COMMERCE - سیستم اتوماسیون فروش

سیستم هوشمند شناسایی محصولات پرتقاضا از دیوار و تحلیل خودکار برای فروش آنلاین.

## ✨ ویژگی‌ها

- 🔍 **Scraping خودکار دیوار** - جمع‌آوری خودکار محصولات از دسته‌بندی‌های مختلف
- 📊 **تحلیل هوشمند** - امتیازدهی خودکار بر اساس تقاضا، رقابت و سود
- 📝 **گزارش هفتگی** - تولید خودکار گزارش و ارسال به تلگرام/ایمیل
- 🏆 **شناسایی فرصت‌ها** - پیدا کردن بهترین محصولات برای فروش

## 📋 پیش‌نیازها

- Python 3.8+
- pip (مدیریت پکیج‌های Python)

## 🚀 نصب و راه‌اندازی

### ۱. نصب پکیج‌ها

```bash
cd karimi-ai-commerce/scripts
pip install -r requirements.txt
```

### ۲. تنظیم متغیرهای محیطی

```bash
cp .env.example .env
nano .env  # یا ویرایشگر دلخواه
```

مقادیر زیر را تنظیم کنید:

```env
# تنظیمات Telegram (اختیاری)
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# تنظیمات Email (اختیاری)
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
EMAIL_RECIPIENT=recipient_email@gmail.com

# تنظیمات تحلیل
MIN_AD_COUNT=5
MIN_PROFIT_MARGIN=30000
MAX_PRICE=100000000
```

### ۳. اجرا

#### اجرای یکباره:

```bash
python main.py run
```

#### زمان‌بندی هفتگی (هر دوشنبه ساعت ۹ صبح):

```bash
python main.py schedule
```

#### تست scraper:

```bash
python main.py test
```

## 📁 ساختار پروژه

```
karimi-ai-commerce/
├── scripts/
│   ├── main.py                    # اسکریپت اصلی
│   ├── requirements.txt           # پکیج‌های مورد نیاز
│   ├── .env.example              # نمونه تنظیمات
│   ├── scraper/
│   │   └── divar_scraper.py      # Scraper دیوار
│   ├── analyzer/
│   │   └── product_analyzer.py   # تحلیل محصولات
│   ├── reporter/
│   │   └── report_generator.py   # تولید گزارش
│   └── data/                     # داده‌های ذخیره شده
├── products/                      # اطلاعات محصولات
├── content/                       # محتوای فروش
├── reports/                       # گزارش‌های هفتگی
└── README.md                      # این فایل
```

## 🔧 نحوه کار

### ۱. Scraping (divar_scraper.py)

- Scraping خودکار دسته‌بندی‌های مختلف دیوار
- استخراج عنوان، قیمت، مکان و تعداد آگهی
- ذخیره در CSV و JSON

### ۲. تحلیل (product_analyzer.py)

- امتیازدهی به هر محصول بر اساس:
  - **تقاضا** (۴۰٪): تعداد آگهی‌ها
  - **رقابت** (۳۰٪): تعداد رقبا
  - **سود** (۳۰٪): حاشیه سود تخمینی
- پیشنهاد خرید (بله / شاید / خیر)

### ۳. گزارش (report_generator.py)

- تولید گزارش هفتگی
- ارسال به تلگرام (اختیاری)
- ارسال به ایمیل (اختیاری)
- ذخیره در فایل متنی

## 📊 خروجی‌ها

### فایل‌های تولید شده:

- `data/divar_products_YYYYMMDD_HHMMSS.csv` - داده‌های خام
- `data/divar_products_YYYYMMDD_HHMMSS.json` - داده‌های خام (JSON)
- `data/analyses_YYYYMMDD_HHMMSS.json` - تحلیل‌ها
- `data/weekly_report_YYYYMMDD_HHMMSS.txt` - گزارش هفتگی
- `data/analysis_report.txt` - گزارش تحلیل

### نمونه گزارش:

```
🏆 KARIMI AI COMMERCE - گزارش هفتگی
📅 2026-10-19

📊 خلاصه:
• 150 محصول بررسی شد
• 12 محصول پیشنهاد شد

🔥 محصولات برتر:

1. تشک خوشخواب اویکو UYKU
   💰 100,000 تومان
   📊 14 آگهی
   ⭐ 7.2/10

2. مبل مینی‌مال تولیدی
   💰 45,000,000 تومان
   📊 11 آگهی
   ⭐ 7.2/10

...
```

## ⚙️ تنظیمات پیشرفته

### تغییر دسته‌بندی‌ها

در `divar_scraper.py`، لیست `categories` را ویرایش کنید:

```python
categories = [
    'home-kitchen',
    'digital-entertainment',
    'personal-items',
    # ... دسته‌بندی‌های دیگر
]
```

### تغییر معیارهای تحلیل

در `.env` مقادیر زیر را تنظیم کنید:

```env
MIN_AD_COUNT=5          # حداقل تعداد آگهی
MIN_PROFIT_MARGIN=30000 # حداقل حاشیه سود (تومان)
MAX_PRICE=100000000     # حداکثر قیمت (تومان)
```

## ⚠️ نکات مهم

1. **Rate Limiting**: اسکریپت به صورت خودکار بین درخواست‌ها تأخیر می‌اندازد
2. **Respect Robots.txt**: لطفاً به قوانین دیوار احترام بگذارید
3. **Data Privacy**: اطلاعات شخصی فروشندگان ذخیره نمی‌شود
4. **Legal Compliance**: قبل از استفاده تجاری، قوانین را بررسی کنید

## 🐛 رفع مشکلات

### خطا در Scraping

```bash
# بررسی اتصال اینترنت
ping divar.ir

# بررسی User-Agent
# در divar_scraper.py User-Agent را تغییر دهید
```

### خطا در ارسال تلگرام

```bash
# بررسی توکن ربات
# از @BotFather توکن جدید بگیرید

# بررسی Chat ID
# از @userinfobot استفاده کنید
```

### خطا در ارسال ایمیل

```bash
# برای Gmail:
# 1. فعال‌سازی 2-Step Verification
# 2. ایجاد App Password
# 3. استفاده از App Password در EMAIL_PASSWORD
```

## 📝 License

این پروژه برای استفاده شخصی است. لطفاً قبل از استفاده تجاری، قوانین دیوار را بررسی کنید.

## 🤝 مشارکت

پیشنهادات و بهبودها welcome هستند!

## 📞 پشتیبانی

در صورت مشکل، issue ایجاد کنید.

---

**ساخته شده با ❤️ برای KARIMI AI COMMERCE**
