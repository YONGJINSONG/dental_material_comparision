#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 GD5SESSID를 활용한 로그인 우회 스크래퍼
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

class MedicommallGD5SESSIDScraper:
    def __init__(self, gd5sessid_value):
        """메디컴몰 GD5SESSID 기반 스크래퍼 초기화"""
        self.gd5sessid_value = gd5sessid_value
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
        
    def inject_gd5sessid_cookies(self):
        """GD5SESSID 쿠키 주입"""
        try:
            print("1. 메디컴몰 메인 페이지 접속...")
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(3)
            
            print("2. 기존 쿠키 삭제...")
            self.driver.delete_all_cookies()
            
            print("3. GD5SESSID 쿠키 주입...")
            # GD5SESSID 쿠키 주입
            self.driver.add_cookie({
                'name': 'GD5SESSID',
                'value': self.gd5sessid_value,
                'domain': '.medicommall.co.kr',
                'path': '/',
            })
            
            # 추가로 일반적인 쿠키들도 주입
            additional_cookies = [
                {'name': 'login_id', 'value': 'test_user', 'domain': '.medicommall.co.kr', 'path': '/'},
                {'name': 'member_id', 'value': 'test_user', 'domain': '.medicommall.co.kr', 'path': '/'},
                {'name': 'user_id', 'value': 'test_user', 'domain': '.medicommall.co.kr', 'path': '/'},
                {'name': 'PHPSESSID', 'value': 'test_session', 'domain': '.medicommall.co.kr', 'path': '/'},
                {'name': 'JSESSIONID', 'value': 'test_jsession', 'domain': '.medicommall.co.kr', 'path': '/'},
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
                print("   ✅ 로그인 성공!")
                return True
            else:
                print("   ❌ 로그인 실패 - 쿠키가 만료되었거나 잘못되었습니다.")
                return False
                
        except Exception as e:
            print(f"   ❌ 쿠키 주입 중 오류: {e}")
            return False
    
    def search_products(self, keyword):
        """상품 검색"""
        try:
            print(f"\n6. '{keyword}' 검색 시작...")
            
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
            print("7. 검색 결과 파싱...")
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
                    print(f"   상품 컨테이너 발견: {selector} - {len(containers)}개")
                    break
            
            if not products:
                print("   ❌ 상품 컨테이너를 찾을 수 없음")
                return []
            
            # 상품 정보 추출
            results = []
            for i, product in enumerate(products[:20]):  # 최대 20개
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
                            print(f"   메디컴몰 로그인 필요 상품: {name}")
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
                                print(f"   메디컴몰 상품 {i+1}: {name} - {price:,}원")
                            else:
                                results.append({
                                    'name': name,
                                    'price': 0,
                                    'site': '메디컴몰',
                                    'note': '가격 정보 없음'
                                })
                
                except Exception as e:
                    print(f"   메디컴몰 상품 {i+1} 파싱 실패: {e}")
                    continue
            
            print(f"8. 검색 완료: {len(results)}개 상품 발견")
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
    # 사용자가 제공한 GD5SESSID 값
    gd5sessid_value = "hiiv7h8tnnfeelcvi4d42bi0at160bglgsl35s1r1tofjt17sdhirjbsprr9aie13f6mpa01eg7hutgkea5i1l8p5hkkp95pb65ufk2"
    
    print("=== 메디컴몰 GD5SESSID 기반 로그인 우회 스크래퍼 ===")
    
    scraper = MedicommallGD5SESSIDScraper(gd5sessid_value)
    
    try:
        # 1. GD5SESSID 쿠키 주입 및 로그인 확인
        if not scraper.inject_gd5sessid_cookies():
            print("❌ 로그인 실패. GD5SESSID값을 확인해주세요.")
            return
        
        # 2. 상품 검색
        test_keyword = "마스크"
        results = scraper.search_products(test_keyword)
        
        # 3. 결과 출력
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