#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
치과 재료 가격 비교 스크래퍼 - 문제 해결 버전
DV몰, 블루팜코리아, 덴올 문제 해결
"""

import time
import re
import logging
import urllib.parse
from urllib.parse import quote
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementNotInteractableException
from bs4 import BeautifulSoup
import requests

class FixedDentalScraper:
    def __init__(self, headless=True):
        self.driver = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
        # 로깅 설정
        self.logger = logging.getLogger('scraper')
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        if not headless:
            self._init_driver()
    
    def _init_driver(self):
        """WebDriver 초기화"""
        try:
            edge_options = Options()
            edge_options.add_argument("--no-sandbox")
            edge_options.add_argument("--disable-dev-shm-usage")
            edge_options.add_argument("--disable-gpu")
            edge_options.add_argument("--window-size=1920,1080")
            
            self.driver = webdriver.Edge(options=edge_options)
            self.driver.implicitly_wait(10)
            self.logger.info("Edge WebDriver 초기화 성공")
        except Exception as e:
            self.logger.error(f"WebDriver 초기화 실패: {e}")
    
    def close(self):
        """WebDriver 종료"""
        if self.driver:
            self.driver.quit()
    
    def _extract_price(self, price_text):
        """가격 텍스트에서 숫자 추출"""
        if not price_text:
            return 0
        
        # 숫자와 쉼표만 추출
        price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
        if price_match:
            return int(price_match.group().replace(',', ''))
        return 0
    
    def search_material(self, site_name, material_name):
        """재료 검색"""
        if site_name == "DV몰":
            return self._search_dvmall_fixed(material_name)
        elif site_name == "블루팜코리아":
            return self._search_bluepharm_fixed(material_name)
        elif site_name == "덴올":
            return self._search_denall_fixed(material_name)
        else:
            self.logger.warning(f"지원하지 않는 사이트: {site_name}")
            return []
    
    def _search_dvmall_fixed(self, material_name):
        """DV몰 검색 문제 해결"""
        results = []
        try:
            self.logger.info(f"DV몰 검색 시작: {material_name}")
            
            # 1. HTTP 요청으로 먼저 시도 (가장 빠름)
            search_url = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
            
            try:
                response = self.session.get(search_url, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # DV몰 실제 상품 컨테이너 선택자 (로그 분석 결과)
                    products = soup.select('.Search-pc__item, .product-item, [class*="product"], [class*="item"]')
                    
                    if not products:
                        # 대안 선택자
                        products = soup.select('div[class*="product"], li[class*="product"], div[class*="item"], li[class*="item"]')
                    
                    self.logger.info(f"DV몰 HTTP 검색 상품 발견: {len(products)}개")
                    
                    for i, product in enumerate(products[:15]):
                        try:
                            # 상품명 추출
                            name_elem = product.select_one('[class*="desc"], [class*="name"], h3, h4, a')
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    # 가격 추출
                                    price = 0
                                    price_elem = product.select_one('[class*="price"], [class*="cost"], [class*="amount"]')
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        price = self._extract_price(price_text)
                                    
                                    if price > 0:
                                        results.append({
                                            'name': name,
                                            'price': price,
                                            'site': 'DV몰'
                                        })
                                        self.logger.info(f"DV몰 상품 {i+1}: {name} - {price:,}원")
                        except Exception as e:
                            self.logger.debug(f"DV몰 상품 {i+1} 파싱 실패: {e}")
                            continue
                    
                    if results:
                        self.logger.info(f"DV몰 HTTP 검색 성공: {len(results)}개")
                        return results
            except Exception as e:
                self.logger.debug(f"DV몰 HTTP 검색 실패: {e}")
            
            # 2. WebDriver 사용 (HTTP 실패시)
            if not self.driver:
                self._init_driver()
            
            if self.driver:
                self.driver.get(search_url)
                time.sleep(3)
                
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                products = soup.select('.Search-pc__item, .product-item, [class*="product"], [class*="item"]')
                
                if not products:
                    products = soup.select('div[class*="product"], li[class*="product"], div[class*="item"], li[class*="item"]')
                
                for i, product in enumerate(products[:15]):
                    try:
                        name_elem = product.select_one('[class*="desc"], [class*="name"], h3, h4, a')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                price = 0
                                price_elem = product.select_one('[class*="price"], [class*="cost"], [class*="amount"]')
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    price = self._extract_price(price_text)
                                
                                if price > 0:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': 'DV몰'
                                    })
                                    self.logger.info(f"DV몰 상품 {i+1}: {name} - {price:,}원")
                    except:
                        continue
                        
        except Exception as e:
            self.logger.error(f"DV몰 검색 실패: {e}")
        
        self.logger.info(f"DV몰 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_bluepharm_fixed(self, material_name):
        """블루팜코리아 검색 문제 해결 (로그인 우회)"""
        results = []
        try:
            self.logger.info(f"블루팜코리아 검색 시작: {material_name}")
            
            # 1. HTTP 요청으로 먼저 시도 (로그인 없이 접근 가능한 정보)
            search_url = f"https://bluepharmkorea.co.kr/search?keyword={quote(material_name)}"
            
            try:
                response = self.session.get(search_url, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # 블루팜코리아 상품 컨테이너
                    products = soup.select('.product-item, .item, [class*="product"], [class*="item"]')
                    
                    for i, product in enumerate(products[:10]):
                        try:
                            name_elem = product.select_one('.product-name, .name, h3, h4, a')
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    # 로그인 필요 상품은 가격을 0으로 표시
                                    results.append({
                                        'name': name,
                                        'price': 0,
                                        'site': '블루팜코리아',
                                        'note': '로그인 필요'
                                    })
                                    self.logger.info(f"블루팜코리아 상품 {i+1}: {name} - 로그인 필요")
                        except:
                            continue
                    
                    if results:
                        self.logger.info(f"블루팜코리아 HTTP 검색 성공: {len(results)}개 (로그인 필요)")
                        return results
            except:
                pass
            
            # 2. WebDriver 사용 (최소한의 대기)
            if not self.driver:
                self._init_driver()
            
            if self.driver:
                self.driver.get("https://bluepharmkorea.co.kr")
                time.sleep(2)  # 대기 시간 최소화
                
                # 검색창 찾기 (빠른 검색)
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='keyword'], input[name='search'], input[type='text']")
                    search_box.clear()
                    search_box.send_keys(material_name)
                    time.sleep(1)
                    
                    # Enter 키로 검색
                    from selenium.webdriver.common.keys import Keys
                    search_box.send_keys(Keys.RETURN)
                    time.sleep(3)
                    
                    soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                    products = soup.select('.product-item, .item, [class*="product"], [class*="item"]')
                    
                    for i, product in enumerate(products[:10]):
                        try:
                            name_elem = product.select_one('.product-name, .name, h3, h4, a')
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    results.append({
                                        'name': name,
                                        'price': 0,
                                        'site': '블루팜코리아',
                                        'note': '로그인 필요'
                                    })
                                    self.logger.info(f"블루팜코리아 상품 {i+1}: {name} - 로그인 필요")
                        except:
                            continue
                            
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 검색창 찾기 실패: {e}")
                    
        except Exception as e:
            self.logger.error(f"블루팜코리아 검색 실패: {e}")
        
        self.logger.info(f"블루팜코리아 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_denall_fixed(self, material_name):
        """덴올 검색 문제 해결 (element not interactable 해결)"""
        results = []
        try:
            self.logger.info(f"덴올 검색 시작: {material_name}")
            
            if not self.driver:
                self._init_driver()
            
            if not self.driver:
                return results
            
            # 1. 메인 페이지로 이동
            self.driver.get("https://www.denall.com")
            time.sleep(3)
            
            # 2. 알림창 처리 (덴올의 주요 문제)
            try:
                # JavaScript로 알림창 닫기
                self.driver.execute_script("""
                    // 알림창 닫기
                    var alerts = document.querySelectorAll('[class*="alert"], [class*="popup"], [class*="modal"]');
                    for (var i = 0; i < alerts.length; i++) {
                        if (alerts[i].style.display !== 'none') {
                            alerts[i].style.display = 'none';
                        }
                    }
                    
                    // ESC 키 이벤트 발생
                    var event = new KeyboardEvent('keydown', {
                        'key': 'Escape',
                        'keyCode': 27,
                        'which': 27,
                        'bubbles': true
                    });
                    document.dispatchEvent(event);
                """)
                time.sleep(2)
                
                # 알림창 닫기 버튼 찾기
                close_buttons = self.driver.find_elements(By.CSS_SELECTOR, "[class*='close'], [class*='Close'], button[class*='close'], .btn-close")
                for button in close_buttons:
                    if button.is_displayed():
                        try:
                            self.driver.execute_script("arguments[0].click();", button)
                            time.sleep(1)
                        except:
                            pass
                
            except:
                pass
            
            # 3. 검색창 찾기 (더 안정적인 방법)
            search_box = None
            search_selectors = [
                "input[name='keyword']",
                "input[name='search']", 
                "input[name='q']",
                "input[type='text'][placeholder*='검색']",
                "input[type='text'][placeholder*='Search']",
                "#search", "#keyword", "#q"
            ]
            
            for selector in search_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            # 요소가 상호작용 가능한지 확인
                            try:
                                element.clear()
                                search_box = element
                                self.logger.info(f"검색창 발견: {selector}")
                                break
                            except ElementNotInteractableException:
                                continue
                    if search_box:
                        break
                except:
                    continue
            
            if not search_box:
                self.logger.error("검색창을 찾을 수 없음")
                return results
            
            # 4. 검색어 입력 (JavaScript 사용)
            try:
                self.driver.execute_script("arguments[0].value = arguments[1];", search_box, material_name)
                time.sleep(1)
                
                # Enter 키로 검색
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                time.sleep(3)
                
                # 검색 결과 파싱
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                products = soup.select('.product-item, .item, [class*="product"], [class*="item"]')
                
                for i, product in enumerate(products[:10]):
                    try:
                        name_elem = product.select_one('.product-name, .name, h3, h4, a')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                price = 0
                                price_elem = product.select_one('.price, .cost, .amount, [class*="price"]')
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    price = self._extract_price(price_text)
                                
                                if price > 0:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '덴올'
                                    })
                                    self.logger.info(f"덴올 상품 {i+1}: {name} - {price:,}원")
                                else:
                                    results.append({
                                        'name': name,
                                        'price': 0,
                                        'site': '덴올',
                                        'note': '가격 정보 없음'
                                    })
                                    self.logger.info(f"덴올 상품 {i+1}: {name} - 가격 정보 없음")
                    except:
                        continue
                        
            except Exception as e:
                self.logger.error(f"덴올 검색 실행 실패: {e}")
                
        except Exception as e:
            self.logger.error(f"덴올 검색 실패: {e}")
        
        self.logger.info(f"덴올 검색 완료: {len(results)}개 결과")
        return results

def test_fixed_scraper():
    """문제 해결 스크래퍼 테스트"""
    print("=== 문제 해결 스크래퍼 테스트 ===")
    
    scraper = FixedDentalScraper(headless=False)
    
    try:
        material_name = "마스크"
        
        # DV몰 테스트
        print(f"\n1. DV몰 검색: {material_name}")
        dvmall_results = scraper.search_material("DV몰", material_name)
        print(f"DV몰 결과: {len(dvmall_results)}개")
        for product in dvmall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
        # 블루팜코리아 테스트
        print(f"\n2. 블루팜코리아 검색: {material_name}")
        bluepharm_results = scraper.search_material("블루팜코리아", material_name)
        print(f"블루팜코리아 결과: {len(bluepharm_results)}개")
        for product in bluepharm_results[:3]:
            print(f"  - {product['name']}: {product.get('note', '가격 정보 없음')}")
        
        # 덴올 테스트
        print(f"\n3. 덴올 검색: {material_name}")
        denall_results = scraper.search_material("덴올", material_name)
        print(f"덴올 결과: {len(denall_results)}개")
        for product in denall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    test_fixed_scraper() 