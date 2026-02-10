import time
import logging
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, UnexpectedAlertPresentException
from bs4 import BeautifulSoup
import json
import re

class ImprovedDenallBluepharmScraper:
    """덴올과 블루팜코리아 개선된 스크래퍼"""
    
    def __init__(self, headless=True):
        self.logger = self._setup_logging()
        self.driver = self._setup_driver(headless)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
    def _setup_logging(self):
        """로깅 설정"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('improved_denall_bluepharm.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger('ImprovedScraper')
    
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
            options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            service = Service()
            driver = webdriver.Edge(service=service, options=options)
            driver.set_page_load_timeout(30)
            driver.implicitly_wait(10)
            
            self.logger.info("Edge WebDriver 초기화 성공")
            return driver
        except Exception as e:
            self.logger.error(f"WebDriver 초기화 실패: {e}")
            return None
    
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
    
    # ===== 덴올 개선 =====
    
    def login_denall_improved(self, username, password):
        """덴올 개선된 로그인"""
        try:
            self.logger.info("덴올 개선된 로그인 시도 중...")
            
            # 1. 덴올 메인 페이지 접근
            self.driver.get("https://www.denall.com")
            time.sleep(3)
            
            # 2. 알림창 처리
            self.handle_alerts()
            
            # 3. 로그인 버튼 찾기 (여러 방법 시도)
            login_button = None
            login_selectors = [
                "li.login[onclick*='loginMembers']",
                "a[onclick*='loginMembers']", 
                "button[onclick*='loginMembers']",
                "a[href*='login']",
                "button:contains('로그인')",
                ".login",
                "#login"
            ]
            
            for selector in login_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            login_button = element
                            self.logger.info(f"로그인 버튼 발견: {selector}")
                            break
                    if login_button:
                        break
                except:
                    continue
            
            if login_button:
                # JavaScript로 클릭 (더 안정적)
                self.driver.execute_script("arguments[0].click();", login_button)
                time.sleep(3)
                
                # 4. 새 창이 열렸는지 확인
                if len(self.driver.window_handles) > 1:
                    # 새 창으로 전환
                    self.driver.switch_to.window(self.driver.window_handles[-1])
                    time.sleep(2)
                
                # 5. 로그인 폼 입력
                username_field = self.wait_for_element(By.CSS_SELECTOR, "input[name='id'], input[name='user_id'], input[name='username'], input[name='login_id']")
                password_field = self.wait_for_element(By.CSS_SELECTOR, "input[name='pw'], input[name='password'], input[type='password'], input[name='login_password']")
                
                if username_field and password_field:
                    username_field.clear()
                    username_field.send_keys(username)
                    password_field.clear()
                    password_field.send_keys(password)
                    
                    # 6. 로그인 제출
                    submit_button = self.wait_for_element(By.CSS_SELECTOR, "input[type='submit'], button[type='submit'], button:contains('로그인')")
                    if submit_button:
                        submit_button.click()
                        time.sleep(3)
                    
                    # 7. 알림창 처리
                    alert_text = self.handle_alerts()
                    if alert_text and "실패" in alert_text:
                        self.logger.warning("덴올 로그인 실패")
                        return False
                    
                    # 8. 원래 창으로 돌아가기
                    if len(self.driver.window_handles) > 1:
                        self.driver.close()
                        self.driver.switch_to.window(self.driver.window_handles[0])
                        time.sleep(2)
                    
                    # 9. 로그인 상태 확인
                    if self.check_denall_login_status():
                        self.logger.info("덴올 로그인 성공")
                        return True
                    else:
                        self.logger.warning("덴올 로그인 실패")
                        return False
                else:
                    self.logger.error("덴올 로그인 폼 필드를 찾을 수 없음")
                    return False
            else:
                self.logger.error("덴올 로그인 버튼을 찾을 수 없음")
                return False
                
        except Exception as e:
            self.logger.error(f"덴올 로그인 실패: {e}")
            return False
    
    def check_denall_login_status(self):
        """덴올 로그인 상태 확인"""
        try:
            page_source = self.driver.page_source
            if "로그아웃" in page_source or "마이페이지" in page_source:
                return True
            elif "로그인" in page_source and "로그아웃" not in page_source:
                return False
            else:
                # 현재 URL 확인
                current_url = self.driver.current_url
                if "login" in current_url.lower():
                    return False
                return True
        except:
            return False
    
    def search_denall_improved(self, material_name):
        """덴올 개선된 검색"""
        results = []
        try:
            self.logger.info(f"덴올 개선된 검색 시작: {material_name}")
            
            # 1. 로그인 상태 확인
            if not self.check_denall_login_status():
                self.logger.warning("덴올: 로그인이 필요합니다.")
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '덴올',
                    'note': '덴올은 로그인이 필요한 서비스입니다.'
                })
                return results
            
            # 2. 덴올 쇼핑몰로 이동
            self.driver.get("https://mall.denall.com")
            time.sleep(5)
            
            # 3. 알림창 처리
            alert_text = self.handle_alerts()
            if alert_text and "로그인" in alert_text:
                self.logger.warning("덴올 쇼핑몰: 로그인이 필요합니다.")
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '덴올 쇼핑몰',
                    'note': '로그인이 필요한 서비스입니다.'
                })
                return results
            
            # 4. 검색창 찾기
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
                    search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"검색창 발견: {selector}")
                    break
                except:
                    continue
            
            if search_box:
                # 5. 검색 실행
                search_box.clear()
                search_box.send_keys(material_name)
                search_box.send_keys(Keys.RETURN)
                time.sleep(5)
                
                # 6. 알림창 처리
                self.handle_alerts()
                
                # 7. 검색 결과 파싱
                results = self.parse_denall_results()
            else:
                self.logger.error("덴올: 검색창을 찾을 수 없습니다.")
            
        except Exception as e:
            self.logger.error(f"덴올 검색 실패: {e}")
        
        self.logger.info(f"덴올 검색 완료: {len(results)}개 결과")
        return results
    
    def parse_denall_results(self):
        """덴올 검색 결과 파싱"""
        results = []
        try:
            # 상품 목록 찾기
            product_selectors = [
                ".item", ".product", ".goods", ".item-list li",
                "div[class*='item']", "div[class*='product']", "div[class*='goods']"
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
            
            for i, product in enumerate(products[:20], 1):  # 최대 20개
                try:
                    # 상품명 추출
                    name_selectors = [
                        ".item-name", ".product-name", ".goods-name", ".name",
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
                        "span[class*='price']", "span[class*='cost']", "span[class*='amount']"
                    ]
                    
                    price = 0
                    for selector in price_selectors:
                        try:
                            price_elem = product.find_element(By.CSS_SELECTOR, selector)
                            price_text = price_elem.text.strip()
                            # 숫자만 추출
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
    
    # ===== 블루팜코리아 개선 =====
    
    def login_bluepharm_improved(self, username, password):
        """블루팜코리아 개선된 로그인"""
        try:
            self.logger.info("블루팜코리아 개선된 로그인 시도 중...")
            
            # 1. 블루팜코리아 메인 페이지 접근
            self.driver.get("https://bluepharmkorea.co.kr/")
            time.sleep(3)
            
            # 2. 알림창 처리
            self.handle_alerts()
            
            # 3. 로그인 버튼 찾기
            login_button = None
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            for button in buttons:
                try:
                    if button.text.strip() == "로그인" and button.is_displayed():
                        login_button = button
                        break
                except:
                    continue
            
            if login_button:
                self.logger.info("블루팜코리아 로그인 버튼 발견")
                login_button.click()
                time.sleep(3)
                
                # 4. 로그인 폼 입력
                username_field = self.wait_for_element(By.CSS_SELECTOR, "input[name='login_id']")
                password_field = self.wait_for_element(By.CSS_SELECTOR, "input[name='login_password']")
                
                if username_field and password_field:
                    username_field.clear()
                    username_field.send_keys(username)
                    password_field.clear()
                    password_field.send_keys(password)
                    
                    # 5. 로그인 제출
                    submit_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                    for button in submit_buttons:
                        if button.text.strip() == "로그인":
                            button.click()
                            time.sleep(3)
                            break
                    
                    # 6. 알림창 처리
                    alert_text = self.handle_alerts()
                    if alert_text and "실패" in alert_text:
                        self.logger.warning("블루팜코리아 로그인 실패")
                        return False
                    
                    # 7. 로그인 상태 확인
                    if self.check_bluepharm_login_status():
                        self.logger.info("블루팜코리아 로그인 성공")
                        return True
                    else:
                        self.logger.warning("블루팜코리아 로그인 실패")
                        return False
                else:
                    self.logger.error("블루팜코리아 로그인 폼 필드를 찾을 수 없음")
                    return False
            else:
                self.logger.error("블루팜코리아 로그인 버튼을 찾을 수 없음")
                return False
                
        except Exception as e:
            self.logger.error(f"블루팜코리아 로그인 실패: {e}")
            return False
    
    def check_bluepharm_login_status(self):
        """블루팜코리아 로그인 상태 확인"""
        try:
            page_source = self.driver.page_source
            if "로그아웃" in page_source or "마이페이지" in page_source:
                return True
            elif "로그인" in page_source and "로그아웃" not in page_source:
                return False
            else:
                current_url = self.driver.current_url
                if "login" in current_url.lower():
                    return False
                return True
        except:
            return False
    
    def search_bluepharm_improved(self, material_name):
        """블루팜코리아 개선된 검색"""
        results = []
        try:
            self.logger.info(f"블루팜코리아 개선된 검색 시작: {material_name}")
            
            # 1. 블루팜코리아 메인 페이지 접근
            self.driver.get("https://bluepharmkorea.co.kr/")
            time.sleep(3)
            
            # 2. 알림창 처리
            alert_text = self.handle_alerts()
            if alert_text and "로그인이 필요한 서비스" in alert_text:
                self.logger.warning("블루팜코리아: 로그인이 필요한 서비스입니다.")
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': '로그인이 필요한 서비스입니다.'
                })
                return results
            
            # 3. 검색창 찾기 (여러 방법 시도)
            search_box = None
            search_selectors = [
                "input[name='search_word']",
                "input[name='keyword']",
                "input[name='q']",
                "input[placeholder*='검색']",
                "input[placeholder*='Search']",
                "input[type='text']",
                "#search",
                "#keyword",
                "input[class*='search']"
            ]
            
            for selector in search_selectors:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"블루팜코리아 검색창 발견: {selector}")
                    break
                except:
                    continue
            
            if search_box:
                # 4. 검색 실행
                search_box.clear()
                search_box.send_keys(material_name)
                search_box.send_keys(Keys.RETURN)
                time.sleep(5)
                
                # 5. 알림창 처리
                self.handle_alerts()
                
                # 6. 검색 결과 파싱
                results = self.parse_bluepharm_results()
            else:
                # 7. 직접 검색 URL 시도
                self.logger.info("검색창을 찾을 수 없어 직접 URL로 검색 시도")
                search_url = f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={material_name}"
                self.driver.get(search_url)
                time.sleep(5)
                
                # 알림창 처리
                alert_text = self.handle_alerts()
                if alert_text and "로그인이 필요한 서비스" in alert_text:
                    self.logger.warning("블루팜코리아: 로그인이 필요한 서비스입니다.")
                    results.append({
                        'name': '로그인이 필요한 서비스',
                        'price': 0,
                        'site': '블루팜코리아',
                        'note': '로그인이 필요한 서비스입니다.'
                    })
                    return results
                
                results = self.parse_bluepharm_results()
            
        except Exception as e:
            self.logger.error(f"블루팜코리아 검색 실패: {e}")
        
        self.logger.info(f"블루팜코리아 검색 완료: {len(results)}개 결과")
        return results
    
    def parse_bluepharm_results(self):
        """블루팜코리아 검색 결과 파싱"""
        results = []
        try:
            # 상품 목록 찾기
            product_selectors = [
                ".item", ".product", ".goods", ".item-list li",
                "div[class*='item']", "div[class*='product']", "div[class*='goods']",
                ".product-list .item", ".search-result .item"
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
            
            for i, product in enumerate(products[:20], 1):  # 최대 20개
                try:
                    # 상품명 추출
                    name_selectors = [
                        ".item-name", ".product-name", ".goods-name", ".name",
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
                        "span[class*='price']", "span[class*='cost']", "span[class*='amount']",
                        ".product-price", ".item-price"
                    ]
                    
                    price = 0
                    for selector in price_selectors:
                        try:
                            price_elem = product.find_element(By.CSS_SELECTOR, selector)
                            price_text = price_elem.text.strip()
                            # 숫자만 추출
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

def test_improved_scrapers():
    """개선된 스크래퍼 테스트"""
    logger = logging.getLogger('Test')
    logger.info("=== 덴올 및 블루팜코리아 개선된 스크래퍼 테스트 ===")
    
    scraper = ImprovedDenallBluepharmScraper(headless=False)
    
    if not scraper.driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 테스트 검색어
        test_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in test_keywords:
            logger.info(f"\n=== '{keyword}' 검색 테스트 ===")
            
            # 덴올 테스트
            logger.info("덴올 검색 테스트...")
            denall_results = scraper.search_denall_improved(keyword)
            
            if denall_results:
                logger.info(f"덴올 검색 성공: {len(denall_results)}개 결과")
                for i, result in enumerate(denall_results[:3], 1):
                    logger.info(f"  덴올 결과 {i}: {result['name']} - {result['price']:,}원")
            else:
                logger.warning("덴올 검색 결과 없음")
            
            time.sleep(2)
            
            # 블루팜코리아 테스트
            logger.info("블루팜코리아 검색 테스트...")
            bluepharm_results = scraper.search_bluepharm_improved(keyword)
            
            if bluepharm_results:
                logger.info(f"블루팜코리아 검색 성공: {len(bluepharm_results)}개 결과")
                for i, result in enumerate(bluepharm_results[:3], 1):
                    logger.info(f"  블루팜코리아 결과 {i}: {result['name']} - {result['price']:,}원")
            else:
                logger.warning("블루팜코리아 검색 결과 없음")
            
            time.sleep(2)
    
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
    
    finally:
        scraper.close()
        logger.info("테스트 완료")

if __name__ == "__main__":
    test_improved_scrapers() 