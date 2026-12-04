"""
KARIMI AI COMMERCE - Product Analyzer
تحلیل خودکار محصولات برای شناسایی فرصت‌های فروش
"""

import pandas as pd
import json
from datetime import datetime

class ProductAnalyzer:
    def __init__(self, min_ad_count=5, min_profit=30000, max_price=100000000):
        self.min_ad_count = min_ad_count
        self.min_profit = min_profit
        self.max_price = max_price
        
    def load_products(self, filename):
        """Load products from CSV or JSON"""
        if filename.endswith('.csv'):
            return pd.read_csv(filename)
        elif filename.endswith('.json'):
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return pd.DataFrame(data)
        else:
            raise ValueError("Unsupported file format")
    
    def analyze_product(self, product):
        """Analyze a single product"""
        analysis = {
            'product': product,
            'score': 0,
            'demand_score': 0,
            'competition_score': 0,
            'profit_potential': 0,
            'recommendation': 'خیر',
            'reasons': []
        }
        
        # Demand score (based on ad count)
        ad_count = product.get('ad_count', 0)
        if ad_count >= 10:
            analysis['demand_score'] = 9
            analysis['reasons'].append(f"تقاضای بسیار بالا ({ad_count} آگهی)")
        elif ad_count >= 7:
            analysis['demand_score'] = 7
            analysis['reasons'].append(f"تقاضای بالا ({ad_count} آگهی)")
        elif ad_count >= 5:
            analysis['demand_score'] = 5
            analysis['reasons'].append(f"تقاضای متوسط ({ad_count} آگهی)")
        else:
            analysis['demand_score'] = 3
            analysis['reasons'].append(f"تقاضای کم ({ad_count} آگهی)")
        
        # Price analysis
        price = product.get('price', 0)
        if price > 0 and price <= self.max_price:
            analysis['profit_potential'] = price * 0.3  # 30% profit margin estimate
            analysis['reasons'].append(f"قیمت مناسب: {price:,} تومان")
        else:
            analysis['reasons'].append(f"قیمت نامناسب یا نامشخص")
        
        # Competition score (inverse of ad count - more ads = more competition)
        if ad_count >= 10:
            analysis['competition_score'] = 5  # High competition
        elif ad_count >= 5:
            analysis['competition_score'] = 7  # Medium competition
        else:
            analysis['competition_score'] = 9  # Low competition
        
        # Calculate overall score
        analysis['score'] = (
            analysis['demand_score'] * 0.4 +
            analysis['competition_score'] * 0.3 +
            min(analysis['profit_potential'] / 100000, 10) * 0.3
        )
        
        # Recommendation
        if analysis['score'] >= 7 and ad_count >= self.min_ad_count:
            analysis['recommendation'] = 'بله'
        elif analysis['score'] >= 5:
            analysis['recommendation'] = 'شاید'
        
        return analysis
    
    def analyze_all_products(self, products_df):
        """Analyze all products"""
        analyses = []
        
        for _, product in products_df.iterrows():
            product_dict = product.to_dict()
            analysis = self.analyze_product(product_dict)
            analyses.append(analysis)
        
        return analyses
    
    def get_top_products(self, analyses, top_n=10):
        """Get top N products based on score"""
        # Sort by score
        sorted_analyses = sorted(analyses, key=lambda x: x['score'], reverse=True)
        return sorted_analyses[:top_n]
    
    def generate_report(self, analyses, filename=None):
        """Generate analysis report"""
        report = []
        report.append("=" * 70)
        report.append("KARIMI AI COMMERCE - گزارش تحلیل محصولات")
        report.append(f"📅 تاریخ: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        report.append("=" * 70)
        report.append("")
        
        # Summary
        total_products = len(analyses)
        recommended = sum(1 for a in analyses if a['recommendation'] == 'بله')
        maybe = sum(1 for a in analyses if a['recommendation'] == 'شاید')
        
        report.append(f"📊 خلاصه:")
        report.append(f"- تعداد کل محصولات: {total_products}")
        report.append(f"- پیشنهاد خرید: {recommended}")
        report.append(f"- نیاز به بررسی: {maybe}")
        report.append(f"- عدم پیشنهاد: {total_products - recommended - maybe}")
        report.append("")
        
        # Top 10 products
        top_products = self.get_top_products(analyses, 10)
        
        report.append("🏆 ۱۰ محصول برتر:")
        report.append("-" * 70)
        
        for i, analysis in enumerate(top_products, 1):
            product = analysis['product']
            report.append(f"\n{i}. {product.get('title', 'نامشخص')[:60]}")
            report.append(f"   💰 قیمت: {product.get('price', 0):,} تومان")
            report.append(f"   📊 تعداد آگهی: {product.get('ad_count', 0)}")
            report.append(f"   ⭐ امتیاز: {analysis['score']:.1f}/10")
            report.append(f"   ✅ پیشنهاد: {analysis['recommendation']}")
            report.append(f"   🔗 لینک: {product.get('url', '')}")
            report.append(f"   💡 دلایل:")
            for reason in analysis['reasons'][:3]:
                report.append(f"      - {reason}")
        
        report.append("")
        report.append("=" * 70)
        
        report_text = "\n".join(report)
        
        # Save to file if filename provided
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report_text)
            print(f"✅ Report saved to {filename}")
        
        return report_text
    
    def save_analyses(self, analyses, filename):
        """Save analyses to JSON"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{filename}_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(analyses, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Saved {len(analyses)} analyses to {filename}")
        return filename

if __name__ == "__main__":
    # Test analyzer
    analyzer = ProductAnalyzer()
    
    print("🔍 Loading products...")
    try:
        # Find the latest CSV file
        import glob
        csv_files = glob.glob('data/divar_products_*.csv')
        if not csv_files:
            print("❌ No CSV files found in data/")
            exit(1)
        
        latest_file = max(csv_files)
        print(f"📂 Loading from: {latest_file}")
        
        products_df = analyzer.load_products(latest_file)
        
        print(f"📊 Analyzing {len(products_df)} products...")
        analyses = analyzer.analyze_all_products(products_df)
        
        # Generate report
        report = analyzer.generate_report(analyses, 'data/analysis_report.txt')
        print(report)
        
        # Save analyses
        analyzer.save_analyses(analyses, 'data/analyses')
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
