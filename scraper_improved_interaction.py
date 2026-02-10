#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올과 DV몰 상호작용 개선 스크래퍼
"""

import time
import re
import logging
from urllib.parse import quote
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup

class ImprovedInteractionScraper:
    def __init__(self, headless=True):
        self.logger = self._setup_logger()
        self.driver = None
        self.headless = headless
        
    def _setup_logger(self):
        logger = logging.getLogger('improved_interaction')
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger
    
    def _init_driver(self):
        """Edge WebDriver 초기화"""
        try:
            edge_options = Options()
            if self.headless:
                edge_options.add_argument("--headless")
            edge_options.add_argument("--no-sandbox")
            edge_options.add_argument("--disable-dev-shm-usage")
            edge_options.add_argument("--disable-gpu")
            edge_options.add_argument("--window-size=1920,1080")
            edge_options.add_argument("--disable-blink-features=AutomationControlled")
            edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            edge_options.add_experimental_option('useAutomationExtension', False)
            
            self.driver = webdriver.Edge(options=edge_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.implicitly_wait(10)
            
            self.logger.info("Edge WebDriver 초기화 성공")
            return True
        except Exception as e:
            self.logger.error(f"Edge WebDriver 초기화 실패: {e}")
            return False
    
    def close(self):
        """WebDriver 종료"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
    
    def _handle_alerts(self):
        """알림창 처리"""
        try:
            alert = self.driver.switch_to.alert
            alert_text = alert.text
            self.logger.info(f"알림창 감지: {alert_text}")
            alert.accept()
            time.sleep(1)
            return alert_text
        except:
            return None
    
    def _extract_price(self, text):
        """가격 추출"""
        if not text:
            return 0
        try:
            # 숫자와 쉼표만 추출
            price_match = re.search(r'[\d,]+', text.replace('원', '').replace(',', ''))
            if price_match:
                return int(price_match.group().replace(',', ''))
        except:
            pass
        return 0
    
    # ===== 덴올 개선 =====
    
    def search_denall_improved(self, material_name):
        """덴올 개선된 검색 (알림창 처리 및 로그인 우회)"""
        results = []
        try:
            self.logger.info(f"덴올 개선된 검색 시작: {material_name}")
            
            if not self.driver:
                if not self._init_driver():
                    return results
            
            # 1. 덴올 메인 페이지 접근
            self.driver.get("https://www.denall.com")
            time.sleep(3)
            
            # 2. 알림창 처리 (덴올의 주요 문제)
            alert_text = self._handle_alerts()
            if alert_text and "로그인" in alert_text:
                self.logger.warning("덴올: 로그인이 필요합니다.")
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '덴올',
                    'note': '덴올은 로그인이 필요한 서비스입니다.'
                })
                return results
            
            # 3. 덴올 쇼핑몰로 직접 이동 시도
            try:
                self.driver.get("https://mall.denall.com")
                time.sleep(5)
                
                # 알림창 처리
                alert_text = self._handle_alerts()
                if alert_text and "로그인" in alert_text:
                    self.logger.warning("덴올 쇼핑몰: 로그인이 필요합니다.")
                    results.append({
                        'name': '로그인이 필요한 서비스',
                        'price': 0,
                        'site': '덴올 쇼핑몰',
                        'note': '로그인이 필요한 서비스입니다.'
                    })
                    return results
                
                # 4. 검색창 찾기 (더 안정적인 방법)
                search_box = None
                search_selectors = [
                    "input[name='search_word']",
                    "input[name='keyword']", 
                    "input[name='q']",
                    "input[placeholder*='검색']",
                    "input[placeholder*='Search']",
                    "input[type='text']",
                    "#search",
                    "#keyword"
                ]
                
                for selector in search_selectors:
                    try:
                        search_box = WebDriverWait(self.driver, 5).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        if search_box.is_displayed() and search_box.is_enabled():
                            self.logger.info(f"덴올 검색창 발견: {selector}")
                            break
                    except:
                        continue
                
                if search_box:
                    # 5. 검색 실행
                    search_box.clear()
                    time.sleep(0.5)
                    search_box.send_keys(material_name)
                    time.sleep(0.5)
                    
                    # Enter 키로 검색
                    from selenium.webdriver.common.keys import Keys
                    search_box.send_keys(Keys.RETURN)
                    time.sleep(5)
                    
                    # 알림창 처리
                    self._handle_alerts()
                    
                    # 6. 검색 결과 파싱
                    results = self._parse_denall_results()
                else:
                    self.logger.error("덴올: 검색창을 찾을 수 없습니다.")
                    
            except Exception as e:
                self.logger.error(f"덴올 쇼핑몰 접근 실패: {e}")
                # 메인 페이지에서 검색 시도
                results = self._search_denall_main_page(material_name)
            
        except Exception as e:
            self.logger.error(f"덴올 검색 실패: {e}")
        
        self.logger.info(f"덴올 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_denall_main_page(self, material_name):
        """덴올 메인 페이지에서 검색 시도"""
        results = []
        try:
            # 메인 페이지로 돌아가기
            self.driver.get("https://www.denall.com")
            time.sleep(3)
            
            # 알림창 처리
            self._handle_alerts()
            
            # 검색창 찾기
            search_box = None
            search_selectors = [
                "input[name='search_word']",
                "input[name='keyword']", 
                "input[type='text']",
                "#search",
                "#keyword"
            ]
            
            for selector in search_selectors:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if search_box.is_displayed() and search_box.is_enabled():
                        break
                except:
                    continue
            
            if search_box:
                search_box.clear()
                search_box.send_keys(material_name)
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                time.sleep(5)
                
                # 알림창 처리
                self._handle_alerts()
                
                # 결과 파싱
                results = self._parse_denall_results()
                
        except Exception as e:
            self.logger.error(f"덴올 메인 페이지 검색 실패: {e}")
        
        return results
    
    def _parse_denall_results(self):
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
                products = soup.select(selector)
                if products:
                    self.logger.info(f"덴올 상품 컨테이너 발견: {selector} - {len(products)}개")
                    break
            
            if not products:
                self.logger.warning("덴올: 상품을 찾을 수 없습니다")
                return results
            
            # 상품 정보 추출
            for i, product in enumerate(products[:20]):  # 최대 20개
                try:
                    # 상품명 추출
                    name = None
                    name_selectors = [
                        'h3.product-name', 'h3.name', 'h4.name', 'span.name',
                        'a.name', 'div.name', 'h3', 'h4', 'h5', 'strong', 'b',
                        'a', 'span', 'div'
                    ]
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                break
                    
                    # 가격 추출
                    price = 0
                    price_selectors = [
                        'span.price', 'span.cost', 'div.price', 'strong.price',
                        'em.price', '.price', '.cost', 'strong', 'b', 'em',
                        'span', 'div'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price > 0:
                                    break
                    
                    if name:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': '덴올'
                        })
                        self.logger.info(f"덴올 상품 {i+1}: {name} - {price:,}원")
                
                except Exception as e:
                    self.logger.error(f"덴올 상품 {i+1} 파싱 실패: {e}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"덴올 결과 파싱 실패: {e}")
        
        return results
    
    # ===== DV몰 개선 =====
    
    def search_dvmall_improved(self, material_name):
        """DV몰 개선된 검색 (모달 처리 및 상호작용 개선)"""
        results = []
        try:
            self.logger.info(f"DV몰 개선된 검색 시작: {material_name}")
            
            if not self.driver:
                if not self._init_driver():
                    return results
            
            # 1. HTTP 요청으로 먼저 시도 (가장 빠름)
            search_url = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
            
            try:
                import requests
                session = requests.Session()
                session.headers.update({
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                })
                
                response = session.get(search_url, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # DV몰 상품 컨테이너
                    products = soup.select('.Search-pc__item, .product-item, [class*="product"], [class*="item"]')
                    
                    if not products:
                        products = soup.select('div[class*="product"], li[class*="product"], div[class*="item"], li[class*="item"]')
                    
                    self.logger.info(f"DV몰 HTTP 검색 상품 발견: {len(products)}개")
                    
                    for product in products[:20]:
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
                                        results.append({'name': name, 'price': price, 'site': 'DV몰'})
                                        self.logger.info(f"DV몰 상품: {name} - {price:,}원")
                        except:
                            continue
                    
                    if results:
                        self.logger.info(f"DV몰 HTTP 검색 성공: {len(results)}개")
                        return results
            except:
                pass
            
            # 2. WebDriver 사용 (모달 처리 개선)
            self.driver.get("https://www.dvmall.co.kr")
            time.sleep(5)
            
            # 모달 창 처리 (DV몰의 주요 문제)
            self._handle_dvmall_modals()
            
            # 검색창 찾기
            search_box = None
            search_selectors = [
                "input[name='searchWord']",  # DV몰 실제 구조
                "input[name='search']", "input[name='keyword']",
                "input[name='q']", "input[name='search_word']",
                "input[placeholder*='검색']", "input[placeholder*='Search']",
                "input[type='text'][name*='search']", "input[type='text'][name*='keyword']",
                "#search", "#keyword", "#q", "#searchword"
            ]
            
            for selector in search_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            search_box = element
                            self.logger.info(f"DV몰 검색창 발견: {selector}")
                            break
                    if search_box:
                        break
                except:
                    continue
            
            if not search_box:
                self.logger.error("DV몰: 검색창을 찾을 수 없음")
                return results
            
            # 검색어 입력 및 검색 실행
            search_box.clear()
            time.sleep(1)
            search_box.send_keys(material_name)
            time.sleep(2)
            
            # 검색 버튼 찾기 및 클릭
            search_btn = None
            search_btn_selectors = [
                "img[src='/Assets/img/ico/search-red.png']",  # DV몰 실제 구조
                "button[type='submit']", "input[type='submit']",
                "button:contains('검색')", "input[value*='검색']",
                ".btn_search", "#btn_search", "button[onclick*='search']"
            ]
            
            for selector in search_btn_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            self.driver.execute_script("arguments[0].click();", element)
                            self.logger.info(f"DV몰 검색 버튼 클릭: {selector}")
                            time.sleep(3)
                            search_btn = element
                            break
                    if search_btn:
                        break
                except:
                    continue
            
            if not search_btn:
                # Enter 키로 검색
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                self.logger.info("DV몰 Enter 키로 검색 실행")
                time.sleep(3)
            
            # 검색 결과 파싱
            results = self._parse_dvmall_results()
            
        except Exception as e:
            self.logger.error(f"DV몰 검색 실패: {e}")
        
        self.logger.info(f"DV몰 검색 완료: {len(results)}개 결과")
        return results
    
    def _handle_dvmall_modals(self):
        """DV몰 모달 창 처리 (개선된 버전)"""
        try:
            self.logger.info("DV몰 모달 창 처리 시작")
            
            # 방법 1: JavaScript로 모달 닫기
            self.driver.execute_script("""
                // 모든 모달 요소 찾기
                var modals = document.querySelectorAll('[class*="modal"], [class*="Modal"], [class*="popup"], [class*="Popup"]');
                for (var i = 0; i < modals.length; i++) {
                    if (modals[i].style.display !== 'none') {
                        modals[i].style.display = 'none';
                        console.log('모달 닫기: ' + modals[i].className);
                    }
                }
                
                // 모달 배경도 닫기
                var overlays = document.querySelectorAll('[class*="overlay"], [class*="backdrop"], [class*="dim"]');
                for (var i = 0; i < overlays.length; i++) {
                    if (overlays[i].style.display !== 'none') {
                        overlays[i].style.display = 'none';
                        console.log('오버레이 닫기: ' + overlays[i].className);
                    }
                }
                
                // body 스크롤 활성화
                document.body.style.overflow = 'auto';
                document.body.style.position = 'static';
            """)
            time.sleep(2)
            self.logger.info("JavaScript 모달 닫기 완료")
            
            # 방법 2: ESC 키로 모달 닫기
            from selenium.webdriver.common.keys import Keys
            body = self.driver.find_element(By.TAG_NAME, "body")
            body.send_keys(Keys.ESCAPE)
            time.sleep(2)
            self.logger.info("ESC 키 모달 닫기 완료")
            
            # 방법 3: 모달 닫기 버튼 찾기 및 클릭
            close_selectors = [
                "button[class*='close']", "button[class*='Close']",
                ".close", ".Close", "[aria-label='Close']", "[aria-label='close']",
                "button[onclick*='close']", "a[onclick*='close']",
                "[class*='close']", "[class*='Close']"
            ]
            
            for selector in close_selectors:
                try:
                    close_buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for button in close_buttons:
                        if button.is_displayed():
                            self.driver.execute_script("arguments[0].click();", button)
                            self.logger.info(f"모달 닫기 버튼 클릭: {selector}")
                            time.sleep(2)
                            break
                except:
                    continue
            
        except Exception as e:
            self.logger.warning(f"DV몰 모달 처리 실패: {e}")
    
    def _parse_dvmall_results(self):
        """DV몰 검색 결과 파싱"""
        results = []
        try:
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # DV몰 상품 컨테이너
            products = soup.select('.Search-pc__item, .product-item, [class*="product"], [class*="item"]')
            
            if not products:
                products = soup.select('div[class*="product"], li[class*="product"], div[class*="item"], li[class*="item"]')
            
            self.logger.info(f"DV몰 상품 컨테이너 찾음: {len(products)}개")
            
            for i, product in enumerate(products[:20]):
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
                                results.append({'name': name, 'price': price, 'site': 'DV몰'})
                                self.logger.info(f"DV몰 상품 {i+1}: {name} - {price:,}원")
                            
                except Exception as e:
                    self.logger.error(f"DV몰 상품 {i+1} 파싱 실패: {e}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"DV몰 결과 파싱 실패: {e}")
        
        return results

def test_improved_interaction():
    """개선된 상호작용 테스트"""
    print("=== 덴올과 DV몰 상호작용 개선 테스트 ===")
    
    scraper = ImprovedInteractionScraper(headless=False)
    try:
        material_name = "마스크"
        
        # 덴올 테스트
        print(f"\n1. 덴올 검색: {material_name}")
        denall_results = scraper.search_denall_improved(material_name)
        print(f"덴올 결과: {len(denall_results)}개")
        for product in denall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
        time.sleep(3)
        
        # DV몰 테스트
        print(f"\n2. DV몰 검색: {material_name}")
        dvmall_results = scraper.search_dvmall_improved(material_name)
        print(f"DV몰 결과: {len(dvmall_results)}개")
        for product in dvmall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    test_improved_interaction() 