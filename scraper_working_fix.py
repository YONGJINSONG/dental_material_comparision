#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
치과 재료 가격 비교 스크래퍼 - 작업 버전
사용자 제공 검색창 정보 기반 문제 해결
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

class WorkingDentalScraper:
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
            return self._search_dvmall_working(material_name)
        elif site_name == "블루팜코리아":
            return self._search_bluepharm_working(material_name)
        elif site_name == "덴올":
            return self._search_denall_working(material_name)
        elif site_name == "메디컴몰":
            return self._search_medicommall_working(material_name)
        elif site_name == "이덴트":
            return self._search_edent_working(material_name)
        else:
            self.logger.warning(f"지원하지 않는 사이트: {site_name}")
            return []
    
    def _search_dvmall_working(self, material_name):
        """DV몰 작업 버전 - 상품 검색 문제 해결"""
        results = []
        try:
            self.logger.info(f"DV몰 검색 시작: {material_name}")
            
            if not self.driver:
                self._init_driver()
            
            if not self.driver:
                return results
            
            # 1. 메인 페이지로 이동
            self.driver.get("https://www.dvmall.co.kr")
            time.sleep(5)
            
            # 2. 모달 창 처리
            try:
                # JavaScript로 모달 닫기
                self.driver.execute_script("""
                    var modals = document.querySelectorAll('[class*="modal"], [class*="Modal"]');
                    for (var i = 0; i < modals.length; i++) {
                        if (modals[i].style.display !== 'none') {
                            modals[i].style.display = 'none';
                        }
                    }
                """)
                time.sleep(2)
                
                # ESC 키로 모달 닫기
                from selenium.webdriver.common.keys import Keys
                self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                time.sleep(2)
                
            except:
                pass
            
            # 3. 검색창 찾기 (기존 성공했던 방법)
            search_box = None
            try:
                search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='searchWord']")
                self.logger.info("검색창 발견: input[name='searchWord']")
            except:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
                    self.logger.info("검색창 발견: input[name='keyword']")
                except:
                    self.logger.error("검색창을 찾을 수 없음")
                    return results
            
            # 4. 검색어 입력 및 검색 실행 (대기 시간 증가)
            search_box.clear()
            time.sleep(1)
            search_box.send_keys(material_name)
            time.sleep(3)  # 대기 시간 증가
            
            # 검색 버튼 클릭 (기존 성공했던 방법)
            try:
                search_btn = self.driver.find_element(By.CSS_SELECTOR, "img[src='/Assets/img/ico/search-red.png']")
                self.driver.execute_script("arguments[0].click();", search_btn)
                self.logger.info("검색 버튼 클릭 완료")
            except:
                # Enter 키로 검색
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                self.logger.info("Enter 키로 검색 실행")
            
            time.sleep(8)  # 검색 결과 로딩 대기 시간 증가
            
            # 5. 검색 결과 확인
            current_url = self.driver.current_url
            self.logger.info(f"검색 후 URL: {current_url}")
            
            # 6. 페이지 소스 저장 (디버그용)
            with open("dvmall_working_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("DV몰 HTML 저장: dvmall_working_debug.html")
            
            # 7. 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # DV몰 실제 상품 컨테이너 선택자 (더 구체적으로)
            products = soup.select('[class*="product"]')
            
            if not products:
                # 대체 선택자들
                products = soup.select('div[class*="item"], li[class*="item"], [class*="Search"], [class*="search"]')
            
            self.logger.info(f"DV몰 상품 컨테이너 발견: {len(products)}개")
            
            for i, product in enumerate(products[:15]):
                try:
                    # DV몰 실제 구조에 맞는 선택자
                    name_elem = product.select_one('[class*="desc"]') or product.select_one('[class*="name"]') or product.select_one('h3') or product.select_one('h4') or product.select_one('a')
                    price_elem = product.select_one('[class*="price"]') or product.select_one('[class*="cost"]') or product.select_one('strong') or product.select_one('[class*="amount"]')
                    
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            price = 0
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
                            else:
                                results.append({
                                    'name': name,
                                    'price': 0,
                                    'site': 'DV몰',
                                    'note': '가격 정보 없음'
                                })
                                self.logger.info(f"DV몰 상품 {i+1}: {name} - 가격 정보 없음")
                except Exception as e:
                    self.logger.debug(f"DV몰 상품 {i+1} 파싱 실패: {e}")
                    continue
                        
        except Exception as e:
            self.logger.error(f"DV몰 검색 실패: {e}")
        
        self.logger.info(f"DV몰 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_bluepharm_working(self, material_name):
        """블루팜코리아 작업 버전 - 로그인 후 검색"""
        results = []
        try:
            self.logger.info(f"블루팜코리아 검색 시작: {material_name}")
            
            if not self.driver:
                self._init_driver()
            
            if not self.driver:
                return results
            
            # 1. 메인 페이지로 이동
            self.driver.get("https://bluepharmkorea.co.kr")
            time.sleep(3)
            
            # 2. 로그인 페이지로 이동 (로그인 필요)
            try:
                login_link = self.driver.find_element(By.CSS_SELECTOR, "a[href*='login'], a:contains('로그인')")
                login_link.click()
                time.sleep(3)
                self.logger.info("로그인 페이지로 이동")
            except:
                self.logger.warning("로그인 링크를 찾을 수 없음")
            
            # 3. 로그인 시도 (테스트용 계정 필요)
            try:
                # 로그인 폼 찾기
                username_field = self.driver.find_element(By.CSS_SELECTOR, "input[name='user_id'], input[name='username'], input[name='email']")
                password_field = self.driver.find_element(By.CSS_SELECTOR, "input[name='user_pw'], input[name='password'], input[type='password']")
                
                # 테스트용 계정 정보 (실제 계정으로 변경 필요)
                username_field.send_keys("test@test.com")
                password_field.send_keys("test123")
                
                # 로그인 버튼 클릭
                login_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                login_btn.click()
                time.sleep(5)
                
                self.logger.info("로그인 시도 완료")
            except:
                self.logger.warning("로그인 폼을 찾을 수 없음")
            
            # 4. 검색창 찾기 (사용자 제공 정보 사용)
            search_box = None
            try:
                search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='search_word']")
                self.logger.info("검색창 발견: input[name='search_word']")
            except:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, "input[id='search-form']")
                    self.logger.info("검색창 발견: input[id='search-form']")
                except:
                    self.logger.error("검색창을 찾을 수 없음")
                    return results
            
            # 5. 검색어 입력 및 검색 실행
            search_box.clear()
            search_box.send_keys(material_name)
            time.sleep(2)
            
            # Enter 키로 검색
            from selenium.webdriver.common.keys import Keys
            search_box.send_keys(Keys.RETURN)
            time.sleep(5)
            
            # 6. 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 페이지 소스 저장 (디버그용)
            with open("bluepharm_working_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("블루팜코리아 HTML 저장: bluepharm_working_debug.html")
            
            # 블루팜코리아 상품 컨테이너
            products = soup.select('.product-item, .item, [class*="product"], [class*="item"]')
            
            for i, product in enumerate(products[:10]):
                try:
                    name_elem = product.select_one('.product-name, .name, h3, h4, a')
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2 and name not in ['바로가기', '문의 제목', '문의 내용', '첨부파일']:
                            price = 0
                            price_elem = product.select_one('.price, .cost, .amount, [class*="price"]')
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                price = self._extract_price(price_text)
                            
                            if price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '블루팜코리아'
                                })
                                self.logger.info(f"블루팜코리아 상품 {i+1}: {name} - {price:,}원")
                            else:
                                results.append({
                                    'name': name,
                                    'price': 0,
                                    'site': '블루팜코리아',
                                    'note': '가격 정보 없음'
                                })
                                self.logger.info(f"블루팜코리아 상품 {i+1}: {name} - 가격 정보 없음")
                except:
                    continue
                    
        except Exception as e:
            self.logger.error(f"블루팜코리아 검색 실패: {e}")
        
        self.logger.info(f"블루팜코리아 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_denall_working(self, material_name):
        """덴올 작업 버전 - 사용자 제공 검색창 정보 사용"""
        results = []
        try:
            self.logger.info(f"덴올 검색 시작: {material_name}")
            
            if not self.driver:
                self._init_driver()
            
            if not self.driver:
                return results
            
            # 1. 메인 페이지로 이동
            self.driver.get("https://www.denall.com")
            time.sleep(5)
            
            # 2. 알림창 처리 (덴올의 주요 문제)
            try:
                # JavaScript로 알림창 닫기
                self.driver.execute_script("""
                    // 모든 알림창 닫기
                    var alerts = document.querySelectorAll('[class*="alert"], [class*="popup"], [class*="modal"], [class*="dialog"]');
                    for (var i = 0; i < alerts.length; i++) {
                        alerts[i].style.display = 'none';
                        alerts[i].style.visibility = 'hidden';
                        alerts[i].style.opacity = '0';
                    }
                    
                    // ESC 키 이벤트 발생
                    var event = new KeyboardEvent('keydown', {
                        'key': 'Escape',
                        'keyCode': 27,
                        'which': 27,
                        'bubbles': true
                    });
                    document.dispatchEvent(event);
                    
                    // 페이지 클릭으로 알림창 닫기
                    document.body.click();
                """)
                time.sleep(3)
                
                # 알림창 닫기 버튼 찾기
                close_buttons = self.driver.find_elements(By.CSS_SELECTOR, "[class*='close'], [class*='Close'], button[class*='close'], .btn-close, .close-btn")
                for button in close_buttons:
                    if button.is_displayed():
                        try:
                            self.driver.execute_script("arguments[0].click();", button)
                            time.sleep(1)
                        except:
                            pass
                
            except:
                pass
            
            # 3. 검색창 찾기 (사용자 제공 정보 사용)
            search_box = None
            try:
                search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='search_word']")
                self.logger.info("검색창 발견: input[name='search_word']")
            except:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, "input[id='search_word']")
                    self.logger.info("검색창 발견: input[id='search_word']")
                except:
                    try:
                        search_box = self.driver.find_element(By.CSS_SELECTOR, "input[class='searchinput']")
                        self.logger.info("검색창 발견: input[class='searchinput']")
                    except:
                        self.logger.error("검색창을 찾을 수 없음")
                        return results
            
            # 4. 검색어 입력 (JavaScript 사용)
            try:
                self.driver.execute_script("arguments[0].value = arguments[1];", search_box, material_name)
                time.sleep(2)
                
                # Enter 키로 검색 (사용자 제공 정보에 따르면 onkeyup 이벤트가 있음)
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                time.sleep(5)
                
                # 5. 검색 결과 파싱
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                
                # 페이지 소스 저장 (디버그용)
                with open("denall_working_debug.html", "w", encoding="utf-8") as f:
                    f.write(self.driver.page_source)
                self.logger.info("덴올 HTML 저장: denall_working_debug.html")
                
                # 덴올 상품 컨테이너
                products = soup.select('.product-item, .item, [class*="product"], [class*="item"]')
                
                for i, product in enumerate(products[:10]):
                    try:
                        name_elem = product.select_one('.product-name, .name, h3, h4, a')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2 and name not in ['Mall', 'Education', 'Job', 'Software', 'Interior']:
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
    
    def _search_medicommall_working(self, material_name):
        """메디컴몰 작업 버전 - 검색 문제 해결"""
        results = []
        try:
            self.logger.info(f"메디컴몰 검색 시작: {material_name}")
            
            if not self.driver:
                self._init_driver()
            
            if not self.driver:
                return results
            
            # 1. 메인 페이지로 이동
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(5)
            
            # 2. 로그인 상태 확인
            try:
                logout_btn = self.driver.find_element(By.CSS_SELECTOR, "a[href*='logout'], a:contains('로그아웃')")
                self.logger.info("메디컴몰: 로그인 상태 확인됨 (로그아웃 버튼 발견)")
            except:
                self.logger.warning("메디컴몰: 로그아웃 상태입니다. 로그인이 필요합니다.")
            
            # 3. 검색창 찾기
            search_box = None
            try:
                search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
                self.logger.info("검색창 발견: input[name='keyword']")
            except:
                self.logger.error("검색창을 찾을 수 없음")
                return results
            
            # 4. 검색어 입력 및 검색 실행
            search_box.clear()
            search_box.send_keys(material_name)
            time.sleep(3)
            
            # 검색 버튼 클릭
            try:
                search_btn = self.driver.find_element(By.CSS_SELECTOR, "input#btnSearchTop")
                self.driver.execute_script("arguments[0].click();", search_btn)
                self.logger.info("검색 버튼 클릭: input#btnSearchTop")
            except:
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                self.logger.info("Enter 키로 검색 실행")
            
            time.sleep(8)  # 대기 시간 증가
            
            # 5. 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 페이지 소스 저장 (디버그용)
            with open("medicommall_working_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("메디컴몰 HTML 저장: medicommall_working_debug.html")
            
            # 메디컴몰 상품 컨테이너 (실제 구조에 맞게 수정)
            products = soup.select("div.item-display.type-gallery .list ul li")
            
            if not products:
                self.logger.warning("상품을 찾을 수 없음")
                return results
            
            self.logger.info(f"메디컴몰 상품 컨테이너 찾음: div.item-display.type-gallery .list ul li - {len(products)}개")
            
            for i, product in enumerate(products):
                try:
                    # 상품명 추출 (실제 구조에 맞게 수정)
                    name_elem = product.select_one("div.txt strong")
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        
                        # 가격 추출 (실제 구조에 맞게 수정)
                        price = 0
                        price_elem = product.select_one("div.price span.cost strong")
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            
                            # "회원가입 후 구매가능" 메시지 확인
                            if "회원가입 후 구매가능" in price_text:
                                self.logger.info(f"메디컴몰 로그인 필요 상품: {name}")
                                results.append({
                                    'name': name,
                                    'price': 0,
                                    'site': '메디컴몰',
                                    'note': '회원가입 후 구매가능'
                                })
                            else:
                                # 실제 가격이 있는 경우
                                price = self._extract_price(price_text)
                                if price > 0:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '메디컴몰'
                                    })
                                    self.logger.info(f"메디컴몰 상품 {i+1}: {name} - {price:,}원")
                                else:
                                    results.append({
                                        'name': name,
                                        'price': 0,
                                        'site': '메디컴몰',
                                        'note': '가격 정보 없음'
                                    })
                                    self.logger.info(f"메디컴몰 상품 {i+1}: {name} - 가격 정보 없음")
                            
                except Exception as e:
                    self.logger.error(f"메디컴몰 상품 {i+1} 파싱 실패: {e}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"메디컴몰 검색 실패: {e}")
        
        self.logger.info(f"메디컴몰 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_edent_working(self, material_name):
        """이덴트 작업 버전"""
        results = []
        try:
            self.logger.info(f"이덴트 검색 시작: {material_name}")
            
            if not self.driver:
                self._init_driver()
            
            if not self.driver:
                return results
            
            # 1. 메인 페이지로 이동
            self.driver.get("https://www.edent.co.kr")
            time.sleep(5)
            
            # 2. 검색창 찾기
            search_box = None
            try:
                search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
                self.logger.info("검색창 발견: input[name='keyword']")
            except:
                self.logger.error("검색창을 찾을 수 없음")
                return results
            
            # 3. 검색어 입력 및 검색 실행
            search_box.clear()
            search_box.send_keys(material_name)
            time.sleep(3)
            
            # 검색 버튼 클릭
            try:
                search_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                self.driver.execute_script("arguments[0].click();", search_btn)
                self.logger.info("검색 버튼 클릭 완료")
            except:
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                self.logger.info("Enter 키로 검색 실행")
            
            time.sleep(5)
            
            # 4. 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 이덴트 상품 컨테이너
            products = soup.select(".product-item, .item, [class*='product'], [class*='item']")
            
            for i, product in enumerate(products[:20]):
                try:
                    # 상품명 추출
                    name_elem = product.select_one(".product-name, .name, h3, h4, a")
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        
                        # 가격 추출
                        price = 0
                        price_elem = product.select_one(".price, .cost, .amount, [class*='price']")
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            price = self._extract_price(price_text)
                        
                        if name and len(name) > 2:
                            if price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '이덴트'
                                })
                                self.logger.info(f"이덴트 상품 {i+1}: {name} - {price:,}원")
                            else:
                                results.append({
                                    'name': name,
                                    'price': 0,
                                    'site': '이덴트',
                                    'note': '가격 정보 없음'
                                })
                                self.logger.info(f"이덴트 상품 {i+1}: {name} - 가격 정보 없음")
                            
                except Exception as e:
                    self.logger.error(f"이덴트 상품 {i+1} 파싱 실패: {e}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"이덴트 검색 실패: {e}")
        
        self.logger.info(f"이덴트 검색 완료: {len(results)}개 결과")
        return results

def test_working_scraper():
    """작업 스크래퍼 테스트"""
    print("=== 작업 스크래퍼 테스트 ===")
    
    scraper = WorkingDentalScraper(headless=False)
    
    try:
        material_name = "마스크"
        
        # 메디컴몰 테스트
        print(f"\n1. 메디컴몰 검색: {material_name}")
        medicommall_results = scraper.search_material("메디컴몰", material_name)
        print(f"메디컴몰 결과: {len(medicommall_results)}개")
        for product in medicommall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원 {product.get('note', '')}")
        
        # 덴올 테스트
        print(f"\n2. 덴올 검색: {material_name}")
        denall_results = scraper.search_material("덴올", material_name)
        print(f"덴올 결과: {len(denall_results)}개")
        for product in denall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원 {product.get('note', '')}")
        
        # DV몰 테스트
        print(f"\n3. DV몰 검색: {material_name}")
        dvmall_results = scraper.search_material("DV몰", material_name)
        print(f"DV몰 결과: {len(dvmall_results)}개")
        for product in dvmall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원 {product.get('note', '')}")
        
        # 블루팜코리아 테스트
        print(f"\n4. 블루팜코리아 검색: {material_name}")
        bluepharm_results = scraper.search_material("블루팜코리아", material_name)
        print(f"블루팜코리아 결과: {len(bluepharm_results)}개")
        for product in bluepharm_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원 {product.get('note', '')}")
        
        # 이덴트 테스트
        print(f"\n5. 이덴트 검색: {material_name}")
        edent_results = scraper.search_material("이덴트", material_name)
        print(f"이덴트 결과: {len(edent_results)}개")
        for product in edent_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원 {product.get('note', '')}")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    test_working_scraper() 