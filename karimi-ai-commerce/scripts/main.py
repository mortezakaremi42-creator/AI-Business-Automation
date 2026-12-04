"""
KARIMI AI COMMERCE - Main Script
اسکریپت اصلی برای اجرای اتوماسیون
"""

import os
import sys
import schedule
import time
from datetime import datetime
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scraper.divar_scraper import DivarScraper
from analyzer.product_analyzer import ProductAnalyzer
from reporter.report_generator import ReportGenerator

# Load environment variables
load_dotenv()

class KarimiAICommerce:
    def __init__(self):
        self.scraper = DivarScraper()
        self.analyzer = ProductAnalyzer(
            min_ad_count=int(os.getenv('MIN_AD_COUNT', 5)),
            min_profit=int(os.getenv('MIN_PROFIT_MARGIN', 30000)),
            max_price=int(os.getenv('MAX_PRICE', 100000000))
        )
        self.reporter = ReportGenerator()
        
        # Create data directory if not exists
        os.makedirs('data', exist_ok=True)
    
    def run_scraping(self):
        """Run the scraping process"""
        print("\n" + "="*70)
        print(f"🚀 KARIMI AI COMMERCE - شروع اجرا")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70 + "\n")
        
        try:
            # Step 1: Scrape products
            print("📡 مرحله ۱: Scraping دیوار...")
            products = self.scraper.scrape_all_categories()
            
            if not products:
                print("❌ هیچ محصولی یافت نشد")
                return False
            
            print(f"✅ {len(products)} محصول یافت شد\n")
            
            # Save raw data
            csv_file = self.scraper.save_to_csv(products, 'data/divar_products')
            json_file = self.scraper.save_to_json(products, 'data/divar_products')
            
            # Step 2: Analyze products
            print("🔍 مرحله ۲: تحلیل محصولات...")
            import pandas as pd
            products_df = pd.DataFrame(products)
            analyses = self.analyzer.analyze_all_products(products_df)
            
            print(f"✅ {len(analyses)} محصول تحلیل شد\n")
            
            # Save analyses
            self.analyzer.save_analyses(analyses, 'data/analyses')
            
            # Step 3: Generate report
            print("📝 مرحله ۳: تولید گزارش...")
            report = self.reporter.generate_weekly_report(analyses)
            
            # Save report
            self.reporter.save_report(report, 'data/weekly_report')
            
            # Step 4: Send notifications
            print("\n📤 مرحله ۴: ارسال اعلان‌ها...")
            self.reporter.send_telegram(report)
            self.reporter.send_email(
                "KARIMI AI COMMERCE - گزارش هفتگی",
                report
            )
            
            print("\n" + "="*70)
            print("✅ اجرا با موفقیت پایان یافت")
            print("="*70 + "\n")
            
            return True
            
        except Exception as e:
            print(f"\n❌ خطا در اجرا: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def schedule_weekly(self):
        """Schedule weekly execution"""
        schedule.every().monday.at("09:00").do(self.run_scraping)
        
        print("⏰ زمان‌بندی هفتگی فعال شد")
        print("📅 اجرا: هر دوشنبه ساعت ۹ صبح")
        print("\nبرای توقف: Ctrl+C\n")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║   KARIMI AI COMMERCE - سیستم هوشمند فروش                 ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    commerce = KarimiAICommerce()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'run':
            # Run once
            commerce.run_scraping()
            
        elif command == 'schedule':
            # Schedule weekly
            commerce.schedule_weekly()
            
        elif command == 'test':
            # Test scraper only
            print("🧪 Test mode: Scraping only...")
            products = commerce.scraper.scrape_category('home-kitchen')
            if products:
                commerce.scraper.save_to_csv(products, 'data/test_products')
                print(f"✅ Scraped {len(products)} products")
        
        else:
            print("❌ دستور نامعتبر")
            print("\nاستفاده:")
            print("  python main.py run       - اجرای یکباره")
            print("  python main.py schedule  - زمان‌بندی هفتگی")
            print("  python main.py test      - تست scraper")
    else:
        # Default: run once
        commerce.run_scraping()

if __name__ == "__main__":
    main()
