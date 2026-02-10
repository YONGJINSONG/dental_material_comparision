#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 JSESSIONID를 활용한 로그인 우회 스크래퍼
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

class DenallJSESSIONIDScraper:
    def __init__(self, jsessionid_value):
        """덴올 JSESSIONID 기반 스크래퍼 초기화"""
        self.jsessionid_value = jsessionid_value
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
        
    def inject_jsessionid_cookies(self):
        """JSESSIONID 쿠키 주입"""
        try:
            print("1. 덴올 포털 메인 페이지 접속...")
            self.driver.get("https://www.denall.com")
            time.sleep(3)
            
            print("2. 기존 쿠키 삭제...")
            self.driver.delete_all_cookies()
            
            print("3. JSESSIONID 쿠키 주입...")
            # JSESSIONID 쿠키 주입
            self.driver.add_cookie({
                'name': 'JSESSIONID',
                'value': self.jsessionid_value,
                'domain': '.denall.com',
                'path': '/',
            })
            
            # 추가로 일반적인 쿠키들도 주입
            additional_cookies = [
                {'name': 'login_id', 'value': 'test_user', 'domain': '.denall.com', 'path': '/'},
                {'name': 'member_id', 'value': 'test_user', 'domain': '.denall.com', 'path': '/'},
                {'name': 'user_id', 'value': 'test_user', 'domain': '.denall.com', 'path': '/'},
                {'name': 'PHPSESSID', 'value': 'test_session', 'domain': '.denall.com', 'path': '/'},
            ]
            
            for cookie in additional_cookies:
                try:
                    self.driver.add_cookie(cookie)
                except:
                    pass
            
            print("4. 페이지 새로고침하여 쿠키 적용...")
            self.driver.refresh()
            time.sleep(3)
            
            print("5. 로그인 상태 확인...")
            current_url = self.driver.current_url
            page_title = self.driver.title
            print(f"   현재 URL: {current_url}")
            print(f"   페이지 제목: {page_title}")
            
            # 로그인 상태 확인
            page_source = self.driver.page_source
            if "로그아웃" in page_source or "마이페이지" in page_source:
                print("   ✅ 포털 로그인 성공!")
                return True
            else:
                print("   ❌ 포털 로그인 실패")
                return False
                
        except Exception as e:
            print(f"   ❌ 쿠키 주입 중 오류: {e}")
            return False
    
    def try_mall_access(self):
        """덴올 쇼핑몰 접근 시도"""
        try:
            print("\n6. 덴올 쇼핑몰 접근 시도...")
            
            # 덴올 쇼핑몰로 이동
            mall_url = "https://mall.denall.com"
            self.driver.get(mall_url)
            time.sleep(5)
            
            current_url = self.driver.current_url
            page_title = self.driver.title
            print(f"   쇼핑몰 URL: {current_url}")
            print(f"   쇼핑몰 제목: {page_title}")
            
            # 쇼핑몰 로그인 상태 확인
            page_source = self.driver.page_source
            
            if "로그인이 필요한 서비스" in page_source:
                print("   ❌ 쇼핑몰 로그인 필요")
                return False
            elif "로그아웃" in page_source or "마이페이지" in page_source:
                print("   ✅ 쇼핑몰 로그인 성공!")
                return True
            else:
                print("   ⚠️ 쇼핑몰 상태 불명확")
                return True  # 일단 시도해보기
            
        except Exception as e:
            print(f"   ❌ 쇼핑몰 접근 오류: {e}")
            return False
    
    def search_products(self, keyword):
        """상품 검색"""
        try:
            print(f"\n7. '{keyword}' 검색 시작...")
            
            # 검색창 찾기
            search_box = None
            search_selectors = [
                "input[name='keyword']", "input[name='search']", "input[name='q']",
                "input[type='search']", "input[placeholder*='검색']",
                "#keyword", "#search", "#q", ".search", ".search-input",
                "input[name='searchWord']", "input[name='searchword']"
            ]
            
            for selector in search_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            search_box = element
                            print(f"   검색창 발견: {selector}")
                            break
                    if search_box:
                        break
                except:
                    continue
            
            if not search_box:
                print("   ❌ 검색창을 찾을 수 없습니다.")
                return []
            
            # 검색어 입력
            search_box.clear()
            search_box.send_keys(keyword)
            print("   검색어 입력 완료")
            
            # 검색 버튼 찾기 및 클릭
            search_btn = None
            search_btn_selectors = [
                "input[type='submit']", "button[type='submit']",
                "input[value*='검색']", "button:contains('검색')",
                ".btn_search", "#btn_search", ".search_btn",
                "input[type='image']", "button[onclick*='search']"
            ]
            
            for selector in search_btn_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            search_btn = element
                            print(f"   검색 버튼 발견: {selector}")
                            break
                    if search_btn:
                        break
                except:
                    continue
            
            if search_btn:
                search_btn.click()
                print("   검색 버튼 클릭 완료")
            else:
                # Enter 키로 검색 시도
                try:
                    search_box.send_keys(Keys.RETURN)
                    print("   Enter 키로 검색 실행")
                except:
                    print("   ❌ 검색 버튼을 찾을 수 없음")
                    return []
            
            time.sleep(5)
            
            # 검색 결과 파싱
            print("8. 검색 결과 파싱...")
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 상품 컨테이너 찾기
            products = []
            container_selectors = [
                'div.item', 'div.product', 'div.goods', 'div.product-item',
                'li.item', 'li.product', 'li.goods',
                'tr.item', 'tr.product', 'tr.goods',
                '[class*="item"]', '[class*="product"]', '[class*="goods"]',
                'table tr', 'ul li', 'ol li'
            ]
            
            for selector in container_selectors:
                containers = soup.select(selector)
                if containers:
                    products = containers
                    print(f"   상품 컨테이너 발견: {selector} - {len(containers)}개")
                    break
            
            if not products:
                print("   ❌ 상품 컨테이너를 찾을 수 없음")
                return []
            
            # 상품 정보 추출
            results = []
            for i, product in enumerate(products[:10]):  # 최대 10개
                try:
                    # 상품명 추출
                    name = None
                    name_selectors = [
                        'a[href*="product"]', 'a[href*="item"]',
                        'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span',
                        '.title', '.name', '.product-name', '.item-name',
                        '[class*="title"]', '[class*="name"]'
                    ]
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                # 불필요한 텍스트 제거
                                if "로그아웃" in name or "보유" in name or "마이페이지" in name:
                                    continue
                                break
                    
                    # 가격 추출
                    price = 0
                    price_selectors = [
                        'span.price', 'div.price', 'strong.price',
                        '.price', '.cost', 'strong', 'b', 'em',
                        'span', 'div', '[class*="price"]', '[class*="cost"]'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                # 불필요한 텍스트 제거
                                if "로그아웃" in price_text or "보유" in price_text:
                                    continue
                                price = self._extract_price(price_text)
                                if price > 0:
                                    break
                    
                    # 링크 추출
                    link = ""
                    link_elem = product.select_one('a')
                    if link_elem and 'href' in link_elem.attrs:
                        link = link_elem['href']
                        if link and not link.startswith('http'):
                            link = "https://mall.denall.com" + link
                    
                    if name and len(name) > 2:
                        if price > 0:
                            results.append({
                                'name': name,
                                'price': price,
                                'site': '덴올',
                                'link': link
                            })
                            print(f"   상품 {i+1}: {name} - {price:,}원")
                        else:
                            results.append({
                                'name': name,
                                'price': 0,
                                'site': '덴올',
                                'link': link,
                                'note': '가격 정보 없음'
                            })
                            print(f"   상품 {i+1}: {name} - 가격 정보 없음")
                
                except Exception as e:
                    print(f"   상품 {i+1} 파싱 실패: {e}")
                    continue
            
            print(f"9. 검색 완료: {len(results)}개 상품 발견")
            return results
            
        except Exception as e:
            print(f"   ❌ 검색 중 오류: {e}")
            return []
    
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
    # 사용자가 제공한 JSESSIONID 값
    jsessionid_value = "ufNOnBfCIhVZQjFUL2TcygSs.denall_1"
    
    print("=== 덴올 JSESSIONID 기반 로그인 우회 스크래퍼 ===")
    
    scraper = DenallJSESSIONIDScraper(jsessionid_value)
    
    try:
        # 1. JSESSIONID 쿠키 주입 및 포털 로그인 확인
        if not scraper.inject_jsessionid_cookies():
            print("❌ 포털 로그인 실패. JSESSIONID값을 확인해주세요.")
            return
        
        # 2. 쇼핑몰 접근 시도
        if not scraper.try_mall_access():
            print("❌ 쇼핑몰 접근 실패. 쇼핑몰은 별도 로그인이 필요할 수 있습니다.")
            return
        
        # 3. 상품 검색
        test_keyword = "마스크"
        results = scraper.search_products(test_keyword)
        
        # 4. 결과 출력
        print(f"\n=== 검색 결과 ({len(results)}개) ===")
        for i, result in enumerate(results, 1):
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