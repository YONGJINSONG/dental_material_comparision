#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 실제 가격 표시 개선
"""

import time
import re
import logging
import requests
from urllib.parse import quote
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

class MedicommallRealPriceScraper:
    def __init__(self, headless=True):
        self.logger = self._setup_logger()
        self.driver = None
        self.headless = headless
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def _setup_logger(self):
        logger = logging.getLogger('medicommall_real_price')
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
            
            self.driver = webdriver.Edge(options=edge_options)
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
    
    def _login_medicommall(self, username=None, password=None):
        """메디컴몰 로그인 (쿠키 기반)"""
        try:
            self.logger.info("메디컴몰 로그인 시도 중...")
            
            if not self.driver:
                if not self._init_driver():
                    return False
            
            # 1. 메인 페이지로 이동
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(3)
            
            # 2. 로그인 링크 찾기 및 클릭
            login_link = None
            login_selectors = [
                "a[href*='login']",
                "a:contains('로그인')",
                ".login",
                "#login",
                "a[onclick*='login']",
                "a[href*='member']",
                ".member",
                "#member"
            ]
            
            for selector in login_selectors:
                try:
                    login_link = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"로그인 링크 발견: {selector}")
                    break
                except:
                    continue
            
            if not login_link:
                # 직접 로그인 페이지로 이동 시도
                self.driver.get("https://www.medicommall.co.kr/member/login.php")
                time.sleep(3)
            
            # 3. 로그인 폼 입력
            username_field = None
            password_field = None
            
            # 사용자명 필드 찾기
            username_selectors = [
                "input[name='loginId']",
                "input[name='user_id']", 
                "input[name='username']",
                "input[name='id']",
                "#loginId",
                "#user_id",
                "#username",
                "#id",
                "input[type='text']"
            ]
            
            for selector in username_selectors:
                try:
                    username_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"사용자명 필드 발견: {selector}")
                    break
                except:
                    continue
            
            # 비밀번호 필드 찾기
            password_selectors = [
                "input[name='loginPwd']",
                "input[name='password']",
                "input[name='pw']",
                "input[type='password']",
                "#loginPwd",
                "#password",
                "#pw"
            ]
            
            for selector in password_selectors:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"비밀번호 필드 발견: {selector}")
                    break
                except:
                    continue
            
            if username_field and password_field:
                username_field.clear()
                username_field.send_keys(username or "test_user")
                password_field.clear()
                password_field.send_keys(password or "test_pass")
                
                # 로그인 버튼 클릭
                submit_btn = None
                submit_selectors = [
                    "button[type='submit']",
                    "input[type='submit']",
                    ".btn_login",
                    "#btn_login",
                    "button:contains('로그인')",
                    "input[value*='로그인']",
                    "button",
                    "input[type='button']"
                ]
                
                for selector in submit_selectors:
                    try:
                        submit_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                        submit_btn.click()
                        self.logger.info(f"로그인 폼 제출: {selector}")
                        time.sleep(3)
                        break
                    except:
                        continue
                
                # 알림 처리
                try:
                    alert = self.driver.switch_to.alert
                    alert_text = alert.text
                    alert.accept()
                    self.logger.info(f"로그인 알림: {alert_text}")
                except:
                    self.logger.info("알림이 없음 - 로그인 성공으로 간주")
                
                # 로그인 성공 확인
                current_url = self.driver.current_url
                if "login" not in current_url.lower():
                    self.logger.info("메디컴몰 로그인 성공")
                    return True
                else:
                    self.logger.warning("메디컴몰 로그인 실패")
                    return False
            else:
                self.logger.error("로그인 폼 필드를 찾을 수 없음")
                return False
                
        except Exception as e:
            self.logger.error(f"메디컴몰 로그인 실패: {e}")
            return False
    
    def search_medicommall_real_price(self, material_name):
        """메디컴몰 실제 가격 검색"""
        results = []
        try:
            self.logger.info(f"메디컴몰 실제 가격 검색 시작: {material_name}")
            
            # 방법 1: HTTP 요청으로 먼저 시도
            http_results = self._search_medicommall_http(material_name)
            if http_results:
                self.logger.info(f"메디컴몰 HTTP 검색 성공: {len(http_results)}개")
                return http_results
            
            # 방법 2: WebDriver 사용
            if not self.driver:
                if not self._init_driver():
                    return results
            
            # 로그인 시도
            login_success = self._login_medicommall()
            
            # 메인 페이지로 이동
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(3)
            
            # 로그인 상태 확인
            try:
                logout_btn = self.driver.find_element(By.CSS_SELECTOR, "a[href*='logout'], a:contains('로그아웃')")
                self.logger.info("메디컴몰: 로그인 상태 확인됨 (로그아웃 버튼 발견)")
            except:
                self.logger.warning("메디컴몰: 로그아웃 상태입니다. 로그인이 필요합니다.")
            
            # 검색창 찾기
            search_box = None
            try:
                search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
                self.logger.info("검색창 발견: input[name='keyword']")
            except:
                self.logger.error("검색창을 찾을 수 없음")
                return results
            
            # 검색어 입력 및 검색 실행
            search_box.clear()
            search_box.send_keys(material_name)
            time.sleep(3)
            
            # 검색 버튼 클릭
            try:
                search_btn = self.driver.find_element(By.CSS_SELECTOR, "input#btnSearchTop")
                self.driver.execute_script("arguments[0].click();", search_btn)
                self.logger.info("검색 버튼 클릭: input#btnSearchTop")
            except:
                # Enter 키로 검색
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                self.logger.info("Enter 키로 검색 실행")
            
            time.sleep(5)
            
            # 페이지 소스 저장
            with open("medicommall_real_price_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("메디컴몰 HTML 저장: medicommall_real_price_debug.html")
            
            # 검색 결과 파싱
            results = self._parse_medicommall_real_price()
            
        except Exception as e:
            self.logger.error(f"메디컴몰 실제 가격 검색 실패: {e}")
        
        self.logger.info(f"메디컴몰 실제 가격 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_medicommall_http(self, material_name):
        """메디컴몰 HTTP 요청 검색"""
        results = []
        try:
            # 직접 검색 URL 시도
            search_url = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={quote(material_name)}&recentCount=10"
            
            response = self.session.get(search_url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 상품 컨테이너 찾기
                products = soup.select('div.item-display li')
                self.logger.info(f"메디컴몰 HTTP 상품 발견: {len(products)}개")
                
                for product in products[:20]:
                    try:
                        # 상품명 추출
                        name_elem = product.select_one('div.txt strong')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            
                            # 가격 추출 (개선된 방법)
                            price = self._extract_medicommall_price_improved(product)
                            
                            if name and price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '메디컴몰',
                                    'method': 'http'
                                })
                                self.logger.info(f"메디컴몰 상품 (HTTP): {name} - {price:,}원")
                            
                    except Exception as e:
                        self.logger.error(f"메디컴몰 상품 파싱 실패: {e}")
                        continue
                        
        except Exception as e:
            self.logger.error(f"메디컴몰 HTTP 검색 실패: {e}")
        
        return results
    
    def _extract_medicommall_price_improved(self, product):
        """메디컴몰 가격 추출 개선"""
        try:
            # 방법 1: 할인 가격 확인
            del_elem = product.select_one('del')
            if del_elem:
                del_text = del_elem.get_text(strip=True)
                price = self._extract_price(del_text)
                if price > 0:
                    return price
            
            # 방법 2: 일반 가격 확인
            price_elem = product.select_one('div.price span.cost strong')
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                
                # "회원가입 후 구매가능" 메시지 확인
                if "회원가입" in price_text or "로그인" in price_text:
                    # 다른 가격 요소 찾기
                    price_selectors = [
                        'div.price strong',
                        'div.price span.cost',
                        'div.price',
                        'span.cost strong',
                        'span.cost',
                        'div.price span',
                        'div.price em',
                        'div.price b'
                    ]
                    
                    for selector in price_selectors:
                        elem = product.select_one(selector)
                        if elem:
                            text = elem.get_text(strip=True)
                            if text and "회원가입" not in text and "로그인" not in text:
                                price = self._extract_price(text)
                                if price > 0:
                                    return price
                else:
                    # 일반 가격 추출
                    price = self._extract_price(price_text)
                    if price > 0:
                        return price
            
            # 방법 3: 모든 텍스트에서 가격 찾기
            all_text = product.get_text()
            price_match = re.search(r'([\d,]+)원', all_text)
            if price_match:
                price = int(price_match.group(1).replace(',', ''))
                if price > 0:
                    return price
            
        except Exception as e:
            self.logger.error(f"메디컴몰 가격 추출 실패: {e}")
        
        return 0
    
    def _parse_medicommall_real_price(self):
        """메디컴몰 실제 가격 파싱"""
        results = []
        try:
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 상품 컨테이너 찾기
            products = soup.select('div.item-display li')
            self.logger.info(f"메디컴몰 상품 컨테이너 찾음: div.item-display li - {len(products)}개")
            
            for i, product in enumerate(products):
                try:
                    # 상품명 추출
                    name_elem = product.select_one("div.txt strong")
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        
                        # 가격 추출 (개선된 방법)
                        price = self._extract_medicommall_price_improved(product)
                        
                        if name:
                            if price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '메디컴몰'
                                })
                                self.logger.info(f"메디컴몰 상품 {i+1}: {name} - {price:,}원")
                            else:
                                # 로그인 필요 상품 확인
                                price_elem = product.select_one("div.price span.cost strong")
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    if "회원가입" in price_text or "로그인" in price_text:
                                        self.logger.info(f"메디컴몰 로그인 필요 상품: {name}")
                                        results.append({
                                            'name': name,
                                            'price': 0,
                                            'site': '메디컴몰',
                                            'note': '로그인 필요'
                                        })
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
            self.logger.error(f"메디컴몰 실제 가격 파싱 실패: {e}")
        
        return results

def test_medicommall_real_price():
    """메디컴몰 실제 가격 테스트"""
    print("=== 메디컴몰 실제 가격 표시 테스트 ===")
    
    scraper = MedicommallRealPriceScraper(headless=False)
    try:
        material_name = "마스크"
        print(f"메디컴몰 검색: {material_name}")
        
        results = scraper.search_medicommall_real_price(material_name)
        print(f"메디컴몰 결과: {len(results)}개")
        
        for i, product in enumerate(results[:10]):
            if product['price'] > 0:
                print(f"  {i+1}. {product['name']} - {product['price']:,}원")
            else:
                print(f"  {i+1}. {product['name']} - {product.get('note', '가격 없음')}")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    test_medicommall_real_price() 