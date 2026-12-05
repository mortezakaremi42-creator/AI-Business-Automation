"""
KARIMI AI COMMERCE - Report Generator
تولید گزارش هفتگی و ارسال به تلگرام/ایمیل
"""

import json
import os
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class ReportGenerator:
    def __init__(self):
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')
        self.email_recipient = os.getenv('EMAIL_RECIPIENT')
    
    def generate_weekly_report(self, analyses, top_n=10):
        """Generate weekly report"""
        report = []
        
        report.append("🏆 KARIMI AI COMMERCE - گزارش هفتگی")
        report.append(f"📅 {datetime.now().strftime('%Y-%m-%d')}")
        report.append("")
        
        # Summary
        total = len(analyses)
        recommended = sum(1 for a in analyses if a['recommendation'] == 'بله')
        
        report.append(f"📊 خلاصه:")
        report.append(f"• {total} محصول بررسی شد")
        report.append(f"• {recommended} محصول پیشنهاد شد")
        report.append("")
        
        # Top products
        sorted_analyses = sorted(analyses, key=lambda x: x['score'], reverse=True)
        top_products = sorted_analyses[:top_n]
        
        report.append("🔥 محصولات برتر:")
        report.append("")
        
        for i, analysis in enumerate(top_products, 1):
            product = analysis['product']
            report.append(f"{i}. {product.get('title', 'نامشخص')[:50]}")
            report.append(f"   💰 {product.get('price', 0):,} تومان")
            report.append(f"   📊 {product.get('ad_count', 0)} آگهی")
            report.append(f"   ⭐ {analysis['score']:.1f}/10")
            report.append("")
        
        return "\n".join(report)
    
    def send_telegram(self, message):
        """Send report to Telegram"""
        if not self.telegram_token or not self.telegram_chat_id:
            print("⚠️ Telegram credentials not configured")
            return False
        
        try:
            import requests
            
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, data=data)
            
            if response.status_code == 200:
                print("✅ Report sent to Telegram")
                return True
            else:
                print(f"❌ Failed to send to Telegram: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending to Telegram: {e}")
            return False
    
    def send_email(self, subject, message):
        """Send report via email"""
        if not self.email_address or not self.email_password:
            print("⚠️ Email credentials not configured")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = self.email_recipient
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain', 'utf-8'))
            
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(self.email_address, self.email_password)
            server.send_message(msg)
            server.quit()
            
            print("✅ Report sent via email")
            return True
            
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return False
    
    def save_report(self, report, filename):
        """Save report to file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{filename}_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ Report saved to {filename}")
        return filename

if __name__ == "__main__":
    # Test report generator
    generator = ReportGenerator()
    
    print("📝 Loading analyses...")
    try:
        # Find latest analyses file
        import glob
        json_files = glob.glob('data/analyses_*.json')
        if not json_files:
            print("❌ No analyses files found")
            exit(1)
        
        latest_file = max(json_files)
        print(f"📂 Loading from: {latest_file}")
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            analyses = json.load(f)
        
        # Generate report
        report = generator.generate_weekly_report(analyses)
        print(report)
        
        # Save report
        generator.save_report(report, 'data/weekly_report')
        
        # Try to send (if configured)
        generator.send_telegram(report)
        generator.send_email("KARIMI AI COMMERCE - گزارش هفتگی", report)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
