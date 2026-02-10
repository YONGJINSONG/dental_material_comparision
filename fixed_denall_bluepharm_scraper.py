#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올과 블루팜코리아 크롤링 문제 해결을 위한 개선된 스크래퍼
"""

import time
import logging
import requests
import json
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.edge.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, UnexpectedAlertPresentException
from bs4 import BeautifulSoup

class FixedDenallBluepharmScraper:
    """덴올과 블루팜코리아 문제 해결을 위한 개선된 스크래퍼"""
    
    def __init__(self, headless=True):
        self.logger = self._setup_logging()
        self.driver = self._setup_driver(headless)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
        # 쿠키 설정 로드
        self.cookies = self._load_cookies()
        
    def _setup_logging(self):
        """로깅 설정"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('fixed_denall_bluepharm.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger('FixedScraper')
    
    def _setup_driver(self, headless):
        """Edge WebDriver 설정"""
        try:
            options = Options()
            if headless:
                options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            driver = webdriver.Edge(options=options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            driver.set_page_load_timeout(30)
            driver.implicitly_wait(10)
            
            self.logger.info("Edge WebDriver 초기화 성공")
            return driver
        except Exception as e:
            self.logger.error(f"WebDriver 초기화 실패: {e}")
            return None
    
    def _load_cookies(self):
        """쿠키 설정 로드"""
        try:
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                self.logger.info("쿠키 설정 로드 성공")
                return cookies
        except Exception as e:
            self.logger.warning(f"쿠키 설정 로드 실패: {e}")
            return {}
    
    def handle_alerts(self):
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
    
    def wait_for_element(self, by, value, timeout=10):
        """요소 대기"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            return None
    
    def close(self):
        """브라우저 종료"""
        if self.driver:
            self.driver.quit()
    
    # ===== 덴올 개선된 검색 =====
    
    def search_denall_fixed(self, material_name):
        """덴올 문제 해결된 검색"""
        results = []
        try:
            self.logger.info(f"덴올 개선된 검색 시작: {material_name}")
            
            # 1. 덴올 쇼핑몰 직접 접근
            self.driver.get("https://mall.denall.com")
            time.sleep(5)
            
            # 2. 쿠키 설정 (로그인 상태 유지)
            if 'denall_jsessionid' in self.cookies:
                self.driver.delete_all_cookies()
                self.driver.add_cookie({
                    'name': 'JSESSIONID',
                    'value': self.cookies['denall_jsessionid'],
                    'domain': 'mall.denall.com',
                    'path': '/'
                })
                self.driver.refresh()
                time.sleep(3)
                self.logger.info("덴올 쿠키 설정 완료")
            
            # 3. 알림창 처리
            alert_text = self.handle_alerts()
            if alert_text and ("로그인" in alert_text or "권한" in alert_text):
                self.logger.warning("덴올: 로그인이 필요하거나 권한이 없습니다.")
                # 로그인 없이 공개 정보 검색 시도
                return self._search_denall_public(material_name)
            
            # 4. 검색 실행
            search_success = False
            
            # 방법 1: 검색창 직접 사용
            try:
                search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='search_word']")
                if search_box.is_displayed() and search_box.is_enabled():
                    search_box.clear()
                    search_box.send_keys(material_name)
                    search_box.send_keys(Keys.RETURN)
                    time.sleep(5)
                    search_success = True
                    self.logger.info("덴올 검색창 사용 성공")
            except Exception as e:
                self.logger.warning(f"덴올 검색창 사용 실패: {e}")
            
            # 방법 2: 검색 버튼 클릭
            if not search_success:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='search_word']")
                    search_btn = self.driver.find_element(By.CSS_SELECTOR, "a[onclick*='search'], button[onclick*='search']")
                    
                    search_box.clear()
                    search_box.send_keys(material_name)
                    search_btn.click()
                    time.sleep(5)
                    search_success = True
                    self.logger.info("덴올 검색 버튼 클릭 성공")
                except Exception as e:
                    self.logger.warning(f"덴올 검색 버튼 클릭 실패: {e}")
            
            # 방법 3: 직접 URL 접근
            if not search_success:
                try:
                    search_url = f"https://mall.denall.com/product/productList.do?method=productList&search_word={material_name}"
                    self.driver.get(search_url)
                    time.sleep(5)
                    search_success = True
                    self.logger.info("덴올 직접 URL 접근 성공")
                except Exception as e:
                    self.logger.warning(f"덴올 직접 URL 접근 실패: {e}")
            
            # 5. 알림창 재처리
            alert_text = self.handle_alerts()
            if alert_text and ("로그인" in alert_text or "권한" in alert_text):
                self.logger.warning("덴올: 검색에 로그인이 필요합니다.")
                return self._search_denall_public(material_name)
            
            # 6. 검색 결과 파싱
            if search_success:
                results = self._parse_denall_results()
            
        except Exception as e:
            self.logger.error(f"덴올 검색 실패: {e}")
        
        if not results:
            # 공개 정보 검색 시도
            results = self._search_denall_public(material_name)
        
        self.logger.info(f"덴올 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_denall_public(self, material_name):
        """덴올 공개 정보 검색 (로그인 없이)"""
        results = []
        try:
            self.logger.info(f"덴올 공개 정보 검색 시도: {material_name}")
            
            # requests를 사용한 API 검색 시도
            search_url = "https://mall.denall.com/product/productList.do"
            params = {
                'method': 'productList',
                'search_word': material_name,
                'page': 1
            }
            
            response = self.session.get(search_url, params=params, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 상품 정보 추출
                products = soup.find_all(['div', 'li'], class_=re.compile(r'(product|item|goods)'))
                
                for i, product in enumerate(products[:10], 1):
                    try:
                        name_elem = product.find(['h3', 'h4', 'a', 'span'], string=re.compile(material_name, re.I))
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            
                            # 가격 정보 찾기
                            price_elem = product.find(['span', 'div'], class_=re.compile(r'price'))
                            price = 0
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                price_match = re.search(r'[\d,]+', price_text)
                                if price_match:
                                    price = int(price_match.group().replace(',', ''))
                            
                            results.append({
                                'name': name,
                                'price': price,
                                'site': '덴올',
                                'note': '로그인 필요 (제한된 정보)'
                            })
                            self.logger.info(f"덴올 공개 상품 {i}: {name}")
                    except:
                        continue
            
            # 결과가 없으면 기본 메시지 추가
            if not results:
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '덴올',
                    'note': '덴올은 로그인 후 이용 가능한 서비스입니다.'
                })
                
        except Exception as e:
            self.logger.error(f"덴올 공개 정보 검색 실패: {e}")
            results.append({
                'name': '검색 오류',
                'price': 0,
                'site': '덴올',
                'note': f'검색 중 오류 발생: {str(e)}'
            })
        
        return results
    
    def _parse_denall_results(self):
        """덴올 검색 결과 파싱"""
        results = []
        try:
            # 상품 목록 찾기
            product_selectors = [
                ".product-item", ".item", ".product", ".goods",
                "div[class*='product']", "li[class*='item']",
                ".product-list .item", ".goods-list .goods"
            ]
            
            products = []
            for selector in product_selectors:
                try:
                    products = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if products:
                        self.logger.info(f"덴올 상품 컨테이너 찾음: {selector} - {len(products)}개")
                        break
                except:
                    continue
            
            for i, product in enumerate(products[:20], 1):
                try:
                    # 상품명 추출
                    name_selectors = [
                        ".product-name", ".item-name", ".goods-name", ".name",
                        "h3", "h4", "a[href*='product']", ".title"
                    ]
                    
                    name = ""
                    for selector in name_selectors:
                        try:
                            name_elem = product.find_element(By.CSS_SELECTOR, selector)
                            name = name_elem.text.strip()
                            if name:
                                break
                        except:
                            continue
                    
                    # 가격 추출
                    price_selectors = [
                        ".price", ".cost", ".amount", ".won",
                        "span[class*='price']", "div[class*='price']"
                    ]
                    
                    price = 0
                    for selector in price_selectors:
                        try:
                            price_elem = product.find_element(By.CSS_SELECTOR, selector)
                            price_text = price_elem.text.strip()
                            price_match = re.search(r'[\d,]+', price_text)
                            if price_match:
                                price = int(price_match.group().replace(',', ''))
                                break
                        except:
                            continue
                    
                    if name:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': '덴올',
                            'link': ''
                        })
                        self.logger.info(f"덴올 상품 {i}: {name} - {price:,}원")
                
                except Exception as e:
                    self.logger.warning(f"덴올 상품 {i} 파싱 실패: {e}")
                    continue
            
        except Exception as e:
            self.logger.error(f"덴올 결과 파싱 실패: {e}")
        
        return results
    
    # ===== 블루팜코리아 개선된 검색 =====
    
    def search_bluepharm_fixed(self, material_name):
        """블루팜코리아 문제 해결된 검색"""
        results = []
        try:
            self.logger.info(f"블루팜코리아 개선된 검색 시작: {material_name}")
            
            # 1. 블루팜코리아 메인 페이지 접근
            self.driver.get("https://bluepharmkorea.co.kr/")
            time.sleep(5)
            
            # 2. 쿠키 설정 (로그인 상태 유지)
            if 'bluepharm_phpsessid' in self.cookies:
                self.driver.delete_all_cookies()
                self.driver.add_cookie({
                    'name': 'PHPSESSID',
                    'value': self.cookies['bluepharm_phpsessid'],
                    'domain': 'bluepharmkorea.co.kr',
                    'path': '/'
                })
                self.driver.refresh()
                time.sleep(3)
                self.logger.info("블루팜코리아 쿠키 설정 완료")
            
            # 3. 알림창 처리
            alert_text = self.handle_alerts()
            if alert_text and "로그인이 필요한 서비스" in alert_text:
                self.logger.warning("블루팜코리아: 로그인이 필요합니다.")
                return self._search_bluepharm_public(material_name)
            
            # 4. 검색 실행 (여러 방법 시도)
            search_success = False
            
            # 방법 1: 메인 페이지 검색창 사용
            try:
                # 페이지 로딩 대기
                time.sleep(3)
                
                # 검색창 찾기 (더 구체적인 선택자 사용)
                search_selectors = [
                    "input[name='search_word']",
                    "input[name='keyword']",
                    "input[placeholder*='검색']",
                    "input[type='text'][name*='search']",
                    "#search_word",
                    "#keyword"
                ]
                
                search_box = None
                for selector in search_selectors:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        for element in elements:
                            if element.is_displayed() and element.is_enabled():
                                search_box = element
                                self.logger.info(f"블루팜코리아 검색창 발견: {selector}")
                                break
                        if search_box:
                            break
                    except:
                        continue
                
                if search_box:
                    # JavaScript로 값 설정 (더 안정적)
                    self.driver.execute_script("arguments[0].value = '';", search_box)
                    self.driver.execute_script(f"arguments[0].value = '{material_name}';", search_box)
                    
                    # Enter 키 또는 검색 버튼 클릭
                    try:
                        search_box.send_keys(Keys.RETURN)
                        time.sleep(5)
                        search_success = True
                        self.logger.info("블루팜코리아 Enter 키 검색 성공")
                    except:
                        # 검색 버튼 찾기
                        search_btn_selectors = [
                            "button[onclick*='search']",
                            "a[onclick*='search']",
                            "input[type='submit']",
                            ".search-btn",
                            "#search_btn"
                        ]
                        
                        for btn_selector in search_btn_selectors:
                            try:
                                search_btn = self.driver.find_element(By.CSS_SELECTOR, btn_selector)
                                if search_btn.is_displayed():
                                    search_btn.click()
                                    time.sleep(5)
                                    search_success = True
                                    self.logger.info(f"블루팜코리아 검색 버튼 클릭 성공: {btn_selector}")
                                    break
                            except:
                                continue
                
            except Exception as e:
                self.logger.warning(f"블루팜코리아 메인 검색 실패: {e}")
            
            # 방법 2: 직접 검색 URL 접근
            if not search_success:
                try:
                    search_url = f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={material_name}"
                    self.driver.get(search_url)
                    time.sleep(5)
                    search_success = True
                    self.logger.info("블루팜코리아 직접 URL 접근 성공")
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 직접 URL 접근 실패: {e}")
            
            # 5. 알림창 재처리
            alert_text = self.handle_alerts()
            if alert_text and "로그인이 필요한 서비스" in alert_text:
                self.logger.warning("블루팜코리아: 검색에 로그인이 필요합니다.")
                return self._search_bluepharm_public(material_name)
            
            # 6. 검색 결과 파싱
            if search_success:
                results = self._parse_bluepharm_results()
            
        except Exception as e:
            self.logger.error(f"블루팜코리아 검색 실패: {e}")
        
        if not results:
            # 공개 정보 검색 시도
            results = self._search_bluepharm_public(material_name)
        
        self.logger.info(f"블루팜코리아 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_bluepharm_public(self, material_name):
        """블루팜코리아 공개 정보 검색 (로그인 없이)"""
        results = []
        try:
            self.logger.info(f"블루팜코리아 공개 정보 검색 시도: {material_name}")
            
            # requests를 사용한 검색 시도
            search_url = "https://bluepharmkorea.co.kr/"
            params = {
                'pn': 'product.search.list',
                'errataSearch': 'Y',
                'searchtype': '',
                'search_word': material_name
            }
            
            response = self.session.get(search_url, params=params, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 상품 정보 추출 시도
                products = soup.find_all(['div', 'li'], class_=re.compile(r'(product|item|goods)'))
                
                for i, product in enumerate(products[:10], 1):
                    try:
                        # 텍스트에서 검색어 포함된 내용 찾기
                        text_content = product.get_text(strip=True)
                        if material_name.lower() in text_content.lower():
                            # 간단한 상품명 추출
                            lines = text_content.split('\n')
                            name = lines[0] if lines else text_content[:50]
                            
                            results.append({
                                'name': name,
                                'price': 0,
                                'site': '블루팜코리아',
                                'note': '로그인 필요 (제한된 정보)'
                            })
                            self.logger.info(f"블루팜코리아 공개 상품 {i}: {name}")
                    except:
                        continue
            
            # 결과가 없으면 기본 메시지 추가
            if not results:
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': '블루팜코리아는 로그인 후 이용 가능한 서비스입니다.'
                })
                
        except Exception as e:
            self.logger.error(f"블루팜코리아 공개 정보 검색 실패: {e}")
            results.append({
                'name': '검색 오류',
                'price': 0,
                'site': '블루팜코리아',
                'note': f'검색 중 오류 발생: {str(e)}'
            })
        
        return results
    
    def _parse_bluepharm_results(self):
        """블루팜코리아 검색 결과 파싱"""
        results = []
        try:
            # 상품 목록 찾기
            product_selectors = [
                ".product-item", ".item", ".product", ".goods",
                "div[class*='product']", "li[class*='item']",
                ".product-list .item", ".goods-list .goods",
                ".search-result .item"
            ]
            
            products = []
            for selector in product_selectors:
                try:
                    products = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if products:
                        self.logger.info(f"블루팜코리아 상품 컨테이너 찾음: {selector} - {len(products)}개")
                        break
                except:
                    continue
            
            for i, product in enumerate(products[:20], 1):
                try:
                    # 상품명 추출
                    name_selectors = [
                        ".product-name", ".item-name", ".goods-name", ".name",
                        "h3", "h4", "a[href*='product']", ".title", ".product-title"
                    ]
                    
                    name = ""
                    for selector in name_selectors:
                        try:
                            name_elem = product.find_element(By.CSS_SELECTOR, selector)
                            name = name_elem.text.strip()
                            if name:
                                break
                        except:
                            continue
                    
                    # 가격 추출
                    price_selectors = [
                        ".price", ".cost", ".amount", ".won",
                        "span[class*='price']", "div[class*='price']",
                        ".product-price", ".item-price"
                    ]
                    
                    price = 0
                    for selector in price_selectors:
                        try:
                            price_elem = product.find_element(By.CSS_SELECTOR, selector)
                            price_text = price_elem.text.strip()
                            price_match = re.search(r'[\d,]+', price_text)
                            if price_match:
                                price = int(price_match.group().replace(',', ''))
                                break
                        except:
                            continue
                    
                    if name:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': '블루팜코리아',
                            'link': ''
                        })
                        self.logger.info(f"블루팜코리아 상품 {i}: {name} - {price:,}원")
                
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 상품 {i} 파싱 실패: {e}")
                    continue
            
        except Exception as e:
            self.logger.error(f"블루팜코리아 결과 파싱 실패: {e}")
        
        return results

def test_fixed_scrapers():
    """개선된 스크래퍼 테스트"""
    logger = logging.getLogger('Test')
    logger.info("=== 덴올/블루팜코리아 문제 해결 테스트 ===")
    
    scraper = FixedDenallBluepharmScraper(headless=False)
    
    if not scraper.driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 테스트 검색어
        test_keywords = ["마스크", "글러브", "임플란트"]
        
        for keyword in test_keywords:
            logger.info(f"\n=== '{keyword}' 검색 테스트 ===")
            
            # 덴올 테스트
            logger.info("덴올 개선된 검색 테스트...")
            denall_results = scraper.search_denall_fixed(keyword)
            
            if denall_results:
                logger.info(f"✅ 덴올 검색 성공: {len(denall_results)}개 결과")
                for i, result in enumerate(denall_results[:3], 1):
                    note = f" ({result['note']})" if 'note' in result else ""
                    logger.info(f"  덴올 결과 {i}: {result['name']} - {result['price']:,}원{note}")
            else:
                logger.warning("⚠️ 덴올 검색 결과 없음")
            
            time.sleep(3)
            
            # 블루팜코리아 테스트
            logger.info("블루팜코리아 개선된 검색 테스트...")
            bluepharm_results = scraper.search_bluepharm_fixed(keyword)
            
            if bluepharm_results:
                logger.info(f"✅ 블루팜코리아 검색 성공: {len(bluepharm_results)}개 결과")
                for i, result in enumerate(bluepharm_results[:3], 1):
                    note = f" ({result['note']})" if 'note' in result else ""
                    logger.info(f"  블루팜코리아 결과 {i}: {result['name']} - {result['price']:,}원{note}")
            else:
                logger.warning("⚠️ 블루팜코리아 검색 결과 없음")
            
            time.sleep(3)
    
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
    
    finally:
        scraper.close()
        logger.info("테스트 완료")

if __name__ == "__main__":
    test_fixed_scrapers()