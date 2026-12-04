# راهنمای سریع نصب و اجرا

## 📥 دانلود فایل‌ها

فایل‌های اصلی اتوماسیون:

```bash
# دانلود همه فایل‌های اسکریپت
wget https://raw.githubusercontent.com/mortezakaremi42-creator/AI-Business-Automation/arena/35e16179-ai-business-automation/karimi-ai-commerce/scripts/main.py
wget https://raw.githubusercontent.com/mortezakaremi42-creator/AI-Business-Automation/arena/35e16179-ai-business-automation/karimi-ai-commerce/scripts/requirements.txt
wget https://raw.githubusercontent.com/mortezakaremi42-creator/AI-Business-Automation/arena/35e16179-ai-business-automation/karimi-ai-commerce/scripts/.env.example

# دانلود Scraper
mkdir -p scraper
wget -P scraper/ https://raw.githubusercontent.com/mortezakaremi42-creator/AI-Business-Automation/arena/35e16179-ai-business-automation/karimi-ai-commerce/scripts/scraper/divar_scraper.py

# دانلود Analyzer
mkdir -p analyzer
wget -P analyzer/ https://raw.githubusercontent.com/mortezakaremi42-creator/AI-Business-Automation/arena/35e16179-ai-business-automation/karimi-ai-commerce/scripts/analyzer/product_analyzer.py

# دانلود Reporter
mkdir -p reporter
wget -P reporter/ https://raw.githubusercontent.com/mortezakaremi42-creator/AI-Business-Automation/arena/35e16179-ai-business-automation/karimi-ai-commerce/scripts/reporter/report_generator.py
```

## 🚀 نصب و اجرا (۳ مرحله ساده)

### مرحله ۱: نصب پکیج‌ها
```bash
pip install -r requirements.txt
```

### مرحله ۲: تنظیم فایل .env
```bash
cp .env.example .env
nano .env  # یا هر ویرایشگر دیگه
```

حداقل این موارد رو تنظیم کنید:
```env
MIN_AD_COUNT=5
MIN_PROFIT_MARGIN=30000
MAX_PRICE=100000000
```

### مرحله ۳: اجرا
```bash
python main.py run
```

## 📊 خروجی

بعد از اجرا، این فایل‌ها تولید می‌شن:
- `data/divar_products_*.csv` - داده‌های خام
- `data/analyses_*.json` - تحلیل‌ها
- `data/weekly_report_*.txt` - گزارش هفتگی

## ⏰ اجرای خودکار هفتگی

```bash
python main.py schedule
```

این دستور اسکریپت رو هر دوشنبه ساعت ۹ صبح اجرا می‌کنه.

## 🔗 ارسال به تلگرام (اختیاری)

1. از @BotFather یک ربات بسازید
2. توکن ربات رو بگیرید
3. از @userinfobot چت آیدی خودتون رو بگیرید
4. در `.env` تنظیم کنید:

```env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
```

## 📧 ارسال به ایمیل (اختیاری)

در `.env` تنظیم کنید:

```env
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
EMAIL_RECIPIENT=recipient@gmail.com
```

**نکته:** برای Gmail باید App Password بسازید.

## ❓ مشکلات رایج

### خطا در نصب پکیج‌ها
```bash
pip install --upgrade pip
pip install -r requirements.txt --user
```

### خطا در Scraping
- اتصال اینترنت رو چک کنید
- ممکنه دیوار IP شما رو بلاک کرده باشه

### خطا در ارسال تلگرام
- توکن ربات رو چک کنید
- چت آیدی رو چک کنید
- ربات رو در چت start کنید

## 📖 راهنمای کامل

برای راهنمای کامل‌تر، فایل `README.md` رو بخونید.
