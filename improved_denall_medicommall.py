#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올과 메디컴몰 개선 스크래퍼
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import time
import re

class ImprovedScraper:
    def __init__(self):
        """개선된 스크래퍼 초기화"""
        self.driver = None
        self.setup_driver()
        
    def setup_driver(self):
        """Edge WebDriver 설정"""
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # User-Agent 설정
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0")
        
        self.driver = webdriver.Edge(options=options)
        self.driver.implicitly_wait(10)
        
        # JavaScript 실행으로 자동화 감지 방지
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def search_denall_improved(self, material_name):
        """덴올 개선된 검색 (더 정확한 로그인 상태 확인)"""
        results = []
        try:
            print(f"=== 덴올 개선된 검색: {material_name} ===")
            
            # 덴올 포털로 이동
            self.driver.get("https://www.denall.com")
            time.sleep(3)
            
            # 로그인 상태 확인 (더 정확한 방법)
            logged_in = self.check_denall_login_status()
            
            if not logged_in:
                print("덴올: 로그인이 필요합니다.")
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '덴올',
                    'note': '덴올은 로그인이 필요한 서비스입니다. 현재는 로그인 방법을 찾지 못했습니다.'
                })
                return results
            
            # 로그인된 경우 검색 시도
            print("덴올: 로그인 상태 확인됨, 검색 시도...")
            
            # 덴올 쇼핑몰로 이동
            mall_url = "https://mall.denall.com"
            self.driver.get(mall_url)
            time.sleep(5)
            
            # 검색창 찾기 및 검색
            search_box = self.find_search_box()
            if search_box:
                search_box.clear()
                search_box.send_keys(material_name)
                search_box.send_keys(Keys.RETURN)
                time.sleep(5)
                
                # 검색 결과 파싱
                results = self.parse_denall_results()
            else:
                print("덴올: 검색창을 찾을 수 없습니다.")
            
        except Exception as e:
            print(f"덴올 검색 중 오류: {e}")
            
        return results
    
    def search_medicommall_improved(self, material_name):
        """메디컴몰 개선된 검색 (더 정확한 로그인 상태 확인)"""
        results = []
        try:
            print(f"=== 메디컴몰 개선된 검색: {material_name} ===")
            
            # 메디컴몰 메인으로 이동
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(3)
            
            # 로그인 상태 확인 (더 정확한 방법)
            logged_in = self.check_medicommall_login_status()
            
            if not logged_in:
                print("메디컴몰: 로그인이 필요합니다.")
                # 로그인 없이도 상품명은 가져올 수 있으므로 시도
                print("메디컴몰: 로그인 없이 상품명만 가져오기 시도...")
            
            # 검색창 찾기 및 검색
            search_box = self.find_search_box()
            if search_box:
                search_box.clear()
                search_box.send_keys(material_name)
                time.sleep(1)
                
                # 검색 버튼 클릭
                search_btn = self.find_search_button()
                if search_btn:
                    search_btn.click()
                    time.sleep(5)
                    
                    # 검색 결과 파싱
                    results = self.parse_medicommall_results(logged_in)
                else:
                    print("메디컴몰: 검색 버튼을 찾을 수 없습니다.")
            else:
                print("메디컴몰: 검색창을 찾을 수 없습니다.")
            
        except Exception as e:
            print(f"메디컴몰 검색 중 오류: {e}")
            
        return results
    
    def check_denall_login_status(self):
        """덴올 로그인 상태 확인"""
        try:
            # 다양한 로그인 상태 확인 방법
            page_source = self.driver.page_source
            
            # 로그인된 상태 표시
            login_indicators = [
                "로그아웃", "마이페이지", "회원정보", "주문내역",
                "logout", "mypage", "member", "order"
            ]
            
            for indicator in login_indicators:
                if indicator in page_source:
                    print(f"덴올: 로그인 상태 확인됨 ({indicator} 발견)")
                    return True
            
            # 로그인 링크가 있으면 로그아웃 상태
            login_links = [
                "로그인", "login", "회원가입", "signup"
            ]
            
            for link in login_links:
                if link in page_source:
                    print(f"덴올: 로그아웃 상태 확인됨 ({link} 발견)")
                    return False
            
            return False
            
        except Exception as e:
            print(f"덴올 로그인 상태 확인 오류: {e}")
            return False
    
    def check_medicommall_login_status(self):
        """메디컴몰 로그인 상태 확인"""
        try:
            # 다양한 로그인 상태 확인 방법
            page_source = self.driver.page_source
            
            # 로그인된 상태 표시
            login_indicators = [
                "로그아웃", "마이페이지", "회원정보", "주문내역",
                "logout", "mypage", "member", "order"
            ]
            
            for indicator in login_indicators:
                if indicator in page_source:
                    print(f"메디컴몰: 로그인 상태 확인됨 ({indicator} 발견)")
                    return True
            
            # 로그인 링크가 있으면 로그아웃 상태
            login_links = [
                "로그인", "login", "회원가입", "signup"
            ]
            
            for link in login_links:
                if link in page_source:
                    print(f"메디컴몰: 로그아웃 상태 확인됨 ({link} 발견)")
                    return False
            
            return False
            
        except Exception as e:
            print(f"메디컴몰 로그인 상태 확인 오류: {e}")
            return False
    
    def find_search_box(self):
        """검색창 찾기"""
        search_selectors = [
            "input[name='keyword']", "input[name='search']", "input[name='q']",
            "input[type='search']", "input[placeholder*='검색']",
            "#keyword", "#search", "#q", ".search", ".search-input"
        ]
        
        for selector in search_selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        print(f"검색창 발견: {selector}")
                        return element
            except:
                continue
        
        return None
    
    def find_search_button(self):
        """검색 버튼 찾기"""
        search_btn_selectors = [
            "input[type='submit']", "button[type='submit']",
            "input[value*='검색']", "button:contains('검색')",
            ".btn_search", "#btn_search", ".search_btn"
        ]
        
        for selector in search_btn_selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        print(f"검색 버튼 발견: {selector}")
                        return element
            except:
                continue
        
        return None
    
    def parse_denall_results(self):
        """덴올 검색 결과 파싱"""
        results = []
        try:
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 상품 컨테이너 찾기
            products = []
            container_selectors = [
                '.product-item', '.item', '.product', '.goods_item',
                'a[href*="product"]', '.search-result', '.item_list li',
                '[class*="product"]', '[class*="item"]'
            ]
            
            for selector in container_selectors:
                containers = soup.select(selector)
                if containers:
                    products = containers
                    print(f"덴올 상품 컨테이너 발견: {selector} - {len(containers)}개")
                    break
            
            if not products:
                print("덴올: 상품을 찾을 수 없습니다")
                return results
            
            # 상품 정보 추출
            for i, product in enumerate(products[:10]):
                try:
                    # 상품명 추출
                    name = self.extract_product_name(product)
                    
                    # 가격 추출
                    price = self.extract_product_price(product)
                    
                    # 링크 추출
                    link = self.extract_product_link(product)
                    
                    if name:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': '덴올',
                            'link': link
                        })
                        print(f"덴올 상품 {i+1}: {name} - {price:,}원")
                
                except Exception as e:
                    print(f"덴올 상품 {i+1} 파싱 실패: {e}")
                    continue
            
        except Exception as e:
            print(f"덴올 결과 파싱 오류: {e}")
        
        return results
    
    def parse_medicommall_results(self, logged_in):
        """메디컴몰 검색 결과 파싱"""
        results = []
        try:
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 상품 컨테이너 찾기
            products = []
            container_selectors = [
                'div.item-display li', 'li .space', 'div.space', 'li.space', 'div.item',
                'li.item', 'div.product', 'li.product', 'div.goods',
                'li.goods', 'div.list-item', 'li.list-item',
                'div[class*="item"]', 'li[class*="item"]',
                'div[class*="product"]', 'li[class*="product"]',
                'div[class*="goods"]', 'li[class*="goods"]',
                'ul li', 'ol li', 'div[class*="list"]'
            ]
            
            for selector in container_selectors:
                containers = soup.select(selector)
                if containers:
                    products = containers
                    print(f"메디컴몰 상품 컨테이너 발견: {selector} - {len(containers)}개")
                    break
            
            if not products:
                print("메디컴몰: 상품을 찾을 수 없습니다")
                return results
            
            # 상품 정보 추출
            for i, product in enumerate(products[:20]):
                try:
                    # 상품명 추출
                    name_elem = product.select_one('div.txt strong')
                    if not name_elem:
                        continue
                    
                    name = name_elem.get_text(strip=True)
                    if not name or len(name) < 2:
                        continue
                    
                    # 가격 추출
                    price = 0
                    price_text = None
                    
                    price_selectors = [
                        'div.price span.cost strong', 'div.price strong',
                        'div.price span.cost', 'div.price', 'span.cost strong',
                        'span.cost', 'div.price span', 'div.price em', 'div.price b'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                break
                    
                    if price_text:
                        if "회원가입" in price_text or "로그인" in price_text:
                            print(f"메디컴몰 로그인 필요 상품: {name}")
                            results.append({
                                'name': name,
                                'price': 0,
                                'site': '메디컴몰',
                                'note': '로그인 필요'
                            })
                        else:
                            # 실제 가격 추출
                            price = self._extract_price(price_text)
                            if price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '메디컴몰'
                                })
                                print(f"메디컴몰 상품 {i+1}: {name} - {price:,}원")
                            else:
                                results.append({
                                    'name': name,
                                    'price': 0,
                                    'site': '메디컴몰',
                                    'note': '가격 정보 없음'
                                })
                
                except Exception as e:
                    print(f"메디컴몰 상품 {i+1} 파싱 실패: {e}")
                    continue
            
        except Exception as e:
            print(f"메디컴몰 결과 파싱 오류: {e}")
        
        return results
    
    def extract_product_name(self, product):
        """상품명 추출"""
        name_selectors = [
            'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span',
            '.title', '.name', '.product-name', '.item-name',
            '[class*="title"]', '[class*="name"]'
        ]
        
        for selector in name_selectors:
            name_elem = product.select_one(selector)
            if name_elem:
                name = name_elem.get_text(strip=True)
                if name and len(name) > 2:
                    return name
        
        return None
    
    def extract_product_price(self, product):
        """상품 가격 추출"""
        price_selectors = [
            '.price', '.cost', 'strong', 'b', 'em',
            'span', 'div', '[class*="price"]', '[class*="cost"]'
        ]
        
        for selector in price_selectors:
            price_elem = product.select_one(selector)
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                if price_text and any(char.isdigit() for char in price_text):
                    return self._extract_price(price_text)
        
        return 0
    
    def extract_product_link(self, product):
        """상품 링크 추출"""
        link_elem = product.select_one('a')
        if link_elem and 'href' in link_elem.attrs:
            link = link_elem['href']
            if link and not link.startswith('http'):
                link = "https://" + link
            return link
        return ""
    
    def _extract_price(self, price_text):
        """가격 텍스트에서 숫자 추출"""
        try:
            if not price_text:
                return 0
            
            # 다양한 가격 형식 처리
            text = price_text.replace(',', '').replace(' ', '')
            text = re.sub(r'[원|won|₩|\\]', '', text, flags=re.IGNORECASE)
            
            # 숫자만 추출
            price_match = re.search(r'[\d,]+', text)
            if price_match:
                price_str = price_match.group().replace(',', '')
                if price_str.isdigit():
                    price = int(price_str)
                    if 1 <= price <= 100000000:
                        return price
            
            return 0
        except:
            return 0
    
    def close(self):
        """브라우저 종료"""
        if self.driver:
            self.driver.quit()

def main():
    """메인 실행 함수"""
    print("=== 덴올과 메디컴몰 개선된 스크래퍼 ===")
    
    scraper = ImprovedScraper()
    
    try:
        test_keyword = "마스크"
        
        # 1. 덴올 검색
        print(f"\n{'='*50}")
        denall_results = scraper.search_denall_improved(test_keyword)
        
        print(f"\n덴올 검색 결과 ({len(denall_results)}개):")
        for i, result in enumerate(denall_results, 1):
            name = result.get('name', '이름 없음')
            price = result.get('price', 0)
            note = result.get('note', '')
            print(f"{i}. {name} - {price:,}원 {note}")
        
        # 2. 메디컴몰 검색
        print(f"\n{'='*50}")
        medicommall_results = scraper.search_medicommall_improved(test_keyword)
        
        print(f"\n메디컴몰 검색 결과 ({len(medicommall_results)}개):")
        for i, result in enumerate(medicommall_results, 1):
            name = result.get('name', '이름 없음')
            price = result.get('price', 0)
            note = result.get('note', '')
            print(f"{i}. {name} - {price:,}원 {note}")
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    main() 