#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 로그인 문제 해결 스크래퍼
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time
import re
import logging

class MedicomMallScraper:
    def __init__(self, headless=True):
        self.logger = self._setup_logging()
        self.headless = headless
        self.driver = None
        self.is_logged_in = False
        
    def _setup_logging(self):
        """로깅 설정"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('medicommall_scraper.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def initialize_driver(self):
        """WebDriver 초기화"""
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
            self.driver.implicitly_wait(10)
            
            # 자동화 감지 방지
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.logger.info("WebDriver 초기화 성공")
            return True
            
        except Exception as e:
            self.logger.error(f"WebDriver 초기화 실패: {e}")
            return False
    
    def login(self, username, password):
        """메디컴몰 로그인"""
        if not self.driver:
            if not self.initialize_driver():
                return False
        
        try:
            self.logger.info("메디컴몰 로그인 시작")
            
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
                self.logger.error("로그인 링크를 찾을 수 없음")
                return False
            
            login_link.click()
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
                "#loginPwd",
                "#password",
                "#pw",
                "input[type='password']"
            ]
            
            for selector in password_selectors:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"비밀번호 필드 발견: {selector}")
                    break
                except:
                    continue
            
            if not username_field or not password_field:
                self.logger.error("로그인 폼 필드를 찾을 수 없음")
                return False
            
            # 로그인 정보 입력
            username_field.clear()
            username_field.send_keys(username)
            password_field.clear()
            password_field.send_keys(password)
            
            # 4. 로그인 버튼 클릭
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
                    self.logger.info(f"로그인 버튼 클릭: {selector}")
                    time.sleep(3)
                    break
                except:
                    continue
            
            # 5. 알림 처리
            try:
                alert = self.driver.switch_to.alert
                alert_text = alert.text
                alert.accept()
                self.logger.info(f"로그인 알림: {alert_text}")
                
                if "실패" in alert_text or "틀렸" in alert_text:
                    self.logger.error("로그인 실패 - 잘못된 계정 정보")
                    return False
                else:
                    self.logger.info("로그인 성공")
                    
            except:
                self.logger.info("알림이 없음 - 로그인 성공으로 간주")
            
            # 6. 로그인 성공 확인
            current_url = self.driver.current_url
            if "login" not in current_url.lower() and "member" not in current_url.lower():
                self.is_logged_in = True
                self.logger.info("로그인 성공 확인")
                return True
            else:
                self.logger.error("로그인 실패 - 여전히 로그인 페이지에 있음")
                return False
                
        except Exception as e:
            self.logger.error(f"로그인 중 오류: {e}")
            return False
    
    def search_materials(self, material_name):
        """재료 검색"""
        if not self.driver:
            self.logger.error("WebDriver가 초기화되지 않음")
            return []
        
        if not self.is_logged_in:
            self.logger.warning("로그인되지 않은 상태에서 검색 시도")
        
        results = []
        try:
            self.logger.info(f"메디컴몰 검색 시작: {material_name}")
            
            # 메인 페이지로 이동
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(3)
            
            # 검색창 찾기
            search_box = None
            search_selectors = [
                "input[name='keyword']",
                "input[name='search']",
                "input[name='q']",
                "input[type='search']",
                "input[placeholder*='검색']",
                "#keyword",
                "#search",
                "#q"
            ]
            
            for selector in search_selectors:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"검색창 발견: {selector}")
                    break
                except:
                    continue
            
            if not search_box:
                self.logger.error("검색창을 찾을 수 없음")
                return results
            
            # 검색어 입력
            search_box.clear()
            search_box.send_keys(material_name)
            time.sleep(1)
            
            # 검색 버튼 클릭
            search_btn = None
            search_btn_selectors = [
                "input#btnSearchTop",
                "button[type='submit']",
                "input[type='submit']",
                "button:contains('검색')",
                "input[value*='검색']",
                ".btn_search",
                "#btn_search"
            ]
            
            for selector in search_btn_selectors:
                try:
                    search_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                    search_btn.click()
                    self.logger.info(f"검색 버튼 클릭: {selector}")
                    time.sleep(5)
                    break
                except:
                    continue
            
            # 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 상품 목록 찾기
            products = soup.select('div.item-display li')
            self.logger.info(f"발견된 상품 수: {len(products)}")
            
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
                    
                    # 다양한 가격 선택자 시도
                    price_selectors = [
                        'div.price span.cost strong',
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
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                break
                    
                    if price_text:
                        # "회원가입 후 구매가능" 처리
                        if "회원가입" in price_text or "로그인" in price_text:
                            self.logger.info(f"로그인 필요 상품: {name}")
                            results.append({
                                'name': name,
                                'price': 0,
                                'site': '메디컴몰',
                                'note': '로그인 필요'
                            })
                        else:
                            # 실제 가격 추출
                            price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                            if price_match:
                                price = int(price_match.group().replace(',', ''))
                                if price > 0:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '메디컴몰'
                                    })
                                    self.logger.info(f"상품 {i+1}: {name} - {price:,}원")
                                else:
                                    results.append({
                                        'name': name,
                                        'price': 0,
                                        'site': '메디컴몰',
                                        'note': '가격 정보 없음'
                                    })
                            else:
                                results.append({
                                    'name': name,
                                    'price': 0,
                                    'site': '메디컴몰',
                                    'note': '가격 추출 실패'
                                })
                    else:
                        results.append({
                            'name': name,
                            'price': 0,
                            'site': '메디컴몰',
                            'note': '가격 요소 없음'
                        })
                    
                except Exception as e:
                    self.logger.error(f"상품 {i+1} 파싱 실패: {e}")
                    continue
            
            self.logger.info(f"메디컴몰 검색 완료: {len(results)}개 결과")
            return results
            
        except Exception as e:
            self.logger.error(f"메디컴몰 검색 실패: {e}")
            return results
    
    def close(self):
        """WebDriver 종료"""
        if self.driver:
            self.driver.quit()
            self.logger.info("WebDriver 종료")

def test_medicommall_scraper():
    """메디컴몰 스크래퍼 테스트"""
    scraper = MedicomMallScraper(headless=False)
    
    try:
        # 로그인 (실제 계정 정보로 변경 필요)
        username = "test_user"  # 실제 아이디로 변경
        password = "test_password"  # 실제 비밀번호로 변경
        
        login_success = scraper.login(username, password)
        
        if login_success:
            print("✅ 로그인 성공")
            
            # 검색 테스트
            results = scraper.search_materials("마스크")
            
            print(f"\n검색 결과: {len(results)}개")
            for i, result in enumerate(results[:5]):  # 처음 5개만 출력
                print(f"{i+1}. {result['name']} - {result['price']:,}원 ({result.get('note', '')})")
        else:
            print("❌ 로그인 실패")
            
    except Exception as e:
        print(f"테스트 중 오류: {e}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    test_medicommall_scraper() 