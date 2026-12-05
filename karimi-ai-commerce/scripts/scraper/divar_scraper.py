"""
KARIMI AI COMMERCE - Divar Scraper
اسکرپر خودکار دیوار برای شناسایی محصولات پرتقاضا
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import time
from datetime import datetime
from urllib.parse import urljoin, unquote
import re

class DivarScraper:
    def __init__(self, base_url="https://divar.ir", city="tehran"):
        self.base_url = base_url
        self.city = city
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7',
        })
        
    def scrape_category(self, category, max_pages=3):
        """Scrape a specific category from Divar"""
        url = f"{self.base_url}/s/{self.city}/{category}"
        products = []
        
        print(f"🔍 Scraping category: {category}")
        
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all product cards
            product_cards = soup.find_all('a', href=True)
            
            for card in product_cards:
                href = card.get('href', '')
                if '/v/' in href:  # Product page
                    product = self._parse_product_card(card, href)
                    if product:
                        products.append(product)
            
            print(f"✅ Found {len(products)} products in {category}")
            
        except Exception as e:
            print(f"❌ Error scraping {category}: {e}")
        
        time.sleep(2)  # Respect rate limits
        return products
    
    def _parse_product_card(self, card, href):
        """Parse a product card from search results"""
        try:
            # Extract title
            title_elem = card.find('h2') or card.find('span')
            title = title_elem.get_text(strip=True) if title_elem else ""
            
            # Extract price
            price_text = card.get_text()
            price = self._extract_price(price_text)
            
            # Extract location
            location = self._extract_location(price_text)
            
            # Extract ad count (number in parentheses)
            ad_count = self._extract_ad_count(card.get_text())
            
            # Build full URL
            full_url = urljoin(self.base_url, href)
            
            return {
                'title': title,
                'price': price,
                'location': location,
                'ad_count': ad_count,
                'url': full_url,
                'scraped_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"⚠️ Error parsing product card: {e}")
            return None
    
    def _extract_price(self, text):
        """Extract price from text"""
        # Look for Persian numbers with تومان
        price_match = re.search(r'([\d,]+)\s*تومان', text)
        if price_match:
            price_str = price_match.group(1).replace(',', '')
            try:
                return int(price_str)
            except:
                return 0
        return 0
    
    def _extract_location(self, text):
        """Extract location from text"""
        # Look for "در" followed by location
        location_match = re.search(r'در\s+([^\d\n]+)', text)
        if location_match:
            return location_match.group(1).strip()
        return ""
    
    def _extract_ad_count(self, text):
        """Extract ad count from text"""
        # Look for numbers at the end
        count_match = re.search(r'(\d+)\s*$', text.strip())
        if count_match:
            return int(count_match.group(1))
        return 0
    
    def scrape_all_categories(self):
        """Scrape all relevant categories"""
        categories = [
            'home-kitchen',
            'digital-entertainment',
            'personal-items',
            'tools-industrial',
            'sports-leisure'
        ]
        
        all_products = []
        
        for category in categories:
            products = self.scrape_category(category)
            all_products.extend(products)
            time.sleep(3)  # Delay between categories
        
        return all_products
    
    def get_product_details(self, url):
        """Get detailed information about a specific product"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract detailed information
            details = {
                'url': url,
                'title': '',
                'price': 0,
                'description': '',
                'seller': '',
                'location': '',
                'images': [],
                'scraped_at': datetime.now().isoformat()
            }
            
            # Title
            title_elem = soup.find('h1')
            if title_elem:
                details['title'] = title_elem.get_text(strip=True)
            
            # Price
            price_elem = soup.find(string=re.compile(r'تومان'))
            if price_elem:
                details['price'] = self._extract_price(price_elem)
            
            # Description
            desc_elem = soup.find('div', class_='kt-description')
            if desc_elem:
                details['description'] = desc_elem.get_text(strip=True)
            
            # Seller
            seller_elem = soup.find('a', href=re.compile(r'/pro/'))
            if seller_elem:
                details['seller'] = seller_elem.get_text(strip=True)
            
            # Images
            img_elems = soup.find_all('img', src=re.compile(r'divarcdn'))
            details['images'] = [img.get('src') for img in img_elems]
            
            return details
            
        except Exception as e:
            print(f"❌ Error getting product details: {e}")
            return None
    
    def save_to_csv(self, products, filename):
        """Save products to CSV file"""
        if not products:
            print("⚠️ No products to save")
            return
        
        df = pd.DataFrame(products)
        
        # Add timestamp to filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{filename}_{timestamp}.csv"
        
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"✅ Saved {len(products)} products to {filename}")
        
        return filename
    
    def save_to_json(self, products, filename):
        """Save products to JSON file"""
        if not products:
            print("⚠️ No products to save")
            return
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{filename}_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Saved {len(products)} products to {filename}")
        
        return filename

if __name__ == "__main__":
    # Test scraper
    scraper = DivarScraper()
    
    print("🚀 Starting Divar scraper...")
    products = scraper.scrape_category('home-kitchen')
    
    if products:
        scraper.save_to_csv(products, 'data/divar_products')
        scraper.save_to_json(products, 'data/divar_products')
        
        print(f"\n📊 Scraped {len(products)} products")
        print("\nTop 5 products:")
        for i, product in enumerate(products[:5], 1):
            print(f"{i}. {product['title'][:50]}... - {product['price']:,} تومان")
    else:
        print("❌ No products scraped")
