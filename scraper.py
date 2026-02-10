from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import time
import re
import logging
import os
from datetime import datetime

class DentalScraper:
    def __init__(self, headless=True):
        import logging
        import requests
        self.logger = logging.getLogger(__name__)
        self.driver = None
        self.headless = headless
        
        # requests session 초기화
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
        try:
            self.setup_driver()
        except Exception as e:
            self.logger.error(f"WebDriver 초기화 중 예외 발생: {e}")
            self.driver = None
        
        # 로깅 설정 (WebDriver 초기화 로그 줄이기)
        logging.basicConfig(level=logging.WARNING)
        self.logger = logging.getLogger(__name__)
    
    def setup_driver(self):
        """Edge WebDriver 설정"""
        from selenium.webdriver.edge.options import Options
        edge_options = Options()
        if self.headless:
            edge_options.add_argument("--headless")
        edge_options.add_argument("--no-sandbox")
        edge_options.add_argument("--disable-dev-shm-usage")
        edge_options.add_argument("--disable-gpu")
        edge_options.add_argument("--window-size=1920,1080")
        edge_options.add_argument("--disable-web-security")
        edge_options.add_argument("--allow-running-insecure-content")
        edge_options.add_argument("--disable-features=VizDisplayCompositor")
        # Edge LLM 오류 방지를 위한 추가 옵션
        edge_options.add_argument("--disable-features=EdgeLLM")
        edge_options.add_argument("--disable-features=OnDeviceModel")
        edge_options.add_argument("--disable-logging")
        edge_options.add_argument("--log-level=3")
        edge_options.add_argument("--silent")
        edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        edge_options.add_experimental_option('useAutomationExtension', False)
        edge_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        # 연결 풀 충돌 방지를 위한 추가 옵션
        edge_options.add_argument("--disable-background-timer-throttling")
        edge_options.add_argument("--disable-backgrounding-occluded-windows")
        edge_options.add_argument("--disable-renderer-backgrounding")
        edge_options.add_argument("--disable-features=TranslateUI")
        edge_options.add_argument("--disable-ipc-flooding-protection")
        
        try:
            # Edge WebDriver 자동 감지
            self.driver = webdriver.Edge(options=edge_options)
            self.driver.implicitly_wait(10)
            self.driver.set_page_load_timeout(60)  # 타임아웃 증가
            
            # 연결 풀 설정 (병렬 처리 시 연결 충돌 방지)
            self.driver.command_executor._commands["setTimeouts"] = ("POST", '/session/$sessionId/timeouts')
            self.driver.execute("setTimeouts", {"implicit": 10000, "pageLoad": 60000, "script": 30000})
            
            # 로그 레벨을 낮춰서 초기화 메시지 줄이기
            self.logger.debug("Edge WebDriver 초기화 성공")
        except Exception as e:
            self.logger.error(f"Edge WebDriver 초기화 실패: {e}")
            self.driver = None
            # Chrome으로 폴백
            try:
                from selenium.webdriver.chrome.options import Options as ChromeOptions
                chrome_options = ChromeOptions()
                if self.headless:
                    chrome_options.add_argument("--headless")
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--window-size=1920,1080")
                chrome_options.add_argument("--disable-web-security")
                chrome_options.add_argument("--allow-running-insecure-content")
                chrome_options.add_argument("--disable-features=VizDisplayCompositor")
                # Chrome 로깅 비활성화
                chrome_options.add_argument("--disable-logging")
                chrome_options.add_argument("--log-level=3")
                chrome_options.add_argument("--silent")
                chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
                chrome_options.add_experimental_option('useAutomationExtension', False)
                chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
                
                # 연결 풀 충돌 방지를 위한 추가 옵션
                chrome_options.add_argument("--disable-background-timer-throttling")
                chrome_options.add_argument("--disable-backgrounding-occluded-windows")
                chrome_options.add_argument("--disable-renderer-backgrounding")
                chrome_options.add_argument("--disable-features=TranslateUI")
                chrome_options.add_argument("--disable-ipc-flooding-protection")
                
                self.driver = webdriver.Chrome(options=chrome_options)
                self.driver.implicitly_wait(10)
                self.driver.set_page_load_timeout(60)  # 타임아웃 증가
                
                # 연결 풀 설정 (병렬 처리 시 연결 충돌 방지)
                self.driver.command_executor._commands["setTimeouts"] = ("POST", '/session/$sessionId/timeouts')
                self.driver.execute("setTimeouts", {"implicit": 10000, "pageLoad": 60000, "script": 30000})
                
                self.logger.debug("Chrome WebDriver로 폴백 성공")
            except Exception as e2:
                self.logger.error(f"Chrome WebDriver 초기화도 실패: {e2}")
                # Firefox로 최종 폴백 시도
                try:
                    from selenium.webdriver.firefox.options import Options as FirefoxOptions
                    firefox_options = FirefoxOptions()
                    if self.headless:
                        firefox_options.add_argument("--headless")
                    firefox_options.add_argument("--no-sandbox")
                    firefox_options.add_argument("--disable-dev-shm-usage")
                    
                    self.driver = webdriver.Firefox(options=firefox_options)
                    self.driver.implicitly_wait(10)
                    self.driver.set_page_load_timeout(60)  # 타임아웃 증가
                    
                    # 연결 풀 설정 (병렬 처리 시 연결 충돌 방지)
                    self.driver.command_executor._commands["setTimeouts"] = ("POST", '/session/$sessionId/timeouts')
                    self.driver.execute("setTimeouts", {"implicit": 10000, "pageLoad": 60000, "script": 30000})
                    
                    self.logger.debug("Firefox WebDriver로 최종 폴백 성공")
                except Exception as e3:
                    self.logger.error(f"모든 WebDriver 초기화 실패: {e3}")
                    self.driver = None
    
    def set_medicommall_cookie(self, gd5sessid_value):
        """메디컴몰 GD5SESSID 쿠키 설정 (디버깅 강화)"""
        if not self.driver:
            self.logger.error("WebDriver가 초기화되지 않아 쿠키 설정 불가")
            return False
        
        try:
            self.logger.info(f"메디컴몰 쿠키 설정 시작: GD5SESSID={gd5sessid_value[:20]}...")
            
            # 메디컴몰 메인 페이지 접속
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(3)
            
            # 기존 쿠키 확인 및 삭제
            old_cookies = self.driver.get_cookies()
            self.logger.info(f"기존 쿠키 수: {len(old_cookies)}")
            self.driver.delete_all_cookies()
            time.sleep(1)
            
            # GD5SESSID 쿠키 설정
            cookie_data = {
                'name': 'GD5SESSID',
                'value': gd5sessid_value,
                'domain': '.medicommall.co.kr',
                'path': '/'
            }
            self.driver.add_cookie(cookie_data)
            self.logger.info("GD5SESSID 쿠키 추가 완료")
            
            # 쿠키가 제대로 설정되었는지 확인
            new_cookies = self.driver.get_cookies()
            gd5sessid_found = False
            for cookie in new_cookies:
                if cookie['name'] == 'GD5SESSID':
                    gd5sessid_found = True
                    self.logger.info(f"설정된 GD5SESSID 확인: {cookie['value'][:20]}...")
                    break
            
            if not gd5sessid_found:
                self.logger.warning("GD5SESSID 쿠키가 설정되지 않았습니다. 다른 도메인으로 재시도...")
                # 다른 도메인 설정으로 재시도
                try:
                    self.driver.delete_all_cookies()
                    time.sleep(1)
                    
                    # www.medicommall.co.kr 도메인으로 시도
                    cookie_data_www = {
                        'name': 'GD5SESSID',
                        'value': gd5sessid_value,
                        'domain': 'www.medicommall.co.kr',
                        'path': '/'
                    }
                    self.driver.add_cookie(cookie_data_www)
                    self.logger.info("www.medicommall.co.kr 도메인으로 GD5SESSID 쿠키 재설정")
                    
                    # 쿠키 재확인
                    new_cookies = self.driver.get_cookies()
                    gd5sessid_found = False
                    for cookie in new_cookies:
                        if cookie['name'] == 'GD5SESSID':
                            gd5sessid_found = True
                            self.logger.info(f"재설정된 GD5SESSID 확인: {cookie['value'][:20]}...")
                            break
                    
                    if not gd5sessid_found:
                        self.logger.error("GD5SESSID 쿠키 설정 실패 (모든 도메인 시도)")
                        return False
                except Exception as e:
                    self.logger.error(f"GD5SESSID 쿠키 재설정 실패: {e}")
                    return False
            
            # 페이지 새로고침하여 쿠키 적용
            self.driver.refresh()
            time.sleep(3)
            
            # 현재 URL 확인 (마이페이지로 리다이렉트되었는지 확인)
            current_url = self.driver.current_url
            self.logger.info(f"메디컴몰 현재 URL: {current_url}")
            
            # 마이페이지로 리다이렉트된 경우 메인 페이지로 다시 이동
            if 'mypage' in current_url:
                self.logger.info("마이페이지로 리다이렉트됨, 메인 페이지로 이동")
                self.driver.get("https://www.medicommall.co.kr")
                time.sleep(2)
            
            # 페이지 소스에서 로그인 상태 미리 확인
            page_source = self.driver.page_source
            has_logout = "로그아웃" in page_source
            has_login = "로그인" in page_source
            has_mypage = "마이페이지" in page_source
            self.logger.info(f"페이지 소스 확인: 로그아웃={has_logout}, 로그인={has_login}, 마이페이지={has_mypage}")
            
            # 쿠키 설정 후 즉시 로그인 상태 확인
            if has_logout:
                self.logger.info("메디컴몰 쿠키 설정 성공 (로그아웃 버튼 발견)")
                return True
            
            # 로그인 상태 확인
            self.logger.info("메디컴몰 쿠키 설정 후 로그인 상태 확인 중...")
            login_status = self._check_medicommall_login_status()
            if login_status:
                self.logger.info("메디컴몰 쿠키 로그인 성공")
                return True
            else:
                self.logger.warning("메디컴몰 쿠키 로그인 실패")
                # 디버깅을 위해 페이지 소스 저장
                try:
                    debug_filename = f"medicommall_cookie_debug_{int(time.time())}.html"
                    with open(debug_filename, 'w', encoding='utf-8') as f:
                        f.write(self.driver.page_source)
                    self.logger.info(f"디버깅용 페이지 소스 저장: {debug_filename}")
                except Exception as e:
                    self.logger.error(f"디버깅 파일 저장 실패: {e}")
                return False
                
        except Exception as e:
            self.logger.error(f"메디컴몰 쿠키 설정 실패: {e}")
            return False
    
    def set_denall_cookie(self, access_token_value):
        """덴올 access_token을 수동으로 적용하고 세션을 새로고침합니다."""
        try:
            # 먼저 메인 페이지에서 쿠키 설정
            self.driver.get('https://www.denall.com')
            time.sleep(3)
            self.driver.delete_all_cookies()
            
            # 메인 도메인에 access_token 설정
            self.driver.add_cookie({
                'name': 'access_token', 
                'value': access_token_value, 
                'domain': 'denall.com',
                'path': '/'
            })
            
            # 쇼핑몰 페이지로 이동하여 쿠키 설정
            self.driver.get('https://mall.denall.com')
            time.sleep(3)
            
            # 쇼핑몰 도메인에 JSESSIONID 설정
            self.driver.add_cookie({
                'name': 'JSESSIONID', 
                'value': access_token_value, 
                'domain': 'mall.denall.com',
                'path': '/'
            })
            
            # lang 쿠키도 설정
            self.driver.add_cookie({
                'name': 'lang',
                'value': 'ko_KR',
                'domain': 'mall.denall.com',
                'path': '/'
            })
            
            # 페이지 새로고침하여 쿠키 적용
            self.driver.refresh()
            time.sleep(5)
            
            # Access token도 저장 (API 검색용)
            self.denall_access_token = access_token_value
            
            # 로그인 상태 확인
            if self._check_denall_login_status():
                print("덴올 세션 적용 성공!")
                self.logger.info("덴올 세션 적용 성공!")
                return True
            else:
                print("쿠키 적용 실패 또는 세션 만료.")
                self.logger.warning("덴올 쿠키 적용 실패 또는 세션 만료.")
                return False
        except Exception as e:
            self.logger.error(f"덴올 쿠키 설정 실패: {e}")
            return False
    
    def set_bluepharm_cookie(self, combined_cookies):
        """블루팜코리아 쿠키 설정 (PHPSESSID + 인증 쿠키들)"""
        if not self.driver:
            self.logger.error("WebDriver가 초기화되지 않아 쿠키 설정 불가")
            return False
        
        try:
            # 블루팜코리아 메인 페이지 접속
            self.driver.get("https://bluepharmkorea.co.kr")
            time.sleep(3)
            
            # 기존 쿠키 삭제
            self.driver.delete_all_cookies()
            
            # 쿠키 문자열을 파싱하여 개별 쿠키로 설정
            if ';' in combined_cookies:
                cookie_pairs = combined_cookies.split(';')
                for pair in cookie_pairs:
                    pair = pair.strip()
                    if '=' in pair:
                        name, value = pair.split('=', 1)
                        name = name.strip()
                        value = value.strip()
                        
                        # 주요 인증 쿠키들 설정
                        if name in ['PHPSESSID', 'AuthShopCOOKIEID', 'AuthIndividualMember', 'AuthCounterCOOKIEID', 'user_id', 'login_id', 'member_id']:
                            self.driver.add_cookie({
                                'name': name,
                                'value': value,
                                'domain': 'bluepharmkorea.co.kr',
                                'path': '/',
                            })
                            self.logger.info(f"블루팜 쿠키 설정: {name}")
            else:
                # 단일 쿠키인 경우
                if '=' in combined_cookies:
                    name, value = combined_cookies.split('=', 1)
                    self.driver.add_cookie({
                        'name': name.strip(),
                        'value': value.strip(),
                        'domain': 'bluepharmkorea.co.kr',
                        'path': '/',
                    })
            
            # 페이지 새로고침하여 쿠키 적용
            self.driver.refresh()
            time.sleep(5)
            
            # 로그인 상태 확인
            page_source = self.driver.page_source
            if "로그아웃" in page_source or "마이페이지" in page_source:
                self.logger.info("블루팜코리아 쿠키 로그인 성공")
                return True
            else:
                self.logger.warning("블루팜코리아 쿠키 로그인 실패")
                return False
                
        except Exception as e:
            self.logger.error(f"블루팜코리아 쿠키 설정 실패: {e}")
            return False
    
    def login_to_site(self, site_name, url, username, password):
        """사이트 로그인"""
        if not self.driver:
            self.logger.error("WebDriver가 초기화되지 않아 로그인 불가")
            return False
        try:
            self.driver.get(url)
            time.sleep(3)
            
            # 팝업 및 모달 처리
            self._handle_popups_and_modals()
            
            if site_name == "이덴트":
                return self._login_edent(username, password)
            elif site_name == "DV몰":
                return self._login_dvmall(username, password)
            elif site_name == "덴올":
                return self._login_denall(username, password)
            elif site_name == "메디컴몰":
                return self._login_medicommall(username, password)
            elif site_name in ["블루팜코리아", "블루팜"]:
                return self._login_bluepharm(username, password)
            else:
                self.logger.warning(f"지원하지 않는 사이트: {site_name}")
                return False
                
        except Exception as e:
            self.logger.error(f"로그인 실패 ({site_name}): {e}")
            return False

    def _handle_popups_and_modals(self):
        """팝업 및 모달 다이얼로그 처리"""
        try:
            # 알림창 처리
            try:
                alert = self.driver.switch_to.alert
                alert_text = alert.text
                self.logger.info(f"알림창 감지: {alert_text}")
                alert.accept()
                time.sleep(1)
            except:
                pass
            
            # 모달 다이얼로그 처리
            modal_selectors = [
                ".modal", ".popup", ".dialog", ".overlay",
                "[class*='modal']", "[class*='popup']", "[class*='dialog']",
                ".close", ".btn-close", ".modal-close", ".popup-close",
                "button[aria-label*='닫기']", "button[aria-label*='Close']"
            ]
            
            for selector in modal_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            try:
                                element.click()
                                self.logger.info(f"모달/팝업 닫기: {selector}")
                                time.sleep(1)
                            except:
                                pass
                except:
                    continue
            
            # ESC 키로 모달 닫기 시도
            try:
                from selenium.webdriver.common.keys import Keys
                self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                time.sleep(1)
            except:
                pass
                
        except Exception as e:
            self.logger.warning(f"팝업/모달 처리 중 오류: {e}")
    
    def _handle_alerts(self):
        """알림창 처리 및 텍스트 반환"""
        try:
            alert = self.driver.switch_to.alert
            alert_text = alert.text
            self.logger.info(f"알림창 감지: {alert_text}")
            alert.accept()
            time.sleep(1)
            return alert_text
        except:
            return None
    
    def _login_edent(self, username, password):
        """이덴트 로그인"""
        try:
            self.logger.info("이덴트 로그인 시도 중...")
            
            # 메인 페이지로 이동
            self.driver.get("https://www.edent.co.kr")
            time.sleep(3)
            
            # 팝업 및 모달 처리
            self._handle_popups_and_modals()
            
            # 로그인 버튼 찾기 및 클릭
            login_btn = None
            login_selectors = [
                "a[href*='login']", "a:contains('로그인')", ".login", "#login", 
                "a[onclick*='login']", "button:contains('로그인')", ".btn_login",
                "a[href*='member']", "a[href*='login.php']", ".member", "#member"
            ]
            
            for selector in login_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and ('로그인' in element.text or 'login' in element.get_attribute('href', '').lower()):
                            element.click()
                            self.logger.info(f"로그인 버튼 클릭: {selector}")
                            time.sleep(3)
                            login_btn = element
                            break
                    if login_btn:
                        break
                except:
                    continue
            
            if not login_btn:
                # 직접 로그인 페이지로 이동 시도
                self.driver.get("https://www.edent.co.kr/member/login.php")
                time.sleep(3)
                self._handle_popups_and_modals()
            
            # 로그인 폼 입력
            username_field = None
            password_field = None
            
            # 페이지 로딩 대기
            time.sleep(3)
            
            # 사용자명 필드 찾기 (더 많은 선택자 추가)
            username_selectors = [
                "input[name='user_id']", "input[name='username']", "input[name='id']", 
                "#user_id", "#username", "#id", "input[type='text']",
                "input[placeholder*='아이디']", "input[placeholder*='ID']", "input[placeholder*='로그인']",
                "input[name='mb_id']", "input[name='userid']", "input[name='login_id']",
                "input[name='user']", "input[name='userid']", "input[name='user_id']",
                "input[type='text'][name*='id']", "input[type='text'][name*='user']",
                "input[type='text'][name*='login']", "input[type='text'][name*='name']"
            ]
            
            for selector in username_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            username_field = element
                            self.logger.info(f"사용자명 필드 찾음: {selector}")
                            break
                    if username_field:
                        break
                except:
                    continue
            
            # 비밀번호 필드 찾기
            password_selectors = [
                "input[name='password']", "input[name='pw']", "input[name='pass']",
                "#password", "#pw", "#pass", "input[type='password']",
                "input[placeholder*='비밀번호']", "input[placeholder*='Password']",
                "input[name='user_pw']", "input[name='userpass']", "input[name='login_pw']",
                "input[type='password'][name*='pw']", "input[type='password'][name*='pass']",
                "input[type='password'][name*='password']"
            ]
            
            for selector in password_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            password_field = element
                            self.logger.info(f"비밀번호 필드 찾음: {selector}")
                            break
                    if password_field:
                        break
                except:
                    continue
            
            if not username_field or not password_field:
                self.logger.error("로그인 폼 필드를 찾을 수 없음")
                # 페이지 소스 디버깅
                self.logger.info(f"현재 페이지 URL: {self.driver.current_url}")
                self.logger.info(f"페이지 제목: {self.driver.title}")
                return False
            
            # 로그인 정보 입력
            username_field.clear()
            username_field.send_keys(username)
            time.sleep(1)
            
            password_field.clear()
            password_field.send_keys(password)
            time.sleep(1)
            
            # 로그인 버튼 클릭
            login_submit_selectors = [
                "input[type='submit']", "button[type='submit']", "input[value*='로그인']",
                "button:contains('로그인')", ".btn_login", "#btn_login", "input[value*='Login']",
                "button:contains('Login')", ".login_btn", "#login_btn"
            ]
            
            login_success = False
            for selector in login_submit_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            element.click()
                            self.logger.info(f"로그인 제출 버튼 클릭: {selector}")
                            time.sleep(3)
                            login_success = True
                            break
                    if login_success:
                        break
                except:
                    continue
            
            if not login_success:
                # Enter 키로 제출 시도
                try:
                    from selenium.webdriver.common.keys import Keys
                    password_field.send_keys(Keys.RETURN)
                    self.logger.info("Enter 키로 로그인 제출")
                    time.sleep(3)
                except:
                    pass
            
            # 로그인 성공 확인
            time.sleep(2)
            current_url = self.driver.current_url
            if 'login' not in current_url.lower() and 'member' not in current_url.lower():
                self.logger.info("이덴트 로그인 성공")
                return True
            else:
                self.logger.warning("이덴트 로그인 실패 - 여전히 로그인 페이지에 있음")
                return False
                
        except Exception as e:
            self.logger.error(f"이덴트 로그인 실패: {e}")
            return False

    def _login_dvmall(self, username, password):
        """DV몰 로그인"""
        try:
            self.logger.info("DV몰 로그인 시도 중...")
            
            # 메인 페이지로 이동
            self.driver.get("https://www.dvmall.co.kr")
            time.sleep(3)
            
            # 로그인 버튼 찾기 및 클릭
            login_btn = None
            for selector in ["a[href*='login']", "a:contains('로그인')", ".login", "#login", "a[onclick*='login']", "button:contains('로그인')", ".btn_login"]:
                try:
                    login_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                    login_btn.click()
                    self.logger.info(f"로그인 버튼 클릭: {selector}")
                    time.sleep(3)
                    break
                except:
                    continue
            
            if not login_btn:
                # 직접 로그인 페이지로 이동 시도
                self.driver.get("https://www.dvmall.co.kr/member/login.php")
                time.sleep(3)
            
            # 로그인 폼 입력
            username_field = None
            password_field = None
            
            # 사용자명 필드 찾기
            for selector in ["input[name='user_id']", "input[name='username']", "input[name='id']", "#user_id", "#username", "#id", "input[type='text']"]:
                try:
                    username_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"사용자명 필드 찾음: {selector}")
                    break
                except:
                    continue
                    
            # 비밀번호 필드 찾기
            for selector in ["input[name='password']", "input[name='pw']", "#password", "#pw", "input[type='password']"]:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"비밀번호 필드 찾음: {selector}")
                    break
                except:
                    continue
                    
            if username_field and password_field:
                username_field.clear()
                username_field.send_keys(username)
                password_field.clear()
                password_field.send_keys(password)
                
                # 로그인 버튼 클릭
                submit_btn = None
                for selector in ["input[type='submit']", "button[type='submit']", ".btn_login", "#btn_login", "button:contains('로그인')", "input[value*='로그인']", "button", "input[type='button']"]:
                    try:
                        submit_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                        submit_btn.click()
                        self.logger.info(f"로그인 폼 제출: {selector}")
                        time.sleep(3)
                        break
                    except:
                        continue
                        
                # 로그인 성공 확인
                if "login" not in self.driver.current_url.lower():
                    self.logger.info("DV몰 로그인 성공")
                    return True
                else:
                    self.logger.warning("DV몰 로그인 실패 - 여전히 로그인 페이지에 있음")
                    return False
            else:
                self.logger.error("로그인 폼 필드를 찾을 수 없음")
                return False
        except Exception as e:
            self.logger.error(f"DV몰 로그인 실패: {e}")
            return False

    def _login_denall(self, username, password):
        """덴올 API 로그인"""
        try:
            self.logger.info("덴올 API 로그인 시도 중...")
            
            # requests 세션을 사용하여 API 로그인
            import requests
            import json
            
            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Content-Type': 'application/json; charset=utf-8',
                'Origin': 'https://member.denall.com',
                'Referer': 'https://member.denall.com/idp/login?channel-id=DenALLTV&lang=ko_KR',
                'Sec-Fetch-Dest': 'empty',
                'Sec-Fetch-Mode': 'cors',
                'Sec-Fetch-Site': 'same-origin'
            })
            
            # 로그인 페이지 접속
            login_params = {
                'channel-id': 'DenALLTV',
                'lang': 'ko_KR'
            }
            
            response = session.get(
                "https://member.denall.com/idp/login",
                params=login_params,
                timeout=10
            )
            
            if response.status_code != 200:
                self.logger.warning(f"덴올 로그인 페이지 접속 실패: {response.status_code}")
                return False
            
            # API 로그인 요청
            api_params = {
                'user-name': username,
                'sequence': 0
            }
            
            # 비밀번호를 문자열로 직접 전송
            api_response = session.post(
                "https://member.denall.com/idp/api/auth/token",
                params=api_params,
                data=password,  # JSON으로 감싸지 않고 직접 전송
                timeout=10
            )
            
            if api_response.status_code == 200:
                try:
                    data = api_response.json()
                    if 'access_token' in data:
                        self.logger.info("덴올 API 로그인 성공")
                        # 액세스 토큰을 세션에 저장
                        self.denall_access_token = data['access_token']
                        return True
                    else:
                        self.logger.warning("덴올: 액세스 토큰이 없습니다")
                        return False
                except json.JSONDecodeError:
                    self.logger.error("덴올: JSON 파싱 실패")
                    return False
            
            elif api_response.status_code == 401:
                try:
                    error_data = api_response.json()
                    self.logger.warning(f"덴올 로그인 실패: {error_data}")
                    return False
                except json.JSONDecodeError:
                    self.logger.error("덴올: 오류 응답 파싱 실패")
                    return False
            
            else:
                self.logger.warning(f"덴올 API 로그인 실패: {api_response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"덴올 로그인 오류: {e}")
            return False

    def _login_medicommall(self, username, password):
        """메디컴몰 로그인 (개선된 버전)"""
        try:
            self.logger.info("메디컴몰 로그인 시도 중...")
            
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
            
            # 사용자명 필드 찾기 (메디컴몰 실제 구조 기반)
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
                    self.logger.info(f"사용자명 필드 찾음: {selector}")
                    break
                except:
                    continue
                    
            # 비밀번호 필드 찾기 (메디컴몰 실제 구조 기반)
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
                    self.logger.info(f"비밀번호 필드 찾음: {selector}")
                    break
                except:
                    continue
                    
            if username_field and password_field:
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
                        self.logger.info(f"로그인 폼 제출: {selector}")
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
                    self.logger.info("메디컴몰 로그인 성공")
                    return True
                else:
                    self.logger.warning("메디컴몰 로그인 실패 - 여전히 로그인 페이지에 있음")
                    return False
            else:
                self.logger.error("로그인 폼 필드를 찾을 수 없음")
                return False
        except Exception as e:
            self.logger.error(f"메디컴몰 로그인 실패: {e}")
            return False

    def _login_bluepharm(self, username, password):
        """블루팜코리아 로그인"""
        try:
            self.logger.info("블루팜코리아 로그인 시도 중...")
            
            # 메인 페이지로 이동
            self.driver.get("https://bluepharmkorea.co.kr/")
            time.sleep(3)
            
            # 팝업 및 모달 처리
            self._handle_popups_and_modals()
            
            # 로그인 버튼 찾기 및 클릭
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
                self.logger.info("로그인 버튼 발견 및 클릭")
                login_button.click()
                time.sleep(3)
            else:
                self.logger.warning("로그인 버튼을 찾을 수 없음")
                return False
            
            # 로그인 폼 입력
            username_field = None
            password_field = None
            
            # 분석 결과에 따른 정확한 선택자 사용
            try:
                username_field = self.driver.find_element(By.CSS_SELECTOR, "input[name='login_id']")
                self.logger.info("아이디 필드 찾음: input[name='login_id']")
            except:
                try:
                    username_field = self.driver.find_element(By.CSS_SELECTOR, "#login_id")
                    self.logger.info("아이디 필드 찾음: #login_id")
                except:
                    self.logger.error("아이디 필드를 찾을 수 없음")
                    return False
            
            try:
                password_field = self.driver.find_element(By.CSS_SELECTOR, "input[name='login_password']")
                self.logger.info("비밀번호 필드 찾음: input[name='login_password']")
            except:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, "#login_password")
                    self.logger.info("비밀번호 필드 찾음: #login_password")
                except:
                    self.logger.error("비밀번호 필드를 찾을 수 없음")
                    return False
            
            if username_field and password_field:
                # 아이디 입력
                username_field.clear()
                username_field.send_keys(username)
                self.logger.info("아이디 입력 완료")
                
                # 비밀번호 입력
                password_field.clear()
                password_field.send_keys(password)
                self.logger.info("비밀번호 입력 완료")
                
                # 로그인 버튼 클릭
                time.sleep(2)
                
                # 텍스트가 "로그인"인 버튼 찾기 및 클릭
                submit_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                login_clicked = False
                
                for button in submit_buttons:
                    try:
                        if button.is_displayed() and button.is_enabled():
                            button_text = button.text or ''
                            if button_text.strip() == "로그인":
                                self.logger.info("로그인 버튼 클릭")
                                button.click()
                                login_clicked = True
                                break
                    except:
                        continue
                
                if not login_clicked:
                    # Enter 키로 로그인 시도
                    from selenium.webdriver.common.keys import Keys
                    password_field.send_keys(Keys.RETURN)
                    self.logger.info("Enter 키로 로그인 시도")
                
                time.sleep(5)
                
                # 로그인 성공 확인
                current_url = self.driver.current_url
                title = self.driver.title
                
                self.logger.info(f"로그인 후 URL: {current_url}")
                self.logger.info(f"로그인 후 제목: {title}")
                
                # 로그인 성공 여부 판단
                if 'login' not in current_url.lower() and 'member' not in current_url.lower():
                    self.logger.info("블루팜코리아 로그인 성공")
                    return True
                else:
                    self.logger.warning("블루팜코리아 로그인 실패 - 여전히 로그인 페이지에 있음")
                    return False
            else:
                self.logger.error("로그인 폼 필드를 찾을 수 없음")
                return False
        except Exception as e:
            self.logger.error(f"블루팜코리아 로그인 실패: {e}")
            return False
    
    def wait_for_manual_login(self, timeout=60):
        """수동 로그인 대기"""
        self.logger.info(f"수동 로그인을 위해 {timeout}초 대기 중...")
        self.logger.info("브라우저에서 수동으로 로그인을 완료한 후 계속하세요.")
        
        # 사용자에게 수동 로그인 안내
        try:
            import tkinter as tk
            from tkinter import messagebox
            
            root = tk.Tk()
            root.withdraw()  # 메인 창 숨기기
            messagebox.showinfo("로그인 안내", 
                              f"브라우저에서 수동으로 로그인을 완료한 후 '확인'을 클릭하세요.\n\n"
                              f"자동으로 {timeout}초 후 진행됩니다.")
            root.destroy()
        except:
            pass
        
        # 타임아웃까지 대기
        time.sleep(timeout)
        self.logger.info("수동 로그인 대기 완료")
    
    def check_login_status(self):
        """로그인 상태 확인"""
        try:
            # 로그인 상태를 확인할 수 있는 요소들
            login_indicators = [
                "a[href*='logout']", "a:contains('로그아웃')", ".logout", "#logout",
                "a[href*='mypage']", "a:contains('마이페이지')", ".mypage", "#mypage",
                ".user-info", ".member-info", ".login-user", ".user-name",
                "span:contains('님')", "div:contains('님')", "a:contains('님')"
            ]
            
            for selector in login_indicators:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            self.logger.info(f"로그인 상태 확인됨: {selector}")
                            return True
                except:
                    continue
            
            # 로그인 페이지에 있는지 확인
            current_url = self.driver.current_url
            if any(keyword in current_url.lower() for keyword in ['login', 'member', 'signin', 'auth']):
                self.logger.info("로그인 페이지에 있음 - 로그인 필요")
                return False
            
            self.logger.info("로그인 상태 불확실 - 계속 진행")
            return True  # 불확실하지만 계속 진행
            
        except Exception as e:
            self.logger.warning(f"로그인 상태 확인 실패: {e}")
            return True  # 오류 발생 시 계속 진행
    
    def search_material(self, site_name, material_name):
        """재료 검색 (개선된 버전)"""
        if not self.driver:
            self.logger.error("WebDriver가 초기화되지 않아 검색 불가")
            return []
        try:
            self.logger.info(f"검색 시작: {site_name}에서 '{material_name}' 검색")
            
            if site_name == "이덴트":
                return self._search_edent_fast(material_name)
            elif site_name == "DV몰":
                return self._search_dvmall_fast(material_name)
            elif site_name == "덴올":
                # 덴올 일반 검색 사용 (더 안정적)
                return self._search_denall_fast(material_name)
            elif site_name == "덴올 쇼핑몰":
                # 덴올 일반 검색 사용 (더 안정적)
                return self._search_denall_fast(material_name)
            elif site_name == "메디컴몰":
                return self._search_medicommall_fast(material_name)
            elif site_name in ["블루팜코리아", "블루팜"]:
                # 블루팜코리아 개선된 검색 사용
                return self._search_bluepharm_improved(material_name)
            else:
                self.logger.warning(f"지원하지 않는 사이트: {site_name}")
                return []
                
        except Exception as e:
            self.logger.error(f"검색 실패 ({site_name}): {e}")
            return []
    
    def search_all_sites_parallel(self, material_name, max_workers=3):
        """모든 사이트에서 초고속 병렬 검색"""
        from concurrent.futures import ThreadPoolExecutor, as_completed
        import time
        
        sites = ["이덴트", "DV몰", "덴올", "메디컴몰", "블루팜코리아"]
        results = {}
        
        start_time = time.time()
        self.logger.info(f"초고속 병렬 검색 시작: {material_name}")
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 각 사이트별 검색 작업 제출 (타임아웃 설정)
            future_to_site = {
                executor.submit(self._search_material_fast, site, material_name): site
                for site in sites
            }
            
            # 완료된 작업들 처리 (30초 타임아웃)
            for future in as_completed(future_to_site):
                site_name = future_to_site[future]
                try:
                    site_results = future.result(timeout=30)
                    results[site_name] = site_results
                    self.logger.info(f"{site_name} 검색 완료: {len(site_results)}개 결과")
                except Exception as e:
                    self.logger.error(f"{site_name} 검색 실패: {e}")
                    results[site_name] = []
        
        end_time = time.time()
        total_time = end_time - start_time
        self.logger.info(f"초고속 병렬 검색 완료: {total_time:.2f}초 소요")
        
        return results
    
    def _search_material_fast(self, site_name, material_name):
        """고속 재료 검색 (타임아웃 및 최적화 적용)"""
        try:
            if site_name == "이덴트":
                return self._search_edent_fast(material_name)
            elif site_name == "DV몰":
                return self._search_dvmall_fast(material_name)
            elif site_name == "덴올":
                return self._search_denall_fast(material_name)
            elif site_name == "메디컴몰":
                return self._search_medicommall_fast(material_name)
            elif site_name == "블루팜코리아":
                return self._search_bluepharm_fast(material_name)
            else:
                return self.search_material(site_name, material_name)
        except Exception as e:
            self.logger.error(f"{site_name} 고속 검색 실패: {e}")
            return []
    
    def _search_edent_fast(self, material_name):
        """이덴트 초고속 검색 (개선 - 무한 루프 방지)"""
        results = []
        try:
            self.logger.info(f"이덴트 고속 검색 시작: {material_name}")
            
            # 직접 검색 URL로 이동 (가장 빠름)
            from urllib.parse import quote
            search_url = f"https://www.edent.co.kr/search/search.php?top_search_sca_cookie=&inc_wish=1&top_stx={quote(material_name)}&top_sca=5"
            
            # 타임아웃 설정으로 무한 대기 방지
            self.driver.set_page_load_timeout(30)
            self.driver.get(search_url)
            time.sleep(3)  # 대기 시간 증가
            
            # 알림창 처리 (타임아웃 추가)
            try:
                alert = self.driver.switch_to.alert
                alert.accept()
                time.sleep(0.5)
            except:
                pass
            
            # 검색 결과 파싱 (전체 상품 처리)
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 디버그용 HTML 저장
            with open("edent_search_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("이덴트 검색 결과 HTML 저장: edent_search_debug.html")
            
            # 이덴트 특화 상품 컨테이너 찾기 (더 많은 선택자)
            products = []
            product_selectors = [
                'tr[bgcolor="#FFFFFF"]', 'tr[bgcolor="#ffffff"]', 
                'tr[bgcolor="#F8F8F8"]', 'tr[bgcolor="#f8f8f8"]',
                'tr[bgcolor="#F0F0F0"]', 'tr[bgcolor="#f0f0f0"]',
                'tr[class*="item"]', 'tr[class*="product"]',
                'tr:has(td a[href*="/shop/item.php"])', 'tr:has(td a[href*="item.php"])'
            ]
            
            for selector in product_selectors:
                try:
                    products = soup.select(selector)
                    if products:
                        self.logger.info(f"이덴트 상품 컨테이너 찾음: {selector} - {len(products)}개")
                        break
                except Exception as e:
                    self.logger.debug(f"이덴트 선택자 {selector} 실패: {e}")
                    continue
            
            if not products:
                # 대체 방법: 모든 tr에서 상품 링크가 있는 것 찾기
                try:
                    all_trs = soup.select('tr')
                    for tr in all_trs:
                        if tr.select_one('td a[href*="/shop/item.php"]') or tr.select_one('td a[href*="item.php"]'):
                            products.append(tr)
                    
                    self.logger.info(f"이덴트 대체 방법으로 상품 찾음: {len(products)}개")
                except Exception as e:
                    self.logger.error(f"이덴트 대체 방법 실패: {e}")
            
            if not products:
                self.logger.warning("이덴트 상품을 찾을 수 없습니다.")
                return results
            
            self.logger.info(f"이덴트 상품 컨테이너 찾음: {len(products)}개")
            
            # 전체 상품 처리 (제한 없음)
            for i, product in enumerate(products):
                try:
                    # 상품명 추출 (이덴트 특화) - 개선된 버전
                    name = None
                    name_selectors = [
                        'td a[href*="/shop/item.php"]', 'td a[href*="item.php"]',
                        'td a', 'a[href*="item"]', 'a[href*="product"]',
                        'td[class*="name"]', 'td[class*="title"]',
                        'td strong', 'td b', 'td span'
                    ]
                    
                    for selector in name_selectors:
                        try:
                            name_elem = product.select_one(selector)
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    # "1@가격" 형태 제거
                                    if name.startswith('1@'):
                                        # 링크에서 상품명 추출 시도
                                        link_elem = product.select_one('a[href*="/shop/item.php"]')
                                        if link_elem and 'title' in link_elem.attrs:
                                            name = link_elem['title']
                                        elif link_elem:
                                            # 링크 텍스트에서 상품명 추출
                                            link_text = link_elem.get_text(strip=True)
                                            if link_text and not link_text.startswith('1@'):
                                                name = link_text
                                    break
                        except Exception as e:
                            self.logger.debug(f"이덴트 상품명 선택자 {selector} 실패: {e}")
                            continue
                    
                    if not name or name.startswith('1@'):
                        # 모든 td 요소에서 텍스트 찾기 (개선)
                        try:
                            td_elements = product.select('td')
                            for td in td_elements:
                                text = td.get_text(strip=True)
                                if text and len(text) > 5 and not any(char.isdigit() for char in text[:3]):
                                    # "1@가격" 형태가 아닌 경우만 사용
                                    if not text.startswith('1@'):
                                        name = text
                                        break
                        except Exception as e:
                            self.logger.debug(f"이덴트 td 요소 파싱 실패: {e}")
                    
                    if not name:
                        continue
                    
                    # 가격 추출 (이덴트 특화) - 다양한 선택자 시도
                    price = 0
                    price_selectors = [
                        'td[align="right"] b', 'td[align="right"] span.impact b',
                        'td[align="right"]', 'span.impact b', 'td b', 'span b',
                        'td[class*="price"]', 'td[class*="cost"]',
                        'td:last-child', 'td:nth-last-child(1)', 'td:nth-last-child(2)'
                    ]
                    
                    for selector in price_selectors:
                        try:
                            price_elem = product.select_one(selector)
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                
                                # "1@3,200원" 형태 처리
                                if "@" in price_text:
                                    price_parts = price_text.split("@")
                                    if len(price_parts) > 1:
                                        price_text = price_parts[1]
                                
                                # 실제 가격이 있는 경우
                                if price_text and any(char.isdigit() for char in price_text):
                                    import re
                                    price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                    if price_match:
                                        price = int(price_match.group().replace(',', ''))
                                        break
                        except Exception as e:
                            self.logger.debug(f"이덴트 가격 선택자 {selector} 실패: {e}")
                            continue
                    
                    # 모든 td 요소에서 가격 찾기 (마지막 시도)
                    if price == 0:
                        try:
                            td_elements = product.select('td')
                            for td in td_elements:
                                text = td.get_text(strip=True)
                                if text and any(char.isdigit() for char in text):
                                    import re
                                    price_match = re.search(r'[\d,]+', text.replace('원', '').replace(',', ''))
                                    if price_match:
                                        price = int(price_match.group().replace(',', ''))
                                        break
                        except Exception as e:
                            self.logger.debug(f"이덴트 td 가격 파싱 실패: {e}")
                    
                    # 상품 상세 페이지 링크 추출
                    link = ""
                    link_elem = product.select_one('a[href*="/shop/item.php"]')
                    if link_elem and 'href' in link_elem.attrs:
                        link = link_elem['href']
                        if link and not link.startswith('http'):
                            link = f"https://www.edent.co.kr{link}"
                    
                    # 이미지 URL 추출 (이덴트 특화)
                    image = ""
                    img_elem = product.select_one('img')
                    if img_elem and 'src' in img_elem.attrs:
                        image = img_elem['src']
                        if image and not image.startswith('http'):
                            image = f"https://www.edent.co.kr{image}"
                    
                    if name:
                        results.append({
                            'name': name, 
                            'price': price, 
                            'site': '이덴트',
                            'link': link,
                            'image': image
                        })
                    
                except Exception as e:
                    continue  # 개별 상품 오류는 무시하고 계속 진행
            
            # 배치 처리로 성능 향상 - 진행상황 로그
            processed_count = len(results)
            self.logger.info(f"이덴트 총 {len(products)}개 상품 중 {processed_count}개 파싱 성공")
                    
        except Exception as e:
            self.logger.error(f"이덴트 검색 실패: {e}")
            
        finally:
            # 타임아웃 설정 복원
            try:
                self.driver.set_page_load_timeout(300)  # 기본값으로 복원
            except:
                pass
            
        self.logger.info(f"이덴트 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_dvmall_fast(self, material_name):
        """DV몰 초고속 검색 (개선) - 상품 수 제한 해제"""
        results = []
        try:
            self.logger.info(f"DV몰 개선된 검색 시작: {material_name}")
            
            # 페이지 로드 타임아웃 설정
            self.driver.set_page_load_timeout(30)
            
            # 직접 검색 URL 사용 (가장 빠름)
            from urllib.parse import quote
            search_url = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
            self.driver.get(search_url)
            time.sleep(0.5)  # 대기 시간 더 단축 (1초 → 0.5초)
            
            # 모달 창 처리 (빠른 처리)
            try:
                self._handle_popups_and_modals()
            except:
                pass  # 모달 처리 실패해도 계속 진행
            
            # 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 디버그용 HTML 저장
            with open("dvmall_search_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("DV몰 검색 결과 HTML 저장: dvmall_search_debug.html")
            
            # DV몰의 실제 구조에 맞춘 상품명과 가격 선택자
            name_elements = soup.select('.Search-pc__desc--3AaN5, .Search-pc__desc, [class*="Search-pc__desc"], [class*="name"], [class*="title"], [class*="desc"], [class*="text"], [class*="info"]')
            price_elements = soup.select('.Search-pc__last--2CCxG, .Search-pc__last, [class*="Search-pc__last"], [class*="price"], [class*="cost"], [class*="last"], [class*="amount"], [class*="money"]')
            
            if name_elements:
                self.logger.info(f"DV몰 직접 요소 찾음: 상품명 {len(name_elements)}개, 가격 {len(price_elements)}개")
                # 디버그: 실제 이미지 개수도 확인
                all_images = soup.select('img[src*="m_product_img/"]')
                self.logger.info(f"DV몰 이미지 개수: {len(all_images)}개")
                # 디버그: 첫 번째 상품명 출력
                if len(name_elements) > 0:
                    self.logger.info(f"DV몰 첫 번째 상품명: {name_elements[0].get_text(strip=True)}")
            else:
                self.logger.warning("DV몰 상품명 요소를 찾을 수 없습니다")
            
            # 상품명과 가격을 매칭 (모든 상품 처리 - 제한 제거)
            max_items = max(len(name_elements), len(price_elements))
            for i in range(max_items):
                try:
                    # 인덱스 범위 체크
                    if i < len(name_elements):
                        name = name_elements[i].get_text(strip=True)
                    else:
                        name = ""
                    
                    if i < len(price_elements):
                        price_text = price_elements[i].get_text(strip=True)
                    else:
                        price_text = ""
                    
                    if name and len(name) > 2:
                        # 간단한 가격 추출
                        import re
                        price = 0
                        if price_text:
                            numbers = re.findall(r'\d+', price_text.replace(',', ''))
                            if numbers:
                                price = int(numbers[0])
                        
                        # 상품 상세 페이지 링크 추출
                        link = ""
                        if i < len(name_elements):
                            # 이미지에서 상품코드 추출
                            img_elem = None
                            parent = name_elements[i].parent
                            for _ in range(3):  # 최대 3단계 부모까지 탐색
                                if parent:
                                    img_elem = parent.select_one('img[src*="m_product_img/"]')
                                    if img_elem:
                                        break
                                    parent = parent.parent if hasattr(parent, 'parent') else None
                            if img_elem and 'src' in img_elem.attrs:
                                import re
                                m = re.search(r'm_product_img/(\d+)_', img_elem['src'])
                                if m:
                                    product_code = m.group(1)
                                    link = f"https://www.dvmall.co.kr/product-detail?num={product_code}&suggest=0&relation=0"
                        
                        # 가격이 0이어도 상품명이 있으면 결과에 추가
                        results.append({
                            'name': name,
                            'price': price,
                            'site': 'DV몰',
                            'link': link
                        })
                        
                except Exception as e:
                    continue  # 개별 상품 오류는 무시하고 계속 진행
            
            self.logger.info(f"DV몰 고속 검색 완료: {len(results)}개 결과")
            return results
            
        except Exception as e:
            self.logger.error(f"DV몰 검색 실패: {e}")
            return results
    
    def _search_dvmall_alternative(self, material_name):
        """DV몰 대체 검색 방법"""
        results = []
        try:
            self.logger.info(f"DV몰 대체 검색 시작: {material_name}")
            
            # 메인 페이지로 이동
            self.driver.get("https://www.dvmall.co.kr")
            time.sleep(3)
            
            # 모달 창 처리
            self._handle_popups_and_modals()
            
            # 검색창 찾기
            search_input = None
            search_selectors = [
                "input[name='searchWord']", "input[name='search']", "input[name='keyword']",
                "input[placeholder*='검색']", "input[type='text']", "#search", "#keyword"
            ]
            
            for selector in search_selectors:
                try:
                    search_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if search_input.is_displayed() and search_input.is_enabled():
                        self.logger.info(f"DV몰 검색창 발견: {selector}")
                        break
                except:
                    continue
            
            if search_input:
                # 검색 실행
                search_input.clear()
                search_input.send_keys(material_name)
                time.sleep(1)
                
                # Enter 키로 검색
                from selenium.webdriver.common.keys import Keys
                search_input.send_keys(Keys.RETURN)
                time.sleep(3)
                
                # 검색 결과 파싱
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                
                # 상품 목록 찾기
                products = soup.select('[class*="item"], [class*="product"], .item, .product')
                
                for i, product in enumerate(products):  # 제한 없음
                    try:
                        name_elem = product.select_one('[class*="name"], [class*="title"], h3, h4, a')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                price = 0
                                price_elem = product.select_one('[class*="price"], [class*="cost"]')
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    price = self._extract_price(price_text)
                                
                                # 상품 상세 페이지 링크 추출
                                link = ""
                                img_elem = product.select_one('img[src*="m_product_img/"]')
                                if img_elem and 'src' in img_elem.attrs:
                                    import re
                                    m = re.search(r'm_product_img/(\d+)_', img_elem['src'])
                                    if m:
                                        product_code = m.group(1)
                                        link = f"https://www.dvmall.co.kr/product-detail?num={product_code}&suggest=0&relation=0"
                                
                                if price > 0:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': 'DV몰',
                                        'link': link
                                    })
                                    self.logger.info(f"DV몰 대체 상품 {i+1}: {name} - {price:,}원")
                    except:
                        continue
                        
        except Exception as e:
            self.logger.error(f"DV몰 대체 검색 실패: {e}")
        
        return results
    
    def _search_dvmall(self, material_name):
        """DV몰 재료 검색 (개선된 버전)"""
        results = []
        try:
            self.logger.info(f"DV몰 검색 시작: {material_name}")
            
            # 1. 직접 검색 URL 사용 (성공한 방법)
            import urllib.parse
            encoded_keyword = urllib.parse.quote(material_name)
            search_url = f"https://www.dvmall.co.kr/search-result?query={encoded_keyword}&page=1&searchType=0"
            self.driver.get(search_url)
            time.sleep(5)
            
            # 2. 모달 창 처리 (DV몰의 주요 문제)
            self.logger.info("모달 창 처리 시작")
            
            # 다양한 모달 닫기 방법 시도
            modal_closed = False
            
            # 방법 1: JavaScript로 모달 닫기
            try:
                # 브라우저 창이 열려있는지 확인
                if self.driver.current_url:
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
                    """)
                    time.sleep(2)
                    self.logger.info("JavaScript 모달 닫기 완료")
                    modal_closed = True
            except Exception as e:
                self.logger.warning(f"JavaScript 모달 닫기 실패: {e}")
            
            # 방법 2: ESC 키로 모달 닫기
            if not modal_closed:
                try:
                    from selenium.webdriver.common.keys import Keys
                    body = self.driver.find_element(By.TAG_NAME, "body")
                    body.send_keys(Keys.ESCAPE)
                    time.sleep(2)
                    self.logger.info("ESC 키 모달 닫기 완료")
                    modal_closed = True
                except Exception as e:
                    self.logger.warning(f"ESC 키 모달 닫기 실패: {e}")
            
            # 방법 3: 모달 닫기 버튼 찾기 및 클릭
            if not modal_closed:
                try:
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
                                    modal_closed = True
                                    break
                            if modal_closed:
                                break
                        except:
                            continue
                except Exception as e:
                    self.logger.warning(f"모달 닫기 버튼 클릭 실패: {e}")
            
            # 3. 검색창 찾기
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
                            self.logger.info(f"검색창 발견: {selector}")
                            break
                    if search_box:
                        break
                except:
                    continue
            
            if not search_box:
                self.logger.error("검색창을 찾을 수 없음")
                self.save_page_source_for_debug("dvmall_search_failed")
                return results
            
            # 4. 검색어 입력 및 검색 실행
            search_box.clear()
            search_box.send_keys(material_name)
            time.sleep(1)
            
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
                            search_btn = element
                            self.logger.info(f"검색 버튼 발견: {selector}")
                            break
                    if search_btn:
                        break
                except:
                    continue
            
            if search_btn:
                try:
                    self.driver.execute_script("arguments[0].click();", search_btn)
                    self.logger.info("검색 버튼 클릭 완료")
                except:
                    search_btn.click()
                    self.logger.info("검색 버튼 클릭 완료 (일반 클릭)")
            else:
                # Enter 키로 검색
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                self.logger.info("Enter 키로 검색 실행")
            
            time.sleep(5)
            
            # 5. 검색 결과 확인
            current_url = self.driver.current_url
            self.logger.info(f"검색 후 URL: {current_url}")
            
            # 6. 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            self.logger.info(f"페이지 소스 길이: {len(self.driver.page_source)}")
            
            # 7. 상품 목록 찾기 (DV몰 실제 구조에 맞게 수정)
            products = []
            product_selectors = [
                '[class*="Search-pc__item"]',  # DV몰 실제 구조
                '[class*="product"]', 'div[class*="item"]', 'li[class*="item"]',
                'div[class*="goods"]', 'li[class*="goods"]',
                'div.product-item', 'div.item', 'li.product',
                'div.goods', 'div.prd_item', 'div.item_box',
                'div.product', 'div.goods-item', 'div.item-list'
            ]
            
            for selector in product_selectors:
                products = soup.select(selector)
                if products:
                    self.logger.info(f"상품 컨테이너 발견: {selector} - {len(products)}개")
                    break
            
            if not products:
                # 직접 상품명과 가격을 찾아보기
                self.logger.info("상품 컨테이너를 찾을 수 없어 직접 검색 시도")
                name_elements = soup.select('[class*="Search-pc__desc"]')
                price_elements = soup.select('[class*="Search-pc__last"]')
                
                if name_elements:
                    self.logger.info(f"상품명 요소 발견: {len(name_elements)}개")
                    self.logger.info(f"가격 요소 발견: {len(price_elements)}개")
                    
                    # 상품명과 가격을 매칭
                    for i in range(min(len(name_elements), len(price_elements), 20)):
                        try:
                            name = name_elements[i].get_text(strip=True)
                            price_text = price_elements[i].get_text(strip=True)
                            
                            if name and len(name) > 2:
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
                            self.logger.error(f"DV몰 상품 {i+1} 파싱 실패: {e}")
                            continue
                    
                    if results:
                        self.logger.info(f"직접 검색으로 {len(results)}개 상품 발견")
                        return results
                
                self.logger.warning("상품을 찾을 수 없음")
                self.save_page_source_for_debug("dvmall_no_products")
                return results
            
            # 8. 상품 정보 추출 (제한 없음 - 모든 상품 처리)
            for i, product in enumerate(products):  # 제한 없음
                try:
                    # 상품명 추출 (DV몰 실제 구조)
                    name = None
                    name_selectors = [
                        '[class*="Search-pc__desc"]',  # DV몰 실제 구조
                        '[class*="desc"]', '[class*="name"]',
                        'h3', 'h4', 'h5', 'strong', 'b',
                        'div.name', 'span.name', 'a.name',
                        'div.title', 'span.title', 'a.title'
                    ]
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                break
                    
                    # 가격 추출 (DV몰 실제 구조)
                    price = 0
                    price_selectors = [
                        '[class*="Search-pc__last"]',  # DV몰 실제 구조
                        '[class*="price"]', '[class*="cost"]',
                        'span.price', 'div.price', 'strong.price',
                        'span.cost', 'div.cost', 'strong.cost',
                        'strong', 'b', 'em', 'span[class*="amount"]'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price > 0:
                                    break
                    
                    if name and price > 0:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': 'DV몰'
                        })
                        self.logger.info(f"DV몰 상품 {i+1}: {name} - {price:,}원")
                    elif name:
                        results.append({
                            'name': name,
                            'price': 0,
                            'site': 'DV몰',
                            'note': '가격 정보 없음'
                        })
                        self.logger.info(f"DV몰 상품 {i+1}: {name} - 가격 정보 없음")
                    
                except Exception as e:
                    self.logger.error(f"DV몰 상품 {i+1} 파싱 실패: {e}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"DV몰 검색 실패: {e}")
            
        self.logger.info(f"DV몰 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_denall_fast(self, material_name):
        """덴올 고속 검색 (쿠키 로그인 우선 적용) - 알림 처리 개선"""
        results = []
        try:
            self.logger.info(f"덴올 개선된 검색 시작: {material_name}")

            # 1. 덴올 쇼핑몰 메인 페이지로 이동
            self.driver.get("https://mall.denall.com/main/main.do?method=main")
            time.sleep(3)
            
            # 2. 초기 알림 처리
            self._handle_alerts()

            # 3. 로그인 상태 확인 (쿠키 로그인 포함)
            is_logged_in = self._check_denall_login_status()
            
            if not is_logged_in:
                self.logger.warning("덴올: 로그인이 필요합니다. 자동 로그인 시도...")
                # 자동 로그인 시도
                if hasattr(self, 'denall_username') and hasattr(self, 'denall_password'):
                    login_success = self._login_denall(self.denall_username, self.denall_password)
                    if login_success:
                        self.logger.info("덴올 자동 로그인 성공")
                        time.sleep(3)  # 로그인 후 대기 시간 증가
                        
                        # 로그인 후 세션 안정화
                        self.driver.get("https://mall.denall.com/main/main.do?method=main")
                        time.sleep(2)
                        
                        # 로그인 후 알림 처리
                        for _ in range(5):
                            try:
                                alert = self.driver.switch_to.alert
                                alert.accept()
                                time.sleep(0.3)
                            except:
                                break
                        
                        # 로그인 후 다시 상태 확인
                        is_logged_in = self._check_denall_login_status()
                    else:
                        self.logger.warning("덴올 자동 로그인 실패")
                
                if not is_logged_in:
                    return [{
                        'name': f"{material_name} (덴올)",
                        'price': 0,
                        'site': '덴올',
                        'note': '로그인 후 이용 가능한 서비스입니다.'
                    }]
            
            self.logger.info("덴올: 로그인 상태 확인됨")

            # 4. 검색 전 알림 처리 강화 (더 강력한 처리)
            try:
                # 모든 알림창 처리 (더 많은 시도)
                for _ in range(10):  # 최대 10번 시도
                    try:
                        alert = self.driver.switch_to.alert
                        alert_text = alert.text
                        self.logger.info(f"알림창 발견: {alert_text}")
                        alert.accept()
                        time.sleep(0.3)
                    except:
                        break
                
                # JavaScript로 알림창 강제 닫기
                self.driver.execute_script("""
                    // 모든 알림창 강제 닫기
                    window.onbeforeunload = null;
                    window.onunload = null;
                    
                    // 모달과 팝업 닫기
                    var modals = document.querySelectorAll('[class*="modal"], [class*="popup"], [class*="overlay"]');
                    for (var i = 0; i < modals.length; i++) {
                        modals[i].style.display = 'none';
                        modals[i].remove();
                    }
                """)
                time.sleep(0.5)
            except Exception as e:
                self.logger.warning(f"알림창 처리 중 오류: {e}")

            # 5. 검색창 찾기 (XPath 사용)
            search_input = None
            search_xpaths = [
                "/html/body/div/div[1]/div[2]/div[2]/div/ul/li/form/div/input",  # 사용자 제공 XPath
                "//input[@name='search_word']",
                "//input[@id='search_word']", 
                "//input[contains(@class, 'search')]",
                "//input[@type='text']",
                "//input[contains(@placeholder, '검색')]",
                "//input[contains(@placeholder, '상품')]",
                "//div[contains(@class, 'search')]//input",
                "//div[contains(@class, 'header')]//input"
            ]

            for xpath in search_xpaths:
                try:
                    search_input = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, xpath))
                    )
                    if search_input.is_displayed() and search_input.is_enabled():
                        self.logger.info(f"덴올 검색창 발견: {xpath}")
                        break
                except:
                    continue

            if not search_input:
                self.logger.error("덴올 검색창을 찾을 수 없음")
                return [{
                    'name': '검색창을 찾을 수 없습니다',
                    'price': 0,
                    'site': '덴올',
                    'note': '검색창을 찾을 수 없습니다.'
                }]

            # 6. 검색 실행 전 알림 처리 강화
            for _ in range(5):  # 최대 5번 시도
                try:
                    alert = self.driver.switch_to.alert
                    alert_text = alert.text
                    self.logger.info(f"검색 전 알림창 발견: {alert_text}")
                    alert.accept()
                    time.sleep(0.5)
                except:
                    break

            # 7. 검색 실행 (덴올 쇼핑몰용) - 알림창 처리 강화
            try:
                # JavaScript로 검색어 입력 (더 안전한 방법)
                self.driver.execute_script("arguments[0].value = arguments[1];", search_input, material_name)
                time.sleep(1)
                
                # 검색 입력 후 알림 처리
                for _ in range(3):  # 최대 3번 시도
                    try:
                        alert = self.driver.switch_to.alert
                        alert_text = alert.text
                        self.logger.info(f"검색 입력 후 알림창 발견: {alert_text}")
                        alert.accept()
                        time.sleep(0.5)
                    except:
                        break
                
            except Exception as e:
                self.logger.warning(f"JavaScript 검색 입력 실패: {e}")
                # 일반적인 방법으로 재시도
                search_input.clear()
                search_input.send_keys(material_name)
                time.sleep(1)
                
                # 일반 입력 후 알림 처리
                for _ in range(3):
                    try:
                        alert = self.driver.switch_to.alert
                        alert.accept()
                        time.sleep(0.5)
                    except:
                        break

            # 8. Enter 키로 검색
            from selenium.webdriver.common.keys import Keys
            search_input.send_keys(Keys.RETURN)
            time.sleep(3)

            # 9. 검색 후 알림 처리 강화
            for _ in range(5):  # 최대 5번 시도
                try:
                    alert = self.driver.switch_to.alert
                    alert_text = alert.text
                    self.logger.info(f"Enter 키 검색 후 알림창 발견: {alert_text}")
                    alert.accept()
                    time.sleep(0.5)
                except:
                    break

            # 10. 검색 버튼 클릭 (XPath 사용)
            search_button = None
            button_xpaths = [
                "/html/body/div/div[1]/div[2]/div[2]/div/ul/li/form/div/a",  # 사용자 제공 XPath
                "//button[@type='submit']",
                "//a[contains(@class, 'search')]", 
                "//a[contains(@class, 'btn')]",
                "//form//button",
                "//form//input[@type='submit']",
                "//form//a[contains(@href, 'search')]",
                "//form//span",
                "//div[contains(@class, 'search')]//button",
                "//div[contains(@class, 'search')]//a",
                "//div[contains(@class, 'header')]//button",
                "//div[contains(@class, 'header')]//a"
            ]
            
            for xpath in button_xpaths:
                try:
                    search_button = self.driver.find_element(By.XPATH, xpath)
                    if search_button.is_displayed() and search_button.is_enabled():
                        search_button.click()
                        self.logger.info(f"덴올 검색 버튼 발견: {xpath}")
                        time.sleep(2)
                        
                        # 버튼 클릭 후 알림 처리
                        try:
                            alert = self.driver.switch_to.alert
                            alert.accept()
                            time.sleep(0.5)
                        except:
                            pass
                        break
                except:
                    continue
            
            if not search_button:
                self.logger.warning("덴올 검색 버튼을 찾을 수 없음")

            # 11. 검색 결과 페이지 확인
            current_url = self.driver.current_url
            self.logger.info(f"덴올 검색 후 URL: {current_url}")

            # 12. 직접 URL 접근 시도 (검색이 실패한 경우)
            if "search" not in current_url.lower() and "keyword" not in current_url.lower():
                self.logger.info("덴올 직접 URL 접근 시도")
                try:
                    # 여러 검색 URL 시도
                    search_urls = [
                        f"https://mall.denall.com/search?keyword={material_name}",
                        f"https://mall.denall.com/product/list?keyword={material_name}",
                        f"https://mall.denall.com/goods/list?keyword={material_name}",
                        f"https://mall.denall.com/item/list?keyword={material_name}"
                    ]
                    
                    for search_url in search_urls:
                        try:
                            self.driver.get(search_url)
                            time.sleep(2)
                            
                            # 강력한 알림 처리
                            for _ in range(5):
                                try:
                                    alert = self.driver.switch_to.alert
                                    alert.accept()
                                    time.sleep(0.2)
                                except:
                                    break
                            
                            # JavaScript로 추가 알림 처리
                            self.driver.execute_script("""
                                window.onbeforeunload = null;
                                window.onunload = null;
                                var modals = document.querySelectorAll('[class*="modal"], [class*="popup"]');
                                for (var i = 0; i < modals.length; i++) {
                                    modals[i].style.display = 'none';
                                }
                            """)
                            
                            # 검색 결과 확인
                            if "search" in self.driver.current_url.lower() or "keyword" in self.driver.current_url.lower():
                                self.logger.info(f"덴올 직접 URL 접근 성공: {search_url}")
                                break
                                
                        except Exception as e:
                            self.logger.warning(f"덴올 URL 접근 실패: {search_url} - {e}")
                            continue
                        
                except Exception as e:
                    self.logger.warning(f"덴올 직접 URL 접근 실패: {e}")

            # 13. 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')

            # 디버그용 HTML 저장
            with open("denall_search_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("덴올 검색 결과 HTML 저장: denall_search_debug.html")

            # 14. 상품 목록 찾기 (덴올 쇼핑몰용)
            products = []
            product_selectors = [
                '.product_item', '.item', '.product', 
                '[class*="item"]', '[class*="product"]',
                'li[class*="item"]', 'div[class*="item"]', 
                '.product-item', '.goods-item', '.search-item',
                '.list_item', '.item_list'
            ]

            for selector in product_selectors:
                products = soup.select(selector)
                if products:
                    self.logger.info(f"덴올 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break

            if products:
                for i, product in enumerate(products[:10]):
                    try:
                        # 상품명 추출 (덴올은 치과용품 쇼핑몰)
                        name_selectors = [
                            '.item_name', '.product-name', '.name', '.title',
                            'h3 a', 'h4 a', 'h5 a', 'h6 a',
                            'a[href*="product"]', 'a[href*="item"]',
                            '.link', '.item_link', '.product_link',
                            'strong', 'b', '[class*="name"]', '[class*="title"]'
                        ]
                        
                        name = None
                        for selector in name_selectors:
                            name_elem = product.select_one(selector)
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    break
                        
                        if name and len(name) > 2:
                            # 잘못된 상품명 필터링
                            invalid_names = [
                                '더보기', '상세보기', '구매하기', '장바구니 담기', '바로가기',
                                '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                '문의 제목', '문의 내용', '첨부파일', '닫기', '확인',
                                '취소', '이전', '다음', '처음', '마지막', '페이지',
                                '상품명', '제품명', '상품', '제품'
                            ]
                            
                            is_invalid = False
                            for invalid in invalid_names:
                                if invalid in name or name == invalid:
                                    is_invalid = True
                                    break
                            
                            if not is_invalid:
                                # 가격 정보 추출
                                price_selectors = [
                                    '.price', '.cost', '.amount', '.money',
                                    '[class*="price"]', '[class*="cost"]',
                                    '.sale_price', '.discount_price', '.final_price'
                                ]
                                
                                price = 0
                                for price_selector in price_selectors:
                                    price_elem = product.select_one(price_selector)
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        if price_text:
                                            price = self._extract_price(price_text)
                                            if price > 0:
                                                break
                                
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '덴올',
                                    'note': '치과용품 쇼핑몰 검색 결과'
                                })
                                self.logger.info(f"덴올 상품 {i+1}: {name} - {price}원")
                    except Exception as e:
                        self.logger.warning(f"덴올 상품 {i+1} 파싱 실패: {e}")
                        continue

            # 15. 결과가 없으면 대체 방법 시도
            if not results:
                self.logger.warning("덴올 쇼핑몰: 검색 결과가 없습니다. 대체 방법 시도")
                return self._search_denall_mall_alternative(material_name)
                        
        except Exception as e:
            self.logger.error(f"덴올 고속 검색 실패: {e}")
            results.append({
                'name': '검색 중 오류가 발생했습니다',
                'price': 0,
                'site': '덴올',
                'note': f'오류: {str(e)}'
            })
        
        self.logger.info(f"덴올 고속 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_denall_mall_alternative(self, material_name):
        """덴올 쇼핑몰 대체 검색 방법"""
        results = []
        try:
            self.logger.info(f"덴올 쇼핑몰 대체 검색 시도: {material_name}")
            
            # 덴올 쇼핑몰 카테고리별 검색 시도
            category_urls = [
                f"https://mall.denall.com/search?keyword={material_name}",
                f"https://mall.denall.com/product/list?keyword={material_name}",
                f"https://mall.denall.com/goods/list?keyword={material_name}",
                f"https://mall.denall.com/item/list?keyword={material_name}"
            ]
            
            for url in category_urls:
                try:
                    self.driver.get(url)
                    time.sleep(2)
                    
                    # 페이지 소스에서 상품 정보 추출
                    soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                    
                    # 상품 목록 찾기
                    products = soup.select('.product_item, .item, .product, [class*="item"], [class*="product"]')
                    
                    if products:
                        self.logger.info(f"덴올 쇼핑몰 대체 방법에서 {len(products)}개 상품 발견")
                        
                        for i, product in enumerate(products[:10]):
                            try:
                                # 상품명 추출
                                name_elem = product.select_one('.name, .title, h3, h4, a, strong')
                                if name_elem:
                                    name = name_elem.get_text(strip=True)
                                    if name and len(name) > 2:
                                        # 가격 정보 추출
                                        price_elem = product.select_one('.price, .cost, [class*="price"]')
                                        price = 0
                                        if price_elem:
                                            price_text = price_elem.get_text(strip=True)
                                            price = self._extract_price(price_text)
                                        
                                        results.append({
                                            'name': name,
                                            'price': price,
                                            'site': '덴올',
                                            'note': '쇼핑몰 대체 검색 결과'
                                        })
                                        self.logger.info(f"덴올 쇼핑몰 상품 {i+1}: {name} - {price}원")
                            except Exception as e:
                                self.logger.warning(f"덴올 쇼핑몰 상품 {i+1} 파싱 실패: {e}")
                                continue
                        
                        if results:
                            break
                            
                except Exception as e:
                    self.logger.warning(f"덴올 쇼핑몰 대체 URL 실패: {url} - {e}")
                    continue
            
            # 여전히 결과가 없으면 기본 메시지 반환
            if not results:
                results.append({
                    'name': '덴올 쇼핑몰에서 상품을 찾을 수 없습니다',
                    'price': 0,
                    'site': '덴올',
                    'note': '검색 결과가 없거나 로그인이 필요합니다.'
                })
                
        except Exception as e:
            self.logger.error(f"덴올 쇼핑몰 대체 검색 실패: {e}")
            results.append({
                'name': '덴올 쇼핑몰 검색 중 오류가 발생했습니다',
                'price': 0,
                'site': '덴올',
                'note': f'오류: {str(e)}'
            })
        
        return results
    
    def _login_denall_mall(self):
        """덴올 쇼핑몰 자동 로그인 (로그 및 SSO 디버깅 추가)"""
        try:
            self.logger.info("덴올 쇼핑몰 자동 로그인 시도")
            self.driver.get("https://mall.denall.com/login")
            time.sleep(3)
            
            # 현재 URL 확인 (SSO 리다이렉트 확인)
            current_url = self.driver.current_url
            self.logger.info(f"로그인 페이지 URL: {current_url}")
            
            # 페이지 소스에서 로그인 관련 텍스트 확인
            page_source = self.driver.page_source
            if "로그인" not in page_source and "login" not in page_source.lower():
                self.logger.warning("로그인 페이지가 아닌 것 같습니다. SSO 리다이렉트 가능성")
            
            # 로그인 폼 찾기 (더 많은 선택자 추가)
            login_selectors = [
                "input[name='memberId']",
                "input[name='id']", 
                "input[name='username']",
                "input[name='userid']",
                "input[name='userId']",
                "input[type='text']",
                "input[placeholder*='아이디']",
                "input[placeholder*='ID']",
                "input[placeholder*='로그인']",
                "#id", "#username", "#userid", "#userId",
                ".login_id", ".login-id", ".user_id", ".user-id"
            ]
            username_input = None
            for selector in login_selectors:
                try:
                    username_input = self.driver.find_element("css selector", selector)
                    self.logger.info(f"아이디 입력 필드 발견: {selector}")
                    break
                except:
                    continue
            if not username_input:
                self.logger.error("덴올 쇼핑몰: 아이디 입력 필드를 찾을 수 없습니다")
                # 디버깅을 위해 페이지 소스 저장
                with open("denall_login_debug.html", "w", encoding="utf-8") as f:
                    f.write(self.driver.page_source)
                self.logger.info("덴올 로그인 페이지 HTML 저장: denall_login_debug.html")
                return False

            # 비밀번호 입력 필드 찾기
            password_selectors = [
                "input[name='password']",
                "input[name='pw']",
                "input[type='password']"
            ]
            password_input = None
            for selector in password_selectors:
                try:
                    password_input = self.driver.find_element("css selector", selector)
                    self.logger.info(f"비밀번호 입력 필드 발견: {selector}")
                    break
                except:
                    continue
            if not password_input:
                self.logger.error("덴올 쇼핑몰: 비밀번호 입력 필드를 찾을 수 없습니다")
                return False

            username = getattr(self, 'denall_username', 'test_user')
            password = getattr(self, 'denall_password', 'test_password')
            username_input.clear()
            username_input.send_keys(username)
            time.sleep(1)
            password_input.clear()
            password_input.send_keys(password)
            time.sleep(1)

            # 로그인 버튼 클릭
            login_button_selectors = [
                "button[type='submit']",
                "input[type='submit']",
                ".login_btn",
                ".btn_login",
                "button:contains('로그인')"
            ]
            login_button = None
            for selector in login_button_selectors:
                try:
                    login_button = self.driver.find_element("css selector", selector)
                    self.logger.info(f"로그인 버튼 발견: {selector}")
                    break
                except:
                    continue
            if login_button:
                login_button.click()
                time.sleep(3)
                # 로그인 후 디버깅 정보 출력
                self.logger.info(f'로그인 후 URL: {self.driver.current_url}')
                cookies = self.driver.get_cookies()
                self.logger.info(f'로그인 후 쿠키: {cookies}')
                page_source = self.driver.page_source
                # 주요 텍스트 확인
                found_logout = '로그아웃' in page_source
                found_mypage = '마이페이지' in page_source
                found_login = '로그인' in page_source
                self.logger.info(f"로그인 후 텍스트: 로그아웃={found_logout}, 마이페이지={found_mypage}, 로그인={found_login}")
                # SSO 관련 URL/리다이렉트 확인
                if 'sso' in self.driver.current_url.lower():
                    self.logger.warning(f'SSO 관련 URL 감지: {self.driver.current_url}')
                # 로그인 성공 판정
                if found_logout or found_mypage:
                    self.logger.info("덴올 쇼핑몰 로그인 성공 (로그아웃/마이페이지 텍스트 발견)")
                    return True
                elif 'login' in self.driver.current_url.lower():
                    self.logger.warning("로그인 후에도 로그인 페이지에 머무름")
                    return False
                else:
                    self.logger.warning("로그인 후에도 로그인 상태를 확인할 수 없음")
                    return False
            else:
                self.logger.error("덴올 쇼핑몰: 로그인 버튼을 찾을 수 없습니다")
                return False
        except Exception as e:
            self.logger.error(f"덴올 쇼핑몰 로그인 실패: {e}")
            return False

    def _check_denall_login_status(self):
        """덴올 로그인 상태 확인 (쿠키 로그인 포함) - 검색 테스트 제거"""
        try:
            # 쿠키 확인
            cookies = self.driver.get_cookies()
            access_token = None
            jsessionid = None
            for cookie in cookies:
                if cookie['name'] == 'access_token':
                    access_token = cookie['value']
                elif cookie['name'] == 'JSESSIONID':
                    jsessionid = cookie['value']
            
            if access_token or jsessionid:
                self.logger.info(f"덴올 로그인 쿠키 발견: access_token={bool(access_token)}, JSESSIONID={bool(jsessionid)}")
                # 쿠키가 있으면 로그인 상태로 간주 (검색 테스트 제거)
                return True
            
            # 로그인 팝업 확인
            try:
                login_popup = self.driver.find_element(By.CSS_SELECTOR, ".login_popup, .login-modal, .popup-login, [class*='login']")
                if login_popup.is_displayed():
                    self.logger.warning("덴올 로그인 팝업 감지됨")
                    return False
            except:
                pass
            
            # 페이지 소스 확인
            page_source = self.driver.page_source
            found_logout = '로그아웃' in page_source
            found_mypage = '마이페이지' in page_source
            found_login = '로그인' in page_source
            found_member = '회원' in page_source and '로그인' in page_source
            self.logger.info(f"덴올 로그인 상태 체크: 로그아웃={found_logout}, 마이페이지={found_mypage}, 로그인={found_login}, 회원로그인={found_member}")
            
            current_url = self.driver.current_url
            if 'sso' in current_url.lower():
                self.logger.warning(f'덴올 로그인 상태 체크 중 SSO URL 감지: {current_url}')
            
            # 로그인 상태 판단 로직
            if found_logout or found_mypage:
                self.logger.info("덴올: 로그인 상태 확인됨 (로그아웃/마이페이지 발견)")
                return True
            elif found_login and not found_logout and found_member:
                self.logger.warning("덴올: 로그아웃 상태 (로그인 버튼 발견)")
                return False
            else:
                if "login" in current_url.lower():
                    self.logger.warning("덴올: 로그인 페이지에 있음")
                    return False
                # 기본적으로 로그아웃 상태로 간주 (안전하게)
                self.logger.warning("덴올: 로그아웃 상태로 간주")
                return False
        except Exception as e:
            self.logger.error(f"덴올 로그인 상태 체크 중 오류: {e}")
            return False
    
    def set_denall_credentials(self, username, password):
        """덴올 로그인 정보 설정"""
        self.denall_username = username
        self.denall_password = password
        self.logger.info("덴올 로그인 정보 설정 완료")
    
    def _search_denall_api(self, material_name):
        """덴올 API를 통한 검색 (제공된 access token 사용)"""
        results = []
        try:
            self.logger.info(f"덴올 API 검색 시도: {material_name}")
            
            # requests를 사용하여 API 호출
            import requests
            import json
            
            # API 엔드포인트 (덴올 API 구조에 맞춤)
            api_url = "https://www.denall.com/api/search/products"
            
            headers = {
                'Authorization': f'Bearer {self.denall_access_token}',
                'Content-Type': 'application/json',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            data = {
                'keyword': material_name,
                'page': 1,
                'size': 20
            }
            
            try:
                response = self.session.post(api_url, headers=headers, json=data, timeout=10)
                if response.status_code == 200:
                    api_data = response.json()
                    if api_data and 'data' in api_data:
                        products = api_data['data']
                        for product in products:
                            if product.get('name'):
                                results.append({
                                    'name': product['name'],
                                    'price': int(product.get('price', 0)),
                                    'site': '덴올',
                                    'note': 'API 검색 결과'
                                })
                        self.logger.info(f"덴올 API 검색 성공: {len(results)}개 결과")
                        return results
                else:
                    self.logger.warning(f"덴올 API 검색 실패 (상태 코드: {response.status_code})")
            except Exception as e:
                self.logger.error(f"덴올 API 요청 실패: {e}")
            
            # API 실패 시 대체 방법 시도
            return self._search_denall_ajax_api(material_name)
                
        except Exception as e:
            self.logger.error(f"덴올 API 검색 실패: {e}")
            return self._search_denall_ajax_api(material_name)
    
    def _search_denall_ajax_api(self, material_name):
        """덴올 AJAX API를 통한 검색 (개선된 버전)"""
        results = []
        try:
            self.logger.info(f"덴올 AJAX API 검색 시도: {material_name}")
            
            # 덴올 쇼핑몰 메인 페이지로 이동 (AJAX API 호출을 위해)
            self.driver.get("https://mall.denall.com")
            time.sleep(3)
            
            # 알림창 처리
            self._handle_alerts()
            
            # 로그인 상태 확인
            is_logged_in = self._check_denall_login_status()
            if not is_logged_in:
                self.logger.warning("덴올: AJAX API 검색을 위해 로그인이 필요합니다.")
                return self._search_denall_public(material_name)
            
            # JavaScript를 실행하여 AJAX API 호출 (개선된 버전)
            ajax_script = f"""
            var results = [];
            var success = false;
            
            try {{
                // jQuery가 로드되었는지 확인
                if (typeof $ !== 'undefined') {{
                    // 첫 번째 AJAX 호출 시도 - 상품 검색
                    $.ajax({{
                        url: "/search/auto.do?method=searchPrd",
                        data: "search_word={material_name}&page=1&size=20",
                        type: "POST",
                        dataType: "json",
                        async: false,
                        timeout: 10000,
                        success: function(res) {{
                            if (res && res.searchList && res.searchList.length > 0) {{
                                for (var i = 0; i < Math.min(res.searchList.length, 15); i++) {{
                                    var item = res.searchList[i];
                                    if (item && item.productNm) {{
                                        results.push({{
                                            name: item.productNm,
                                            price: item.salePrice || item.price || 0,
                                            category: item.categoryCd || '',
                                            productId: item.productCd || ''
                                        }});
                                    }}
                                }}
                                success = true;
                            }}
                        }},
                        error: function(xhr, status, error) {{
                            console.log("첫 번째 AJAX 실패:", error);
                        }}
                    }});
                    
                    // 첫 번째 AJAX 실패 시 자동완성 검색 시도
                    if (!success) {{
                        $.ajax({{
                            url: "/search/auto.do?method=searchAutoPrd",
                            data: "autoSearchTerm={material_name}",
                            type: "POST",
                            dataType: "json",
                            async: false,
                            timeout: 10000,
                            success: function(res) {{
                                if (res && res.autoSearchList && res.autoSearchList.length > 0) {{
                                    for (var i = 0; i < Math.min(res.autoSearchList.length, 10); i++) {{
                                        var item = res.autoSearchList[i];
                                        if (item && item.productNm) {{
                                            results.push({{
                                                name: item.productNm,
                                                price: item.salePrice || item.price || 0,
                                                category: item.categoryCd || '',
                                                productId: item.productCd || ''
                                            }});
                                        }}
                                    }}
                                    success = true;
                                }}
                            }},
                            error: function(xhr, status, error) {{
                                console.log("두 번째 AJAX 실패:", error);
                            }}
                        }});
                    }}
                    
                    // 두 번째도 실패 시 직접 검색 페이지 접근
                    if (!success) {{
                        // 검색창에 직접 입력
                        var searchInput = document.querySelector('input[name="search_word"], input[name="keyword"], input[type="text"]');
                        if (searchInput) {{
                            searchInput.value = '{material_name}';
                            searchInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                            searchInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            
                            // 검색 버튼 클릭
                            var searchBtn = document.querySelector('input[type="submit"], button[type="submit"], input[value*="검색"], button[class*="search"]');
                            if (searchBtn) {{
                                searchBtn.click();
                                success = true;
                            }}
                        }}
                    }}
                }} else {{
                    // jQuery가 없는 경우 직접 검색
                    var searchInput = document.querySelector('input[name="search_word"], input[name="keyword"], input[type="text"]');
                    if (searchInput) {{
                        searchInput.value = '{material_name}';
                        searchInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        searchInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        
                        var searchBtn = document.querySelector('input[type="submit"], button[type="submit"], input[value*="검색"], button[class*="search"]');
                        if (searchBtn) {{
                            searchBtn.click();
                            success = true;
                        }}
                    }}
                }}
            }} catch (e) {{
                console.log("JavaScript 오류:", e);
            }}
            
            return {{ success: success, results: results }};
            """
            
            # JavaScript 실행
            try:
                search_response = self.driver.execute_script(ajax_script)
                if search_response and search_response.get('success'):
                    search_results = search_response.get('results', [])
                    if search_results:
                        for item in search_results:
                            if item.get('name'):
                                results.append({
                                    'name': item['name'],
                                    'price': int(item['price']) if item['price'] else 0,
                                    'site': '덴올',
                                    'note': 'AJAX API 검색 결과'
                                })
                        self.logger.info(f"덴올 AJAX API 검색 성공: {len(results)}개 결과")
                    else:
                        self.logger.warning("덴올 AJAX API 검색 결과 없음")
                else:
                    self.logger.warning("덴올 AJAX API 검색 실패")
            except Exception as e:
                self.logger.error(f"덴올 AJAX API 실행 실패: {e}")
            
            # AJAX API 실패 시 대체 방법 시도
            if not results:
                self.logger.info("덴올 AJAX API 실패, 대체 방법 시도")
                return self._search_denall_fallback(material_name)
                
        except Exception as e:
            self.logger.error(f"덴올 AJAX API 검색 실패: {e}")
            return self._search_denall_fallback(material_name)
        
        return results
    
    def _search_denall_fallback(self, material_name):
        """덴올 대체 검색 방법"""
        results = []
        try:
            self.logger.info(f"덴올 대체 검색 시도: {material_name}")
            
            # 덴올 쇼핑몰 메인 페이지에서 상품 정보 수집
            self.driver.get("https://mall.denall.com")
            time.sleep(1)
            
            # 알림창 처리
            try:
                alert = self.driver.switch_to.alert
                alert.accept()
                time.sleep(0.5)
            except:
                pass
            
            # 페이지 소스에서 상품 정보 추출
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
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
                        self.logger.info(f"덴올 상품 컨테이너 찾음: {selector} - {len(products)}개")
                        # 디버깅: 첫 번째 상품의 HTML 구조 출력
                        if products:
                            self.logger.info(f"덴올 첫 번째 상품 HTML 구조:")
                            self.logger.info(str(products[0])[:500] + "...")
                        break
                except:
                    continue
            
            if not products:
                self.logger.warning("덴올 상품을 찾을 수 없습니다.")
                return results
            
            self.logger.info(f"덴올 상품 컨테이너 찾음: {len(products)}개")
            
            # 전체 상품 처리 (20개 제한 해제)
            for i, product in enumerate(products):
                try:
                    # 상품명 추출 (덴올은 치과용품 쇼핑몰)
                    name = None
                    name_selectors = [
                        '.item-name', '.product-name', '.name', '.title',
                        'h3 a', 'h4 a', 'h5 a', 'h6 a',
                        'a[href*="product"]', 'a[href*="item"]',
                        '.link', '.item_link', '.product_link',
                        'strong', 'b', '[class*="name"]', '[class*="title"]'
                    ]
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                break
                    
                    if not name or len(name) < 2:
                        self.logger.warning(f"덴올 상품 {i}: 상품명을 찾을 수 없음")
                        continue
                    
                    # 가격 추출 (덴올은 치과용품 쇼핑몰)
                    price = 0
                    price_selectors = [
                        '.price', '.cost', '.amount', '.money', '.won',
                        'span.price', 'div.price', 'strong.price', 'em.price',
                        '.product-price', '.item-price', '.goods-price',
                                                 '[class*="price"]', '[class*="cost"]', '[class*="amount"]',
                         'span[class*="price"]', 'div[class*="price"]', 'strong[class*="price"]',
                        '.price-class', '#price', '.price-area', '.price-box'
                    ]
                    
                    for selector in price_selectors:
                        try:
                            price_elem = product.find_element(By.CSS_SELECTOR, selector)
                            price_text = price_elem.text.strip()
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price > 0:
                                    self.logger.info(f"덴올 가격 발견: {price:,}원 (선택자: {selector})")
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
                        # 개별 상품 로그 제거로 성능 향상
                
                except Exception as e:
                    continue  # 개별 상품 오류는 무시하고 계속 진행
            
            # 배치 처리로 성능 향상 - 진행상황 로그
            processed_count = len(results)
            self.logger.info(f"덴올 총 {len(products)}개 상품 중 {processed_count}개 파싱 성공")
                    
        except Exception as e:
            self.logger.error(f"덴올 대체 검색 실패: {e}")
            results.append({
                'name': '검색 중 오류가 발생했습니다',
                'price': 0,
                'site': '덴올',
                'note': f'오류: {str(e)}'
            })
        
        return results
    
    def _search_denall(self, material_name):
        """덴올 재료 검색 (비활성화 - 초고속 검색만 사용)"""
        self.logger.warning("덴올 일반 검색이 비활성화되었습니다. 초고속 검색을 사용하세요.")
        return self._search_denall_fast(material_name)
    
    def _parse_denall_results(self):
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
                        # 디버깅: 첫 번째 상품의 HTML 구조 출력
                        if products:
                            self.logger.info(f"덴올 첫 번째 상품 HTML 구조:")
                            self.logger.info(str(products[0])[:500] + "...")
                        break
                except:
                    continue
            
            for i, product in enumerate(products[:20], 1):  # 최대 20개
                try:
                    # 상품명 추출 (개선된 선택자)
                    name = ""
                    name_selectors = [
                        ".item-name", ".product-name", ".goods-name", ".name",
                        "h3", "h4", "a[href*='product']", ".title",
                        "strong", "span[class*='name']", "div[class*='name']",
                        "a[href*='goods']", "a[href*='item']", "a[href*='detail']",
                        ".item-title", ".product-title", ".goods-title"
                    ]
                    
                    for selector in name_selectors:
                        try:
                            name_elem = product.find_element(By.CSS_SELECTOR, selector)
                            name = name_elem.text.strip()
                            if name and len(name) > 2:
                                self.logger.info(f"덴올 상품명 발견: {name} (선택자: {selector})")
                                break
                        except:
                            continue
                    
                    if not name or len(name) < 2:
                        self.logger.warning(f"덴올 상품 {i}: 상품명을 찾을 수 없음")
                        continue
                    
                    # 가격 추출 (개선된 선택자)
                    price = 0
                    price_selectors = [
                        ".price", ".cost", ".amount", ".won",
                        "span[class*='price']", "span[class*='cost']", "span[class*='amount']",
                        "div[class*='price']", "div[class*='cost']", "div[class*='amount']",
                        ".item-price", ".product-price", ".goods-price",
                        "strong", "b", "em", "span", "div"
                    ]
                    
                    for selector in price_selectors:
                        try:
                            price_elem = product.find_element(By.CSS_SELECTOR, selector)
                            price_text = price_elem.text.strip()
                            if price_text and any(char.isdigit() for char in price_text):
                                # 숫자만 추출
                                import re
                                price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                if price_match:
                                    price = int(price_match.group().replace(',', ''))
                                    if price > 0:
                                        self.logger.info(f"덴올 가격 발견: {price:,}원 (선택자: {selector})")
                                        break
                        except:
                            continue
                    
                    # 결과 추가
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

    def _search_denall_mall(self, material_name):
        """덴올 쇼핑몰 재료 검색 (쿠키 로그인 지원)"""
        results = []
        try:
            self.logger.info(f"덴올 쇼핑몰 검색 시작: {material_name}")
            
            # 1. 덴올 쇼핑몰 메인 페이지로 이동
            self.driver.get("https://mall.denall.com")
            time.sleep(3)
            
            # 2. 로그인 상태 확인
            is_logged_in = self._check_denall_login_status()
            
            if not is_logged_in:
                self.logger.warning("덴올 쇼핑몰: 로그인이 필요합니다.")
                results.append({
                    'name': f"{material_name} (덴올 쇼핑몰)",
                    'price': 0,
                    'site': '덴올 쇼핑몰',
                    'link': 'https://mall.denall.com',
                    'note': '로그인 후 이용 가능한 서비스입니다.'
                })
                return results
            
            self.logger.info("덴올 쇼핑몰: 로그인 상태 확인됨")
            
            # 3. 검색창 찾기 및 검색 실행
            search_box = None
            search_selectors = [
                "input[name='keyword']",
                "input[name='search']", 
                "input[name='q']",
                "input[type='search']",
                "input[placeholder*='검색']",
                "#keyword",
                "#search",
                "#q",
                ".search_input",
                "input[class*='search']"
            ]
            
            for selector in search_selectors:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"덴올 검색창 발견: {selector}")
                    break
                except:
                    continue
            
            if search_box:
                try:
                    # 검색어 입력
                    search_box.clear()
                    search_box.send_keys(material_name)
                    time.sleep(1)
                    
                    # 검색 버튼 클릭
                    search_btn = None
                    search_btn_selectors = [
                        "button[type='submit']",
                        "input[type='submit']",
                        "button:contains('검색')",
                        "input[value*='검색']",
                        ".btn_search",
                        "#btn_search",
                        "button[onclick*='search']",
                        "input[onclick*='search']"
                    ]
                    
                    for selector in search_btn_selectors:
                        try:
                            search_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                            search_btn.click()
                            self.logger.info(f"덴올 검색 버튼 발견: {selector}")
                            time.sleep(5)
                            break
                        except:
                            continue
                            
                    # Enter 키로 검색 시도
                    if not search_btn:
                        try:
                            from selenium.webdriver.common.keys import Keys
                            search_box.send_keys(Keys.RETURN)
                            self.logger.info("Enter 키로 검색 실행")
                            time.sleep(5)
                        except:
                            pass
                            
                except Exception as e:
                    self.logger.warning(f"덴올 검색 실패: {e}")
            
            # 4. 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 디버깅을 위해 페이지 소스 저장
            with open("denall_search_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("덴올 검색 결과 HTML 저장: denall_search_debug.html")
            
            # 5. 상품 컨테이너 찾기
            products = []
            product_selectors = [
                'div.product', 'li.product', 'div.item', 'li.item',
                'div.goods', 'li.goods', 'div.list-item', 'li.list-item',
                'div[class*="product"]', 'li[class*="product"]',
                'div[class*="item"]', 'li[class*="item"]',
                'div[class*="goods"]', 'li[class*="goods"]',
                'ul li', 'ol li', 'div[class*="list"]'
            ]
            
            for selector in product_selectors:
                products = soup.select(selector)
                if products:
                    self.logger.info(f"덴올 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break
            
            if not products:
                self.logger.warning("덴올 상품을 찾을 수 없습니다.")
                return results
            
            # 6. 상품별 파싱
            for i, product in enumerate(products[:20]):  # 최대 20개까지
                try:
                    # 상품명 추출
                    name = ""
                    name_selectors = [
                        'h3', 'h4', 'div.name', 'div.title', 'div.txt',
                        'a[href*="goods"]', 'a[href*="product"]', 'a[href*="item"]',
                        '.item-name', '.product-name', '.goods-name', '.name',
                        'span[class*="name"]', 'div[class*="name"]'
                    ]
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                break
                    
                    if not name or len(name) < 2:
                        continue
                    
                    # 가격 추출
                    price = 0
                    price_selectors = [
                        '.price', '.cost', '.amount', '.value',
                        'span[class*="price"]', 'div[class*="price"]',
                        'span[class*="cost"]', 'div[class*="cost"]',
                        'span[class*="amount"]', 'div[class*="amount"]'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            price = self._extract_price(price_text)
                            if price > 0:
                                break
                    
                    # 링크 추출
                    link = ""
                    link_elem = product.select_one('a[href*="goods"], a[href*="product"], a[href*="item"]')
                    if link_elem:
                        link = link_elem.get('href', '')
                        if link and not link.startswith('http'):
                            link = f"https://mall.denall.com{link}"
                    
                    results.append({
                        'name': name,
                        'price': price,
                        'site': '덴올 쇼핑몰',
                        'link': link,
                        'note': ''
                    })
                    
                    self.logger.info(f"덴올 상품 {i+1}: {name} - {price}원")
                    
                except Exception as e:
                    self.logger.warning(f"덴올 상품 {i+1} 파싱 실패: {e}")
                    continue
            
        except Exception as e:
            self.logger.error(f"덴올 쇼핑몰 검색 실패: {e}")
            
        self.logger.info(f"덴올 쇼핑몰 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_medicommall(self, material_name):
        """메디컴몰 재료 검색 (쿠키 로그인 상태 확인 및 개선)"""
        results = []
        try:
            self.logger.info(f"메디컴몰 검색 시작: {material_name}")
            
            # 1. 메인 페이지로 이동
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(3)
            
            # 2. 로그인 상태 확인 (쿠키 로그인 상태 포함)
            is_logged_in = self._check_medicommall_login_status()
            
            if is_logged_in:
                self.logger.info("메디컴몰: 쿠키 로그인 상태 확인됨")
            else:
                self.logger.warning("메디컴몰: 로그아웃 상태입니다. 쿠키 로그인이 필요합니다.")
            
            # 3. 검색창 찾기 및 검색 실행 (로그인 상태에 따른 개선)
            search_success = False
            
            # 먼저 메인 페이지에서 검색 시도
            search_box = None
            search_selectors = [
                "input[name='keyword']",
                "input[name='search']", 
                "input[name='q']",
                "input[type='search']",
                "input[placeholder*='검색']",
                "#keyword",
                "#search",
                "#q",
                ".search_input",
                "input[class*='search']"
            ]
            
            for selector in search_selectors:
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                    self.logger.info(f"메디컴몰 검색창 발견: {selector}")
                    break
                except:
                    continue
            
            if search_box:
                try:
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
                        "#btn_search",
                        "button[onclick*='search']",
                        "input[onclick*='search']"
                    ]
                    
                    for selector in search_btn_selectors:
                        try:
                            search_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                            search_btn.click()
                            self.logger.info(f"메디컴몰 검색 버튼 발견: {selector}")
                            time.sleep(5)
                            search_success = True
                            break
                        except:
                            continue
                            
                    # Enter 키로 검색 시도
                    if not search_success:
                        try:
                            from selenium.webdriver.common.keys import Keys
                            search_box.send_keys(Keys.RETURN)
                            self.logger.info("Enter 키로 검색 실행")
                            time.sleep(5)
                            search_success = True
                        except:
                            pass
                            
                except Exception as e:
                    self.logger.warning(f"메인 페이지 검색 실패: {e}")
            
            # 4. 직접 검색 URL로 이동 시도 (메인 페이지 검색 실패 시)
            if not search_success:
                try:
                    # 로그인 상태에 따른 다른 검색 URL 사용
                    if is_logged_in:
                        # 로그인된 상태: 회원 전용 검색 URL
                        search_url = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={material_name}&recentCount=10"
                    else:
                        # 비로그인 상태: 일반 검색 URL
                        search_url = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={material_name}"
                    
                    self.driver.get(search_url)
                    time.sleep(5)
                    self.logger.info(f"메디컴몰 검색 후 URL: {self.driver.current_url}")
                    search_success = True
                except Exception as e:
                    self.logger.error(f"직접 검색 URL 이동 실패: {e}")
            
            # 5. 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 디버깅을 위해 페이지 소스 저장
            with open("medicommall_search_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("메디컴몰 검색 결과 HTML 저장: medicommall_search_debug.html")
            
            # 6. 메디컴몰 특화 상품 컨테이너 찾기 (실제 HTML 구조에 맞춤)
            products = []
            product_selectors = [
                'div.item-display li',  # 메디컴몰 실제 구조
                'div.item-display.type-gallery .list ul li',  # 더 구체적인 선택자
                'li .space', 'div.space', 'li.space', 
                'div.item', 'li.item', 'div.product', 'li.product', 
                'div.goods', 'li.goods', 'div.list-item', 'li.list-item',
                'div[class*="item"]', 'li[class*="item"]',
                'div[class*="product"]', 'li[class*="product"]',
                'div[class*="goods"]', 'li[class*="goods"]',
                'ul li', 'ol li', 'div[class*="list"]',
                # 추가 선택자들
                '.product-list li', '.item-list li', '.goods-list li',
                'div[class*="list"] li', 'div[class*="item"] li'
            ]
            
            for selector in product_selectors:
                products = soup.select(selector)
                if products:
                    self.logger.info(f"메디컴몰 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break
            
            if not products:
                self.logger.warning("메디컴몰 상품을 찾을 수 없습니다.")
                # 디버깅을 위해 페이지 소스 저장
                self.save_page_source_for_debug("medicommall_no_products")
                return results
            
            # 7. 상품별 파싱 (실제 HTML 구조에 맞춤)
            for i, product in enumerate(products[:20]):  # 최대 20개까지
                try:
                    # 상품명 추출 (메디컴몰 실제 구조에 맞춤)
                    name = ""
                    name_selectors = [
                        'div.txt strong',  # 메디컴몰 실제 구조
                        'strong', 
                        'div.name strong', 'div.title strong',
                        'h3', 'h4', 'div.txt', 'div.name', 'div.title',
                        'a[href*="goods"]', 'a[href*="product"]', 'a[href*="item"]',
                        '.item-name', '.product-name', '.goods-name', '.name',
                        'span[class*="name"]', 'div[class*="name"]'
                    ]
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                self.logger.info(f"메디컴몰 상품명 발견: {name} (선택자: {selector})")
                                break
                    
                    if not name or len(name) < 2:
                        self.logger.warning(f"메디컴몰 상품 {i+1}: 상품명을 찾을 수 없음")
                        continue
                    
                    # 가격 추출 (메디컴몰 실제 구조에 맞춤)
                    price = 0
                    price_text = None
                    
                    # 메디컴몰 실제 가격 선택자들
                    price_selectors = [
                        'div.price span.cost strong',  # 메디컴몰 실제 구조
                        'div.price strong',
                        'div.price span.cost',
                        'div.price',
                        'span.cost strong',
                        'span.cost',
                        'div.price span',
                        'div.price em',
                        'div.price b',
                        # 추가 가격 선택자들
                        'div[class*="price"] strong',
                        'span[class*="price"] strong',
                        'div[class*="cost"] strong',
                        'span[class*="cost"] strong'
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
                            self.logger.info(f"메디컴몰 로그인 필요 상품: {name}")
                            results.append({
                                'name': name,
                                'price': 0,
                                'site': '메디컴몰',
                                'note': '로그인 필요'
                            })
                        else:
                            # 실제 가격 추출
                            import re
                            price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                            if price_match:
                                price = int(price_match.group().replace(',', ''))
                                if price > 0:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '메디컴몰'
                                    })
                                    # 개별 상품 로그 제거로 성능 향상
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
                        # 가격 요소가 없어도 상품명은 수집
                        results.append({
                            'name': name,
                            'price': 0,
                            'site': '메디컴몰',
                            'note': '가격 정보 없음'
                        })
                        # 개별 상품 로그 제거로 성능 향상
                    
                except Exception as e:
                    continue  # 개별 상품 오류는 무시하고 계속 진행
            
            # 8. 결과가 없으면 대체 검색 시도
            if not results:
                self.logger.info("메디컴몰 대체 검색 시도")
                results = self._search_medicommall_alternative(material_name)
            
            self.logger.info(f"메디컴몰 검색 완료: {len(results)}개 결과")
            return results
            
        except Exception as e:
            self.logger.error(f"메디컴몰 검색 실패: {e}")
            return results
    
    def _search_bluepharm(self, material_name):
        """블루팜코리아 재료 검색 (비활성화 - 초고속 검색만 사용)"""
        self.logger.warning("블루팜코리아 일반 검색이 비활성화되었습니다. 초고속 검색을 사용하세요.")
        return self._search_bluepharm_fast(material_name)
    
    def _check_medicommall_login_status(self):
        """메디컴몰 로그인 상태 확인 (개선)"""
        try:
            # GD5SESSID 쿠키 확인
            cookies = self.driver.get_cookies()
            gd5sessid = None
            
            for cookie in cookies:
                if cookie['name'] == 'GD5SESSID':
                    gd5sessid = cookie['value']
                    break
            
            if gd5sessid:
                self.logger.info(f"메디컴몰 GD5SESSID 쿠키 발견: {gd5sessid[:10]}...")
            else:
                self.logger.warning("메디컴몰 GD5SESSID 쿠키가 없습니다")
                return False
            
            # 현재 URL 확인
            current_url = self.driver.current_url
            self.logger.info(f"메디컴몰 현재 URL: {current_url}")
            
            # 페이지 소스에서 로그인 상태 확인
            page_source = self.driver.page_source
            
            # 로그인 상태 지표들 확인 (메디컴몰 특성에 맞게)
            login_indicators = [
                "로그아웃", "마이페이지", "주문조회", "장바구니", "내정보수정",
                "Logout", "MyPage", "Order", "Cart", "Member"
            ]
            
            logout_indicators = [
                "로그인", "회원가입", "Login", "SignUp", "Join"
            ]
            
            # 로그인 상태 확인 (더 정확한 검색)
            found_login = any(indicator in page_source for indicator in login_indicators)
            found_logout = any(indicator in page_source for indicator in logout_indicators)
            
            # 특별히 로그아웃 링크 확인
            has_logout_link = "member/logout.php" in page_source
            has_mypage_link = "mypage/index.php" in page_source
            
            # 현재 URL도 확인
            is_mypage = 'mypage' in current_url
            
            # 로그인 상태 판단 로직 개선 (메디컴몰 특성 반영)
            self.logger.info(f"로그인 상태 판단: found_logout={found_logout}, found_login={found_login}, is_mypage={is_mypage}, has_logout_link={has_logout_link}, has_mypage_link={has_mypage_link}")
            
            # 메디컴몰의 경우 로그인과 로그아웃이 동시에 나타날 수 있음
            # 로그아웃 링크가 있으면 로그인된 상태로 판단 (가장 확실한 지표)
            if has_logout_link:
                self.logger.info("메디컴몰 로그인 상태 확인됨 (로그아웃 링크 발견)")
                return True
            elif found_logout:
                self.logger.info("메디컴몰 로그인 상태 확인됨 (로그아웃 버튼 발견)")
                return True
            elif found_login and not found_logout:
                # 로그인 버튼만 있고 로그아웃 버튼이 없으면 로그아웃 상태
                self.logger.warning("메디컴몰 로그아웃 상태 확인됨 (로그인 버튼만 발견)")
                return False
            elif is_mypage:
                # 마이페이지에 있으면 로그인된 상태
                self.logger.info("메디컴몰 로그인 상태 확인됨 (마이페이지 접근)")
                return True
            else:
                # 쿠키는 있지만 로그인/로그아웃 지표가 명확하지 않은 경우
                # 추가 검증을 위해 실제 요소 확인
                try:
                    # 로그아웃 링크나 버튼을 직접 찾아보기
                    logout_elements = self.driver.find_elements(By.XPATH, "//a[contains(text(), '로그아웃')] | //a[contains(text(), 'Logout')] | //button[contains(text(), '로그아웃')] | //button[contains(text(), 'Logout')]")
                    if logout_elements:
                        for elem in logout_elements:
                            if elem.is_displayed():
                                self.logger.info("메디컴몰 로그인 상태 확인됨 (로그아웃 요소 발견)")
                                return True
                    
                    # 로그인 링크나 버튼을 직접 찾아보기
                    login_elements = self.driver.find_elements(By.XPATH, "//a[contains(text(), '로그인')] | //a[contains(text(), 'Login')] | //button[contains(text(), '로그인')] | //button[contains(text(), 'Login')]")
                    if login_elements:
                        for elem in login_elements:
                            if elem.is_displayed():
                                self.logger.warning("메디컴몰 로그아웃 상태 확인됨 (로그인 요소 발견)")
                                return False
                    
                    # 사용자 정보가 표시되는 요소 확인
                    user_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), '님')] | //*[contains(@class, 'user')] | //*[contains(@class, 'member')]")
                    if user_elements:
                        for elem in user_elements:
                            if elem.is_displayed() and ("님" in elem.text or "user" in elem.get_attribute("class") or "member" in elem.get_attribute("class")):
                                self.logger.info(f"메디컴몰 로그인 상태 확인됨 (사용자 정보 발견: {elem.text[:20]}...)")
                                return True
                    
                except Exception as e:
                    self.logger.warning(f"요소 검증 중 오류: {e}")
                
                self.logger.warning("메디컴몰 로그인 상태 불명확 (쿠키는 있음)")
                return False
            
        except Exception as e:
            self.logger.warning(f"메디컴몰 로그인 상태 확인 실패: {e}")
            return False

    def _check_bluepharm_login_status(self):
        """블루팜코리아 로그인 상태 확인 (쿠키 로그인 포함)"""
        try:
            # 쿠키 확인
            cookies = self.driver.get_cookies()
            bluepharm_cookies = ['PHPSESSID', 'user_id', 'login_id', 'member_id', 'AuthShopCOOKIEID', 'AuthIndividualMember', 'AuthCounterCOOKIEID']
            found_cookies = []
            
            for cookie in cookies:
                if cookie['name'] in bluepharm_cookies:
                    found_cookies.append(cookie['name'])
            
            if found_cookies:
                self.logger.info(f"블루팜코리아 로그인 쿠키 발견: {found_cookies}")
                
                # 실제 검색 기능 테스트 (가장 확실한 방법)
                try:
                    # 검색창이 있는지 확인 (CSS 선택자 사용)
                    search_input = None
                    search_selectors = [
                        "input[type='text']",
                        "input[name*='search']",
                        "input[name*='keyword']",
                        "form fieldset div input[type='text']",
                        "div[class*='search'] input",
                        "div[class*='header'] input",
                        "form input[type='text']"
                    ]
                    
                    for selector in search_selectors:
                        try:
                            search_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if search_input.is_displayed() and search_input.is_enabled():
                                break
                        except:
                            continue
                    
                    if search_input:
                        # 검색창에 테스트 입력
                        search_input.clear()
                        search_input.send_keys("테스트")
                        time.sleep(1)
                        
                        # 검색 버튼 클릭 시도 (CSS 선택자 사용)
                        search_button = None
                        button_selectors = [
                            "input[type='submit']",
                            "button[type='submit']",
                            ".search_btn",
                            ".btn_search",
                            "form fieldset div input[type='submit']",
                            "form button",
                            "div[class*='search'] button",
                            "div[class*='search'] input[type='submit']"
                        ]
                        
                        for selector in button_selectors:
                            try:
                                search_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                                if search_button.is_displayed() and search_button.is_enabled():
                                    search_button.click()
                                    time.sleep(2)
                                    
                                    # 검색 결과 페이지 확인
                                    current_url = self.driver.current_url
                                    if "search" in current_url.lower() or "result" in current_url.lower():
                                        self.logger.info("블루팜코리아: 검색 가능 (검색 결과 페이지로 이동)")
                                        return True
                                    else:
                                        # 페이지 소스에서 로그인 요구 메시지 확인
                                        page_source = self.driver.page_source
                                        if "로그인" in page_source and ("필요" in page_source or "이용" in page_source):
                                            self.logger.warning("블루팜코리아: 로그인이 필요한 서비스입니다")
                                            return False
                                        else:
                                            self.logger.info("블루팜코리아: 검색 가능 (로그인 요구 메시지 없음)")
                                            return True
                                    
                                    break
                            except:
                                continue
                            
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 검색창 테스트 실패: {e}")
                    # 검색창 테스트 실패해도 쿠키가 있으면 로그인 상태로 간주
                    return True
            
            # 로그인 폼 확인 (블루팜코리아는 로그인 폼이 사이트 주소에 있음)
            try:
                login_form = self.driver.find_element(By.CSS_SELECTOR, "form[action*='login'], form[method='post'], .login-form, [class*='login']")
                if login_form.is_displayed():
                    self.logger.warning("블루팜코리아 로그인 폼 감지됨")
                    return False
            except:
                pass
            
            # 페이지 소스 확인
            page_source = self.driver.page_source
            found_logout = "로그아웃" in page_source
            found_mypage = "마이페이지" in page_source
            found_login = "로그인" in page_source
            found_member = "회원" in page_source and "로그인" in page_source
            
            self.logger.info(f"블루팜코리아 로그인 상태 체크: 로그아웃={found_logout}, 마이페이지={found_mypage}, 로그인={found_login}, 회원로그인={found_member}")
            
            # 로그인 상태 판단 로직
            if found_logout or found_mypage:
                self.logger.info("블루팜코리아: 로그인 상태 확인됨 (로그아웃/마이페이지 발견)")
                return True
            elif found_login and not found_logout and found_member:
                self.logger.warning("블루팜코리아: 로그아웃 상태 (로그인 버튼 발견)")
                return False
            else:
                current_url = self.driver.current_url
                if "login" in current_url.lower():
                    self.logger.warning("블루팜코리아: 로그인 페이지에 있음")
                    return False
                # 기본적으로 로그아웃 상태로 간주 (안전하게)
                self.logger.warning("블루팜코리아: 로그아웃 상태로 간주")
                return False
        except Exception as e:
            self.logger.error(f"블루팜코리아 로그인 상태 체크 중 오류: {e}")
            return False
    
    def _parse_bluepharm_results(self):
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
                            import re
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
    
    def _extract_price(self, price_text):
        """가격 텍스트에서 숫자 추출"""
        try:
            if not price_text:
                return None
            
            # 다양한 가격 형식 처리
            # 1. 쉼표 제거
            text = price_text.replace(',', '').replace(' ', '')
            
            # 2. 원, won, ₩ 제거
            text = re.sub(r'[원|won|₩|\\]', '', text, flags=re.IGNORECASE)
            
            # 3. 숫자만 추출 (소수점 제외)
            price_match = re.search(r'[\d,]+', text)
            if price_match:
                price_str = price_match.group().replace(',', '')
                # 숫자인지 확인
                if price_str.isdigit():
                    price = int(price_str)
                    # 합리적인 가격 범위 확인 (1원 ~ 1억원)
                    if 1 <= price <= 100000000:
                        return price
            
            # 4. 다른 패턴 시도 (예: "가격: 15,000원")
            price_match = re.search(r'(\d{1,3}(?:,\d{3})*)', text)
            if price_match:
                price_str = price_match.group().replace(',', '')
                if price_str.isdigit():
                    price = int(price_str)
                    if 1 <= price <= 100000000:
                        return price
            
            return None
        except Exception as e:
            self.logger.warning(f"가격 추출 실패: {price_text} - {e}")
            return None
    
    def close(self):
        """WebDriver 종료"""
        if self.driver:
            self.driver.quit() 
    
    def save_page_source_for_debug(self, filename_prefix="debug_page"):
        """디버깅을 위해 페이지 소스 저장"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{filename_prefix}_{timestamp}.html"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            
            self.logger.info(f"페이지 소스 저장됨: {filename}")
            return filename
        except Exception as e:
            self.logger.error(f"페이지 소스 저장 실패: {e}")
            return None
    
    def find_search_form_generic(self):
        """일반적인 검색 폼 찾기"""
        try:
            # 1. 검색창 찾기
            search_box = None
            search_selectors = [
                "input[type='text']", "input[type='search']", "input[name*='search']",
                "input[name*='keyword']", "input[name*='q']", "input[name*='word']",
                "input[placeholder*='검색']", "input[placeholder*='Search']",
                "#search", "#keyword", "#q", ".search", ".search-input"
            ]
            
            for selector in search_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            # 검색창으로 보이는지 확인 (placeholder나 name에 검색 관련 텍스트가 있는지)
                            placeholder = element.get_attribute('placeholder') or ''
                            name = element.get_attribute('name') or ''
                            id_attr = element.get_attribute('id') or ''
                            
                            if any(keyword in (placeholder + name + id_attr).lower() 
                                   for keyword in ['search', '검색', 'keyword', 'q', 'word']):
                                search_box = element
                                self.logger.info(f"일반 검색창 찾음: {selector}")
                                break
                    if search_box:
                        break
                except:
                    continue
            
            # 2. 검색 버튼 찾기
            search_btn = None
            search_btn_selectors = [
                "input[type='submit']", "button[type='submit']", "input[type='button']",
                "button", "input[value*='검색']", "button:contains('검색')",
                "input[value*='Search']", "button:contains('Search')",
                ".btn-search", ".search-btn", "#search-btn", ".btn", "input[type='image']"
            ]
            
            for selector in search_btn_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            # 검색 버튼으로 보이는지 확인
                            value = element.get_attribute('value') or ''
                            text = element.text or ''
                            onclick = element.get_attribute('onclick') or ''
                            
                            if any(keyword in (value + text + onclick).lower() 
                                   for keyword in ['search', '검색', 'submit']):
                                search_btn = element
                                self.logger.info(f"일반 검색 버튼 찾음: {selector}")
                                break
                    if search_btn:
                        break
                except:
                    continue
            
            return search_box, search_btn
            
        except Exception as e:
            self.logger.error(f"일반 검색 폼 찾기 실패: {e}")
            return None, None
    
    def extract_price_from_product_page(self, site_name, product_url):
        """특정 제품 페이지에서 가격 추출"""
        if not self.driver:
            self.logger.error("WebDriver가 초기화되지 않아 가격 추출 불가")
            return None
            
        try:
            self.logger.info(f"{site_name} 제품 페이지 가격 추출 시작: {product_url}")
            
            # 제품 페이지로 이동
            self.driver.get(product_url)
            time.sleep(3)
            
            # 팝업 및 모달 처리
            self._handle_popups_and_modals()
            
            # 페이지 로딩 대기
            time.sleep(2)
            
            if site_name == "이덴트":
                return self._extract_price_from_edent_product()
            elif site_name == "DV몰":
                return self._extract_price_from_dvmall_product()
            elif site_name == "덴올":
                return self._extract_price_from_denall_product()
            elif site_name == "메디컴몰":
                return self._extract_price_from_medicommall_product()
            elif site_name in ["블루팜코리아", "블루팜"]:
                return self._extract_price_from_bluepharm_product()
            else:
                return self._extract_price_from_generic_product()
                
        except Exception as e:
            self.logger.error(f"제품 페이지 가격 추출 실패 ({site_name}): {e}")
            return None
    
    def _extract_price_from_edent_product(self):
        """이덴트 제품 페이지에서 가격 추출"""
        try:
            # 이덴트 제품 페이지의 가격 선택자들
            price_selectors = [
                ".price", ".cost", ".amount", ".money", ".won",
                "span.price", "div.price", "strong.price", "em.price",
                ".product-price", ".item-price", ".goods-price",
                "[class*='price']", "[class*='cost']", "[class*='amount']",
                "span[class*='price']", "div[class*='price']", "strong[class*='price']",
                ".price-class", "#price", ".price-area", ".price-box"
            ]
            
            for selector in price_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            price_text = element.text.strip()
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price:
                                    self.logger.info(f"이덴트 제품 가격 추출 성공: {price:,}원 (선택자: {selector})")
                                    return price
                except:
                    continue
            
            # 제품명도 함께 추출 시도
            product_name = None
            name_selectors = [
                ".product-name", ".item-name", ".goods-name", ".name", ".title",
                "h1", "h2", "h3", "strong", "b", "[class*='name']", "[class*='title']"
            ]
            
            for selector in name_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            name_text = element.text.strip()
                            if name_text and len(name_text) > 2:
                                product_name = name_text
                                break
                    if product_name:
                        break
                except:
                    continue
            
            self.logger.warning(f"이덴트 제품 가격을 찾을 수 없음. 제품명: {product_name}")
            return None
            
        except Exception as e:
            self.logger.error(f"이덴트 제품 가격 추출 실패: {e}")
            return None
    
    def _extract_price_from_dvmall_product(self):
        """DV몰 제품 페이지에서 가격 추출"""
        try:
            price_selectors = [
                ".price", ".cost", ".amount", ".money", ".won",
                "span.price", "div.price", "strong.price", "em.price",
                ".product-price", ".item-price", ".goods-price",
                "[class*='price']", "[class*='cost']", "[class*='amount']"
            ]
            
            for selector in price_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            price_text = element.text.strip()
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price:
                                    self.logger.info(f"DV몰 제품 가격 추출 성공: {price:,}원")
                                    return price
                except:
                    continue
            
            self.logger.warning("DV몰 제품 가격을 찾을 수 없음")
            return None
            
        except Exception as e:
            self.logger.error(f"DV몰 제품 가격 추출 실패: {e}")
            return None
    
    def _extract_price_from_denall_product(self):
        """덴올 제품 페이지에서 가격 추출"""
        try:
            price_selectors = [
                ".price", ".cost", ".amount", ".money", ".won",
                "span.price", "div.price", "strong.price", "em.price",
                ".product-price", ".item-price", ".goods-price",
                "[class*='price']", "[class*='cost']", "[class*='amount']"
            ]
            
            for selector in price_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            price_text = element.text.strip()
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price:
                                    self.logger.info(f"덴올 제품 가격 추출 성공: {price:,}원")
                                    return price
                except:
                    continue
            
            self.logger.warning("덴올 제품 가격을 찾을 수 없음")
            return None
            
        except Exception as e:
            self.logger.error(f"덴올 제품 가격 추출 실패: {e}")
            return None
    
    def _extract_price_from_medicommall_product(self):
        """메디컴몰 제품 페이지에서 가격 추출"""
        try:
            price_selectors = [
                ".price", ".cost", ".amount", ".money", ".won",
                "span.price", "div.price", "strong.price", "em.price",
                ".product-price", ".item-price", ".goods-price",
                "[class*='price']", "[class*='cost']", "[class*='amount']"
            ]
            
            for selector in price_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            price_text = element.text.strip()
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price:
                                    self.logger.info(f"메디컴몰 제품 가격 추출 성공: {price:,}원")
                                    return price
                except:
                    continue
            
            self.logger.warning("메디컴몰 제품 가격을 찾을 수 없음")
            return None
            
        except Exception as e:
            self.logger.error(f"메디컴몰 제품 가격 추출 실패: {e}")
            return None
    
    def _extract_price_from_bluepharm_product(self):
        """블루팜코리아 제품 페이지에서 가격 추출"""
        try:
            price_selectors = [
                ".price", ".cost", ".amount", ".money", ".won",
                "span.price", "div.price", "strong.price", "em.price",
                ".product-price", ".item-price", ".goods-price",
                "[class*='price']", "[class*='cost']", "[class*='amount']"
            ]
            
            for selector in price_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            price_text = element.text.strip()
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price:
                                    self.logger.info(f"블루팜코리아 제품 가격 추출 성공: {price:,}원")
                                    return price
                except:
                    continue
            
            self.logger.warning("블루팜코리아 제품 가격을 찾을 수 없음")
            return None
            
        except Exception as e:
            self.logger.error(f"블루팜코리아 제품 가격 추출 실패: {e}")
            return None
    
    def _extract_price_from_generic_product(self):
        """일반적인 제품 페이지에서 가격 추출"""
        try:
            price_selectors = [
                ".price", ".cost", ".amount", ".money", ".won",
                "span.price", "div.price", "strong.price", "em.price",
                ".product-price", ".item-price", ".goods-price",
                "[class*='price']", "[class*='cost']", "[class*='amount']",
                "span", "div", "strong", "em", "b", "i"
            ]
            
            for selector in price_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            price_text = element.text.strip()
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price:
                                    self.logger.info(f"일반 제품 가격 추출 성공: {price:,}원 (선택자: {selector})")
                                    return price
                except:
                    continue
            
            self.logger.warning("일반 제품 가격을 찾을 수 없음")
            return None
            
        except Exception as e:
            self.logger.error(f"일반 제품 가격 추출 실패: {e}")
            return None
    
    def _search_medicommall_fast(self, material_name):
        """메디컴몰 초고속 검색 (개선된 버전)"""
        results = []
        try:
            self.logger.info(f"메디컴몰 고속 검색 시작: {material_name}")
            
            # 메인 페이지로 이동
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(1)
            
            # 로그인 상태 확인 (페이지 로딩 후)
            is_logged_in = self._check_medicommall_login_status()
            if not is_logged_in:
                self.logger.warning("메디컴몰 로그인이 필요합니다")
                return [{
                    'name': f'{material_name} (검색 결과)',
                    'price': 0,
                    'site': '메디컴몰',
                    'note': '로그인 필요 - 검색 불가',
                    'link': 'https://www.medicommall.co.kr/member/login.php'
                }]
            
            # 로그인 세션 확인 (간소화)
            try:
                # 현재 URL 확인 (마이페이지로 리다이렉트되었는지 확인)
                current_url = self.driver.current_url
                if 'mypage' in current_url:
                    self.logger.info("마이페이지로 리다이렉트됨, 메인 페이지로 이동")
                    self.driver.get("https://www.medicommall.co.kr")
                    time.sleep(1)  # 2초에서 1초로 단축
                
                # 로그인 상태 확인
                main_logged_in = self._check_medicommall_login_status()
                if main_logged_in:
                    self.logger.info("메디컴몰 메인 페이지 로그인 상태 확인됨")
                else:
                    self.logger.warning("메디컴몰 메인 페이지에서 로그인 상태 확인 실패")
                    
            except Exception as e:
                self.logger.warning(f"메디컴몰 세션 확인 실패: {e}")
            

            
            # 모달 창 처리
            self._handle_popups_and_modals()
            
            # 검색창 찾기 (다양한 선택자 시도)
            search_input = None
            search_selectors = [
                "input[name='keyword']", "input[name='search']", "input[name='searchWord']",
                "input[placeholder*='검색']", "input[type='text']", "#search", "#keyword",
                "input.search", "input.search-input", "input[class*='search']"
            ]
            
            for selector in search_selectors:
                try:
                    search_input = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    if search_input.is_displayed() and search_input.is_enabled():
                        self.logger.info(f"메디컴몰 검색창 발견: {selector}")
                        break
                except:
                    continue
            
            if not search_input:
                self.logger.error("메디컴몰 검색창을 찾을 수 없음")
                return [{
                    'name': '검색창을 찾을 수 없습니다',
                    'price': 0,
                    'site': '메디컴몰',
                    'note': '검색창을 찾을 수 없습니다.'
                }]
            
            # 검색 실행
            search_input.clear()
            search_input.send_keys(material_name)
            time.sleep(0.3)  # 0.5초에서 0.3초로 단축
            
            # Enter 키로 즉시 검색 (버튼 찾기 시간 절약)
            from selenium.webdriver.common.keys import Keys
            search_input.send_keys(Keys.RETURN)
            time.sleep(1.0)  # 1.5초에서 1.0초로 단축
            
            # 검색 결과 페이지 확인
            current_url = self.driver.current_url
            self.logger.info(f"메디컴몰 검색 후 URL: {current_url}")
            
            # 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 디버그용 HTML 저장
            with open("medicommall_search_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("메디컴몰 검색 결과 HTML 저장: medicommall_search_debug.html")
            
            # "상품이 존재하지 않습니다" 메시지 확인
            no_data_elem = soup.select_one('.no-data')
            if no_data_elem and "상품이 존재하지 않습니다" in no_data_elem.get_text():
                self.logger.info(f"메디컴몰 '{material_name}' 검색 결과 없음")
                return [{
                    'name': f'"{material_name}" 검색 결과 없음',
                    'price': 0,
                    'site': '메디컴몰',
                    'note': '검색 결과가 없습니다.'
                }]
            
            # 상품 목록 찾기 (다양한 선택자 시도)
            products = []
            product_selectors = [
                'div.item-display li', '.item', '.product', '[class*="item"]', '[class*="product"]',
                'li[class*="item"]', 'div[class*="item"]', '.product-item', '.item-display',
                '.search-result .item', '.list-item', '.goods-item'
            ]
            
            for selector in product_selectors:
                products = soup.select(selector)
                if products:
                    self.logger.info(f"메디컴몰 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break
            
            if not products:
                # 대체 방법: 모든 li에서 상품 정보 찾기
                all_lis = soup.select('li')
                for li in all_lis:
                    if li.select_one('.item-name, .name, h3, h4, a'):
                        products.append(li)
                
                self.logger.info(f"메디컴몰 대체 방법으로 상품 찾음: {len(products)}개")
            
            if products:
                # 상품 수 제한 (성능 최적화)
                max_products = 1  # 최대 1개 처리 (속도 향상)
                for i, product in enumerate(products[:max_products]):
                    try:
                        # 상품명 추출 (최적화)
                        name = None
                        name_elem = product.select_one('div.txt strong')  # 메디컴몰 실제 구조
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                        
                        # 잘못된 상품명 필터링 (개선)
                        invalid_names = [
                            '더보기', '상세보기', '구매하기', '장바구니 담기', '바로가기',
                            '검색', '로그인', '회원가입', '장바구니', '주문조회',
                            '문의 제목', '문의 내용', '첨부파일', '닫기', '확인',
                            '취소', '이전', '다음', '처음', '마지막', '페이지',
                            '개', '원', '수량', '가격', '상품', '제품', '품목'
                        ]
                        
                        if name and len(name) > 2:
                            # 잘못된 상품명인지 확인
                            is_invalid = False
                            for invalid in invalid_names:
                                if invalid in name or name == invalid:
                                    is_invalid = True
                                    break
                            
                            # 숫자만으로 구성된 이름도 제외
                            if name.isdigit() or name.replace(',', '').replace('.', '').isdigit():
                                is_invalid = True
                            
                            if not is_invalid:
                                # 가격 추출 (정확한 CSS 선택자 사용)
                                price = 0
                                price_text = None
                                
                                # 메디컴몰 가격 추출 (정확한 CSS 선택자 사용)
                                price_text = None
                                
                                # 1. 제공된 정확한 CSS 선택자 사용
                                exact_selectors = [
                                    'div.price.gd-default span strong',
                                    'div.price span strong',
                                    '.price.gd-default strong',
                                    '.price strong',
                                    'div.price strong'
                                ]
                                
                                for selector in exact_selectors:
                                    try:
                                        price_elem = product.select_one(selector)
                                        if price_elem:
                                            temp_text = price_elem.get_text(strip=True)
                                            if temp_text and any(char.isdigit() for char in temp_text):
                                                price_text = temp_text
                                                self.logger.info(f"메디컴몰 정확한 가격 요소 발견: {price_text}")
                                                break
                                    except:
                                        continue
                                
                                # 2. fallback: 모든 strong 태그에서 "원" 포함 텍스트 찾기
                                if not price_text:
                                    strongs = product.find_all('strong')
                                    for strong in strongs:
                                        strong_text = strong.get_text(strip=True)
                                        if '원' in strong_text and any(char.isdigit() for char in strong_text):
                                            # 상품명이 아닌 가격인지 확인 (상품명에는 보통 "원"이 없음)
                                            if len(strong_text) < 50:  # 가격은 보통 짧음
                                                price_text = strong_text
                                                self.logger.info(f"메디컴몰 기본 가격 요소 발견: {price_text}")
                                                break
                                
                                # 3. 최종 fallback: 간단한 선택자들
                                if not price_text:
                                    quick_selectors = ['div.price strong', '.price strong', 'strong']
                                    for selector in quick_selectors:
                                        try:
                                            price_elem = product.select_one(selector)
                                            if price_elem:
                                                temp_text = price_elem.get_text(strip=True)
                                                if temp_text and '원' in temp_text and any(char.isdigit() for char in temp_text):
                                                    price_text = temp_text
                                                    self.logger.info(f"메디컴몰 fallback 가격 요소 발견: {price_text}")
                                                    break
                                        except:
                                            continue
                                
                                
                                if price_text:
                                    # "회원가입 후 구매가능" 처리
                                    if "회원가입" in price_text or "로그인" in price_text:
                                        # 상품 링크 추출 (최적화)
                                        product_link = None
                                        link_elem = product.select_one('a[href*="goods_view.php"]')
                                        if link_elem and 'href' in link_elem.attrs:
                                            product_link = link_elem['href']
                                            if not product_link.startswith('http'):
                                                product_link = f"https://www.medicommall.co.kr{product_link}"
                                        
                                        # "회원가입 후 구매가능" 상품은 상세 페이지에서 가격 추출 시도
                                        if product_link and i < 1:  # 상위 1개만 상세 페이지 접속 (속도 향상)
                                            try:
                                                detail_price = self._extract_medicommall_detail_price(product_link)
                                                if detail_price and detail_price > 0:
                                                    results.append({
                                                        'name': name,
                                                        'price': detail_price,
                                                        'site': '메디컴몰',
                                                        'note': '상세페이지에서 추출'
                                                    })
                                                else:
                                                    results.append({
                                                        'name': name,
                                                        'price': 0,
                                                        'site': '메디컴몰',
                                                        'note': '회원 전용 상품',
                                                        'link': product_link
                                                    })
                                            except Exception as e:
                                                self.logger.warning(f"메디컴몰 상세 페이지 접속 실패: {e}")
                                                results.append({
                                                    'name': name,
                                                    'price': 0,
                                                    'site': '메디컴몰',
                                                    'note': '회원 전용 상품',
                                                    'link': product_link
                                                })
                                        else:
                                            results.append({
                                                'name': name,
                                                'price': 0,
                                                'site': '메디컴몰',
                                                'note': '회원 전용 상품',
                                                'link': product_link
                                            })
                                    else:
                                        # 실제 가격 추출
                                        price = self._extract_price(price_text)
                                        if price is not None and price > 0:
                                            # 상품 링크도 함께 추출
                                            product_link = None
                                            link_elem = product.select_one('a[href*="goods_view.php"]')
                                            if link_elem and 'href' in link_elem.attrs:
                                                product_link = link_elem['href']
                                                if not product_link.startswith('http'):
                                                    product_link = f"https://www.medicommall.co.kr{product_link}"
                                            
                                            results.append({
                                                'name': name, 
                                                'price': price, 
                                                'site': '메디컴몰',
                                                'link': product_link
                                            })
                                        else:
                                            results.append({
                                                'name': name,
                                                'price': 0,
                                                'site': '메디컴몰',
                                                'note': '가격 정보 없음'
                                            })
                                else:
                                    # 가격 요소가 없으면 상세 페이지에서 가격 추출 시도
                                    product_link = None
                                    link_elem = product.select_one('a[href*="goods_view.php"]')
                                    if link_elem and 'href' in link_elem.attrs:
                                        product_link = link_elem['href']
                                        if not product_link.startswith('http'):
                                            product_link = f"https://www.medicommall.co.kr{product_link}"
                                    
                                    # 상세 페이지에서 가격 추출 시도
                                    if product_link and i < 1:  # 상위 1개만 상세 페이지 접속 (속도 향상)
                                        try:
                                            detail_price = self._extract_medicommall_detail_price(product_link)
                                            if detail_price and detail_price > 0:
                                                results.append({
                                                    'name': name,
                                                    'price': detail_price,
                                                    'site': '메디컴몰',
                                                    'note': '상세페이지에서 추출'
                                                })
                                            else:
                                                results.append({
                                                    'name': name,
                                                    'price': 0,
                                                    'site': '메디컴몰',
                                                    'note': '가격 정보 없음',
                                                    'link': product_link
                                                })
                                        except Exception as e:
                                            self.logger.warning(f"메디컴몰 상세 페이지 접속 실패: {e}")
                                            results.append({
                                                'name': name,
                                                'price': 0,
                                                'site': '메디컴몰',
                                                'note': '가격 정보 없음',
                                                'link': product_link
                                            })
                                    else:
                                        results.append({
                                            'name': name,
                                            'price': 0,
                                            'site': '메디컴몰',
                                            'note': '가격 정보 없음',
                                            'link': product_link
                                        })
                    except Exception as e:
                        self.logger.warning(f"메디컴몰 상품 {i+1} 파싱 실패: {e}")
                        continue
            
            # 결과가 없으면 대체 검색 시도
            if not results:
                self.logger.info("메디컴몰 대체 검색 시도")
                return self._search_medicommall_alternative(material_name)
                        
        except Exception as e:
            self.logger.error(f"메디컴몰 고속 검색 실패: {e}")
            # 대체 검색 시도
            return self._search_medicommall_alternative(material_name)
        
        self.logger.info(f"메디컴몰 고속 검색 완료: {len(results)}개 결과")
        return results
    
    def _extract_medicommall_detail_price(self, product_url):
        """메디컴몰 상품 상세 페이지에서 가격 추출 (강화)"""
        try:
            self.logger.info(f"메디컴몰 상세 페이지 가격 추출: {product_url}")
            
            # 상품 상세 페이지 접속
            self.driver.get(product_url)
            time.sleep(1.0)  # 1.5초에서 1.0초로 단축 (속도 향상)
            
            # 페이지 소스 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 가격 정보 추출 (다양한 방법 시도)
            price = None
            
            # 1. hidden input에서 가격 추출
            price_inputs = [
                'input[name="set_goods_price"]',
                'input[name="setGoodsPrice"]',
                'input[name="goods_price"]',
                'input[name="price"]',
                'input[name="set_goods_price[]"]'
            ]
            
            for selector in price_inputs:
                price_elem = soup.select_one(selector)
                if price_elem and 'value' in price_elem.attrs:
                    price_text = price_elem['value']
                    if price_text and price_text.replace('.', '').isdigit():
                        price = float(price_text)
                        self.logger.info(f"메디컴몰 hidden input에서 가격 추출: {price}")
                        break
            
            # 2. JavaScript 변수에서 가격 추출
            if not price:
                script_tags = soup.find_all('script')
                for script in script_tags:
                    if script.string and 'setGoodsPrice' in script.string:
                        import re
                        match = re.search(r"'setGoodsPrice'\s*:\s*'([0-9.]+)'", script.string)
                        if match:
                            price = float(match.group(1))
                            self.logger.info(f"메디컴몰 JavaScript에서 가격 추출: {price}")
                            break
            
                                    # 3. 가격 표시 요소에서 추출 (정확한 CSS 선택자 사용)
                        if not price:
                            # 1. 제공된 정확한 CSS 선택자 사용
                            exact_selectors = [
                                'div.price.gd-default span strong',
                                'div.price span strong',
                                '.price.gd-default strong',
                                '.price strong',
                                'div.price strong',
                                '.price .cost strong',
                                '.goods_price',
                                '[class*="price"] strong',
                                '.cost strong',
                                'div.price span.cost strong',
                                'div.price span strong',
                                '.price span strong',
                                'span.cost strong',
                                '[class*="cost"] strong'
                            ]
                            
                            for selector in exact_selectors:
                                try:
                                    price_elem = soup.select_one(selector)
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        if price_text and any(char.isdigit() for char in price_text):
                                            extracted_price = self._extract_price(price_text)
                                            if extracted_price and extracted_price > 0:
                                                price = extracted_price
                                                self.logger.info(f"메디컴몰 상세페이지 정확한 가격 요소에서 추출 ({selector}): {price}")
                                                break
                                except Exception as e:
                                    self.logger.warning(f"메디컴몰 상세페이지 가격 선택자 {selector} 처리 실패: {e}")
                                    continue
                            
                            # 2. fallback: 모든 strong 태그에서 "원"이 포함된 것 찾기
                            if not price:
                                strongs = soup.find_all('strong')
                                for strong in strongs:
                                    strong_text = strong.get_text(strip=True)
                                    if '원' in strong_text and any(char.isdigit() for char in strong_text):
                                        extracted_price = self._extract_price(strong_text)
                                        if extracted_price and extracted_price > 0:
                                            price = extracted_price
                                            self.logger.info(f"메디컴몰 상세페이지 fallback 가격 추출 성공 (strong with 원): {price}")
                                            break
            
            return price if price and price > 0 else None
            
        except Exception as e:
            self.logger.error(f"메디컴몰 상세 페이지 가격 추출 실패: {e}")
            return None
    
    def _search_medicommall_alternative(self, material_name):
        """메디컴몰 대체 검색 방법"""
        results = []
        try:
            self.logger.info(f"메디컴몰 대체 검색 시작: {material_name}")
            
            # 직접 검색 URL 시도
            from urllib.parse import quote
            search_url = f"https://www.medicommall.co.kr/search/search.php?search_word={quote(material_name)}"
            self.driver.get(search_url)
            time.sleep(3)
            
            # 모달 창 처리
            self._handle_popups_and_modals()
            
            # 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # "상품이 존재하지 않습니다" 메시지 확인
            no_data_elem = soup.select_one('.no-data')
            if no_data_elem and "상품이 존재하지 않습니다" in no_data_elem.get_text():
                self.logger.info(f"메디컴몰 대체 검색 '{material_name}' 결과 없음")
                return [{
                    'name': f'"{material_name}" 검색 결과 없음',
                    'price': 0,
                    'site': '메디컴몰',
                    'note': '검색 결과가 없습니다.'
                }]
            
            # 상품 목록 찾기
            products = soup.select('.item, .product, [class*="item"], [class*="product"]')
            
            if products:
                for i, product in enumerate(products[:10]):
                    try:
                        name_elem = product.select_one('[class*="name"], [class*="title"], h3, h4, a')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                # 잘못된 상품명 필터링
                                invalid_names = [
                                    '더보기', '상세보기', '구매하기', '장바구니 담기', '바로가기',
                                    '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                    '문의 제목', '문의 내용', '첨부파일', '닫기', '확인',
                                    '취소', '이전', '다음', '처음', '마지막', '페이지',
                                    '개', '원', '수량', '가격', '상품', '제품', '품목'
                                ]
                                
                                is_invalid = False
                                for invalid in invalid_names:
                                    if invalid in name or name == invalid:
                                        is_invalid = True
                                        break
                                
                                # 숫자만으로 구성된 이름도 제외
                                if name.isdigit() or name.replace(',', '').replace('.', '').isdigit():
                                    is_invalid = True
                                
                                if not is_invalid:
                                    price = 0
                                    price_elem = product.select_one('[class*="price"], [class*="cost"]')
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        price = self._extract_price(price_text)
                                    
                                    if price > 0:
                                        results.append({
                                            'name': name,
                                            'price': price,
                                            'site': '메디컴몰'
                                        })
                                        self.logger.info(f"메디컴몰 대체 상품 {i+1}: {name} - {price:,}원")
                    except:
                        continue
            
            # 결과가 없으면 "검색 결과 없음" 반환
            if not results:
                return [{
                    'name': f'"{material_name}" 검색 결과 없음',
                    'price': 0,
                    'site': '메디컴몰',
                    'note': '검색 결과가 없습니다.'
                }]
                        
        except Exception as e:
            self.logger.error(f"메디컴몰 대체 검색 실패: {e}")
        
        return results
    
    def _extract_bluepharm_detail_price(self, product_url):
        """블루팜코리아 상세페이지 가격 추출 (타임아웃 최적화)"""
        try:
            # 상세페이지 진입 전 팝업/모달 닫기
            try:
                self.driver.execute_script("""
                    document.querySelectorAll('[class*="modal"], [class*="popup"], [class*="overlay"], [class*="layer"]').forEach(function(el) {
                        el.style.display = 'none';
                        el.style.visibility = 'hidden';
                    });
                    document.body.style.overflow = 'auto';
                """)
            except:
                pass
            
            # 타임아웃 짧게 설정
            try:
                self.driver.set_page_load_timeout(12)
            except:
                pass
            
            self.driver.get(product_url)
            
            # 가격 요소만 빠르게 대기
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.common.by import By
            
            price_elem = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div[class*="price"], .price, strong'))
            )
            price_text = price_elem.text.strip()
            price = self._extract_price(price_text)
            
            if price:
                self.logger.info(f"블루팜코리아 상세페이지 가격 추출 성공: {price}")
                return price
            else:
                self.logger.warning("블루팜코리아 상세페이지 가격 추출 실패: 가격 없음")
                return None
                
        except Exception as e:
            self.logger.warning(f"블루팜코리아 상세페이지 가격 추출 실패: {e}")
            return None

    def _search_bluepharm_fast(self, material_name):
        """블루팜코리아 초고속 검색 (극한 속도 최적화)"""
        import time
        start_time = time.time()
        results = []
        
        try:
            self.logger.info(f"블루팜코리아 초고속 검색 시작: {material_name}")
            
            # 1. 직접 검색 URL 사용 (가장 빠른 방법)
            from urllib.parse import quote
            search_url = f"https://bluepharmkorea.co.kr/search?keyword={quote(material_name)}"
            self.driver.get(search_url)
            time.sleep(0.5)  # 0.8초에서 0.5초로 단축
            
            # 로그인 필요 여부 확인
            current_url = self.driver.current_url
            if 'login' in current_url or 'member.login' in current_url:
                self.logger.info("블루팜코리아 로그인이 필요합니다")
                results.append({
                    'name': f'{material_name} (검색 결과)',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': '로그인 필요 - 검색 불가',
                    'link': 'https://bluepharmkorea.co.kr/?pn=member.login.form'
                })
                return results
            
            # 2. 빠른 알림창 처리 (JavaScript로 처리)
            try:
                self.driver.execute_script("window.onbeforeunload = null;")
                alert = self.driver.switch_to.alert
                alert.accept()
                time.sleep(0.05)  # 0.1초에서 0.05초로 단축
            except:
                pass
            
            # 3. 빠른 모달 창 처리 (JavaScript로 한 번에 처리)
            try:
                self.driver.execute_script("""
                    // 모든 모달과 팝업 닫기 (더 빠른 방법)
                    document.querySelectorAll('[class*="modal"], [class*="popup"], [class*="overlay"], [class*="layer"]').forEach(function(el) {
                        el.style.display = 'none';
                        el.style.visibility = 'hidden';
                    });
                    // body 스크롤 활성화
                    document.body.style.overflow = 'auto';
                """)
                time.sleep(0.05)  # 0.1초에서 0.05초로 단축
            except:
                pass
            
            # 4. 검색 결과 파싱 (초고속, 선택적 디버그)
            page_source = self.driver.page_source
            
            # 로그인 필요 여부 페이지 소스에서 확인
            if '로그인이 필요한 서비스' in page_source or 'alert' in page_source:
                self.logger.info("블루팜코리아 로그인이 필요합니다 (페이지 소스 확인)")
                results.append({
                    'name': f'{material_name} (검색 결과)',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': '로그인 필요 - 검색 불가',
                    'link': 'https://bluepharmkorea.co.kr/?pn=member.login.form'
                })
                return results
            
            # 디버그 파일 저장은 개발 모드에서만 (속도 향상을 위해)
            if os.environ.get('DEBUG_MODE') == '1':
                with open("bluepharm_search_debug.html", "w", encoding="utf-8") as f:
                    f.write(page_source)
                self.logger.info("블루팜코리아 검색 결과 HTML 저장: bluepharm_search_debug.html")
            
            # 5. 상품 목록 찾기 (초고속, 상위 1개만)
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # 가장 빠른 선택자만 사용
            products = soup.select('.item, .product, .goods')
            
            if products:
                self.logger.info(f"블루팜코리아 상품 컨테이너 찾음: {len(products)}개")
            
            if products:
                # 상위 1개만 처리 (타임아웃 방지)
                for i, product in enumerate(products[:1]):
                    try:
                        # 상품명 추출 (더 빠른 방법)
                        name_elem = None
                        name_selectors = [
                            '.name', '.title', 'h3', 'h4', 'a', 'strong', 
                            '[class*="name"]', '[class*="title"]'
                        ]
                        
                        for name_selector in name_selectors:
                            name_elem = product.select_one(name_selector)
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    break
                        
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                # 빠른 잘못된 상품명 필터링 (목록 단축)
                                invalid_names = [
                                    '더보기', '상세보기', '구매하기', '장바구니 담기',
                                    '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                    '닫기', '확인', '취소', '이전', '다음', '처음', '마지막',
                                    '개', '원', '수량', '가격', '상품', '제품', '품목'
                                ]
                                
                                is_invalid = any(invalid in name or name == invalid for invalid in invalid_names)
                                
                                # 숫자만으로 구성된 이름도 제외
                                if not is_invalid and not (name.isdigit() or name.replace(',', '').replace('.', '').isdigit()):
                                    # 상품 ID에서 상품코드 추출 (가장 정확하고 빠름)
                                    link = ""
                                    try:
                                        # 상품 요소의 ID에서 상품코드 추출 (#item_4149706424 형태)
                                        if product.get('id') and product.get('id').startswith('item_'):
                                            product_code = product.get('id').replace('item_', '')
                                            if product_code.isdigit():
                                                link = f"https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode={product_code}&utm_content=search_result"
                                        # ID가 없으면 href에서 추출
                                        elif not link:
                                            link_elem = product.select_one('a[href*="pcode="]')
                                            if link_elem and 'href' in link_elem.attrs:
                                                href = link_elem['href']
                                                if 'pcode=' in href:
                                                    pcode_start = href.find('pcode=') + 6
                                                    pcode_end = href.find('&', pcode_start)
                                                    if pcode_end == -1:
                                                        pcode_end = len(href)
                                                    product_code = href[pcode_start:pcode_end]
                                                    if product_code.isdigit():
                                                        link = f"https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode={product_code}&utm_content=search_result"
                                    except:
                                        pass  # 링크 추출 실패 시 무시
                                    
                                    # 상세페이지에서 가격 추출 시도
                                    price = None
                                    if link:
                                        try:
                                            price = self._extract_bluepharm_detail_price(link)
                                        except Exception as e:
                                            self.logger.warning(f"블루팜코리아 상세페이지 가격 추출 실패: {e}")
                                    
                                    results.append({
                                        'name': name,
                                        'price': price if price else 0,
                                        'site': '블루팜코리아',
                                        'note': '상세페이지 가격 추출' if price else '로그인 필요 (상품명만 표시)',
                                        'link': link
                                    })
                                    self.logger.info(f"블루팜코리아 상품 {i+1}: {name} - 가격: {price if price else '로그인 필요'}")
                    except Exception as e:
                        self.logger.warning(f"블루팜코리아 상품 {i+1} 파싱 실패: {e}")
                        continue
            
            # 6. 결과가 없으면 빠른 대체 방법 시도 (단순화)
            if not results:
                self.logger.info("블루팜코리아 빠른 대체 검색 시도")
                # 직접 상품명 요소 찾기 (상위 1개만)
                name_elements = soup.select('[class*="name"], [class*="title"], h3, h4')
                for i, name_elem in enumerate(name_elements[:1]):  # 상위 1개만
                    try:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            # 상품 ID에서 상품코드 추출 (가장 정확하고 빠름)
                            link = ""
                            try:
                                # 상품 요소의 ID에서 상품코드 추출 (#item_4149706424 형태)
                                parent_product = name_elem.find_parent('[id^="item_"]')
                                if parent_product and parent_product.get('id'):
                                    product_code = parent_product.get('id').replace('item_', '')
                                    if product_code.isdigit():
                                        link = f"https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode={product_code}&utm_content=search_result"
                                # ID가 없으면 href에서 추출
                                elif not link:
                                    link_elem = name_elem.find_parent('a', href=lambda x: x and 'pcode=' in x)
                                    if link_elem and 'href' in link_elem.attrs:
                                        href = link_elem['href']
                                        if 'pcode=' in href:
                                            pcode_start = href.find('pcode=') + 6
                                            pcode_end = href.find('&', pcode_start)
                                            if pcode_end == -1:
                                                pcode_end = len(href)
                                            product_code = href[pcode_start:pcode_end]
                                            if product_code.isdigit():
                                                link = f"https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode={product_code}&utm_content=search_result"
                            except:
                                pass  # 링크 추출 실패 시 무시
                            
                            # 상세페이지에서 가격 추출 시도
                            price = None
                            if link:
                                try:
                                    price = self._extract_bluepharm_detail_price(link)
                                except Exception as e:
                                    self.logger.warning(f"블루팜코리아 상세페이지 가격 추출 실패: {e}")
                            
                            results.append({
                                'name': name,
                                'price': price if price else 0,
                                'site': '블루팜코리아',
                                'note': '상세페이지 가격 추출' if price else '빠른 검색 결과',
                                'link': link
                            })
                            self.logger.info(f"블루팜코리아 빠른 상품 {i+1}: {name} - 가격: {price if price else '가격 없음'}")
                    except:
                        continue
            
            # 7. 최종적으로 결과가 없으면 기본 메시지 반환
            if not results:
                self.logger.warning("블루팜코리아: 검색 결과가 없습니다.")
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': '블루팜코리아는 로그인이 필요한 서비스입니다.'
                })
                        
        except Exception as e:
            self.logger.error(f"블루팜코리아 초고속 검색 실패: {e}")
            results.append({
                'name': '검색 중 오류가 발생했습니다',
                'price': 0,
                'site': '블루팜코리아',
                'note': f'오류: {str(e)}'
            })
        
        search_time = time.time() - start_time
        self.logger.info(f"블루팜코리아 초고속 검색 완료: {len(results)}개 결과, {search_time:.2f}초")
        return results

    def _search_bluepharm_public_improved(self, material_name):
        """블루팜코리아 공개 정보 검색 (개선된 버전)"""
        results = []
        try:
            self.logger.info(f"블루팜코리아 공개 정보 검색 시도: {material_name}")
            
            # 1. 직접 검색 URL 시도 (더 많은 URL 패턴)
            search_urls = [
                f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={material_name}",
                f"https://bluepharmkorea.co.kr/search?keyword={material_name}",
                f"https://bluepharmkorea.co.kr/product/search?keyword={material_name}",
                f"https://bluepharmkorea.co.kr/?search={material_name}",
                f"https://bluepharmkorea.co.kr/product/list?keyword={material_name}",
                f"https://bluepharmkorea.co.kr/goods/list?keyword={material_name}"
            ]
            
            for search_url in search_urls:
                try:
                    self.driver.get(search_url)
                    time.sleep(2)
                    
                    # 알림창 처리 (빠른 처리)
                    try:
                        alert = self.driver.switch_to.alert
                        alert.accept()
                        time.sleep(0.5)
                    except:
                        pass
                    
                    # 페이지 소스에서 상품 정보 추출
                    soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                    
                    # 상품 목록 찾기 (더 많은 선택자)
                    product_selectors = [
                        ".item", ".product", ".goods", ".item-list li",
                        "div[class*='item']", "div[class*='product']", "div[class*='goods']",
                        ".product-list .item", ".search-result .item",
                        "li[class*='item']", "li[class*='product']", "li[class*='goods']",
                        ".list-item", ".product-item", ".goods-item"
                    ]
                    
                    products = []
                    for selector in product_selectors:
                        products = soup.select(selector)
                        if products:
                            break
                    
                    if products:
                        for i, product in enumerate(products[:10], 1):
                            try:
                                # 상품명 추출 (더 많은 선택자)
                                name_selectors = [
                                    ".item-name", ".product-name", ".goods-name", ".name",
                                    "h3", "h4", "a[href*='product']", ".title", ".product-title",
                                    "a", "span[class*='name']", "div[class*='name']",
                                    "strong", "b", "em"
                                ]
                                
                                name = ""
                                for selector in name_selectors:
                                    name_elem = product.select_one(selector)
                                    if name_elem:
                                        name = name_elem.get_text(strip=True)
                                        if name and len(name) > 2:
                                            break
                                
                                if name and len(name) > 2:
                                    # 실제 상품명인지 확인 (폼 필드명 제외)
                                    invalid_names = ['문의 제목', '문의 내용', '첨부파일', '바로가기', 
                                                   '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                                   '더보기', '상세보기', '구매하기', '장바구니 담기']
                                    if name not in invalid_names and not any(invalid in name for invalid in invalid_names):
                                        # 상품 ID에서 상품코드 추출 (가장 정확하고 빠름)
                                        link = ""
                                        try:
                                            # 상품 요소의 ID에서 상품코드 추출 (#item_4149706424 형태)
                                            if product.get('id') and product.get('id').startswith('item_'):
                                                product_code = product.get('id').replace('item_', '')
                                                if product_code.isdigit():
                                                    link = f"https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode={product_code}&utm_content=search_result"
                                            # ID가 없으면 href에서 추출
                                            elif not link:
                                                link_elem = product.select_one('a[href*="pcode="]')
                                                if link_elem and 'href' in link_elem.attrs:
                                                    href = link_elem['href']
                                                    if 'pcode=' in href:
                                                        pcode_start = href.find('pcode=') + 6
                                                        pcode_end = href.find('&', pcode_start)
                                                        if pcode_end == -1:
                                                            pcode_end = len(href)
                                                        product_code = href[pcode_start:pcode_end]
                                                        if product_code.isdigit():
                                                            link = f"https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode={product_code}&utm_content=search_result"
                                        except:
                                            pass  # 링크 추출 실패 시 무시
                                        
                                        # 가격은 로그인 필요로 표시
                                        results.append({
                                            'name': name,
                                            'price': 0,
                                            'site': '블루팜코리아',
                                            'note': '로그인 필요 (상품명만 표시)',
                                            'link': link
                                        })
                                        self.logger.info(f"블루팜코리아 상품 {i}: {name} - 로그인 필요")
                                    
                            except Exception as e:
                                self.logger.warning(f"블루팜코리아 상품 {i} 파싱 실패: {e}")
                                continue
                        
                        if results:
                            self.logger.info(f"블루팜코리아 공개 검색 성공: {len(results)}개 결과")
                            break
                            
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 URL {search_url} 접근 실패: {e}")
                    continue
            
            # 2. 메인 페이지에서 카테고리별 상품 정보 수집 (개선)
            if not results:
                self.logger.info("메인 페이지에서 카테고리별 상품 정보 수집 시도")
                try:
                    self.driver.get("https://bluepharmkorea.co.kr/")
                    time.sleep(2)
                    
                    # 알림창 처리
                    try:
                        alert = self.driver.switch_to.alert
                        alert.accept()
                        time.sleep(0.5)
                    except:
                        pass
                    
                    # 카테고리 링크 찾기 (더 많은 선택자)
                    category_selectors = [
                        "a[href*='product']", "a[href*='category']", "a[href*='goods']",
                        "a[href*='list']", "a[href*='item']", "a[href*='shop']",
                        ".category a", ".menu a", ".nav a", "nav a"
                    ]
                    
                    category_links = []
                    for selector in category_selectors:
                        try:
                            links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                            for link in links:
                                href = link.get_attribute('href')
                                if href and ('product' in href or 'category' in href or 'goods' in href):
                                    category_links.append(href)
                        except:
                            continue
                    
                    # 중복 제거
                    category_links = list(set(category_links))
                    
                    for category_url in category_links[:5]:  # 처음 5개 카테고리만 시도
                        try:
                            self.driver.get(category_url)
                            time.sleep(1)
                            
                            # 알림창 처리
                            try:
                                alert = self.driver.switch_to.alert
                                alert.accept()
                                time.sleep(0.5)
                            except:
                                pass
                            
                            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                            products = soup.select('.item, .product, [class*="item"], [class*="product"]')
                            
                            for product in products[:5]:  # 각 카테고리에서 5개만
                                try:
                                    name_elem = product.select_one('.name, .title, h3, h4, a, strong, b')
                                    if name_elem:
                                        name = name_elem.get_text(strip=True)
                                        if name and len(name) > 2 and material_name.lower() in name.lower():
                                            # 실제 상품명인지 확인
                                            invalid_names = ['문의 제목', '문의 내용', '첨부파일', '바로가기', 
                                                           '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                                           '더보기', '상세보기', '구매하기', '장바구니 담기']
                                            if name not in invalid_names and not any(invalid in name for invalid in invalid_names):
                                                results.append({
                                                    'name': name,
                                                    'price': 0,
                                                    'site': '블루팜코리아',
                                                    'note': '카테고리 검색 결과 (로그인 필요)'
                                                })
                                                if len(results) >= 10:
                                                    break
                                except:
                                    continue
                            
                            if len(results) >= 10:
                                break
                                    
                        except Exception as e:
                            self.logger.warning(f"카테고리 {category_url} 접근 실패: {e}")
                            continue
                            
                except Exception as e:
                    self.logger.error(f"카테고리별 상품 정보 수집 실패: {e}")
            
            # 3. 검색 결과가 없으면 기본 메시지 반환
            if not results:
                self.logger.warning("블루팜코리아: 접근 가능한 상품 정보가 없습니다.")
                results.append({
                    'name': '로그인이 필요한 서비스',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': '블루팜코리아는 로그인이 필요한 서비스입니다.'
                })
                
        except Exception as e:
            self.logger.error(f"블루팜코리아 공개 정보 검색 실패: {e}")
        
        return results
    
    def search_denall(self, keyword):
        """덴올 쇼핑몰 검색"""
        try:
            self.logger.info(f"덴올 검색 시작: {keyword}")
            
            # 덴올은 실제로 mall.denall.com에서 작동하며, 검색 API를 사용
            search_url = "https://mall.denall.com/search/auto.do"
            params = {
                'method': 'searchPrd',
                'search_word': keyword,
                'denallMemChk': 'true'  # 로그인 상태 체크
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Referer': 'https://mall.denall.com/',
                'X-Requested-With': 'XMLHttpRequest',
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
            }
            
            # JSESSIONID 쿠키가 설정되어 있으면 추가
            if hasattr(self, 'denall_jsessionid') and self.denall_jsessionid:
                self.session.cookies.set('JSESSIONID', self.denall_jsessionid, domain='mall.denall.com')
                self.logger.info("덴올 JSESSIONID 쿠키 적용됨")
            
            response = self.session.post(search_url, data=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    self.logger.info(f"덴올 검색 응답: {len(data.get('searchList', []))}개 상품 발견")
                    
                    products = []
                    for item in data.get('searchList', []):
                        product = {
                            'site': '덴올',
                            'name': item.get('productNm', ''),
                            'price': item.get('salePrice', ''),
                            'image': f"https://mall.denall.com/upload/{item.get('imageUrl', '')}" if item.get('imageUrl') else '',
                            'url': f"https://mall.denall.com/prd/prd.do?method=prdContent&category_cd={item.get('categoryCd', '')}&product_cd={item.get('productCd', '')}&subPjtType={item.get('subPjtType', 'DEN')}",
                            'keyword': keyword
                        }
                        products.append(product)
                    
                    return products
                    
                except json.JSONDecodeError as e:
                    self.logger.error(f"덴올 JSON 파싱 오류: {e}")
                    # JSON 파싱 실패 시 대체 방법: 전체 검색 결과 페이지 사용
                    return self._search_denall_fallback(keyword)
            else:
                self.logger.warning(f"덴올 검색 실패 (상태 코드: {response.status_code})")
                return self._search_denall_fallback(keyword)
                
        except Exception as e:
            self.logger.error(f"덴올 검색 중 오류: {e}")
            return self._search_denall_fallback(keyword)
    
    def _search_denall_fallback(self, keyword):
        """덴올 검색 대체 방법 - 전체 검색 결과 페이지 사용"""
        try:
            self.logger.info(f"덴올 대체 검색 방법 사용: {keyword}")
            
            search_url = "https://mall.denall.com/search/search.do"
            data = {
                'method': 'searchTotResult',
                'search_word': keyword,
                'search_type': 'all'
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Referer': 'https://mall.denall.com/',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            # JSESSIONID 쿠키가 설정되어 있으면 추가
            if hasattr(self, 'denall_jsessionid') and self.denall_jsessionid:
                self.session.cookies.set('JSESSIONID', self.denall_jsessionid, domain='mall.denall.com')
            
            response = self.session.post(search_url, data=data, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 상품 목록 찾기 (여러 가능한 선택자 시도)
                product_selectors = [
                    '.prd_list li',
                    '.product_list li', 
                    '.item_list li',
                    '.goods_list li',
                    'table tr[onclick*="prdContent"]',
                    'a[href*="prdContent"]'
                ]
                
                products = []
                for selector in product_selectors:
                    items = soup.select(selector)
                    if items:
                        self.logger.info(f"덴올 상품 발견 ({selector}): {len(items)}개")
                        
                        for item in items[:10]:  # 최대 10개만
                            try:
                                # 상품명 추출
                                name_elem = item.select_one('.prd_name, .product_name, .item_name, .goods_name, a')
                                name = name_elem.get_text(strip=True) if name_elem else ''
                                
                                # 가격 추출
                                price_elem = item.select_one('.price, .sale_price, .cost')
                                price = price_elem.get_text(strip=True) if price_elem else ''
                                
                                # 이미지 추출
                                img_elem = item.select_one('img')
                                image = ''
                                if img_elem and img_elem.get('src'):
                                    src = img_elem.get('src')
                                    if src.startswith('/'):
                                        image = f"https://mall.denall.com{src}"
                                    else:
                                        image = src
                                
                                # URL 추출
                                url_elem = item.select_one('a[href*="prdContent"]')
                                url = ''
                                if url_elem and url_elem.get('href'):
                                    href = url_elem.get('href')
                                    if href.startswith('/'):
                                        url = f"https://mall.denall.com{href}"
                                    else:
                                        url = href
                                
                                if name and url:
                                    product = {
                                        'site': '덴올',
                                        'name': name,
                                        'price': price,
                                        'image': image,
                                        'url': url,
                                        'keyword': keyword
                                    }
                                    products.append(product)
                                    
                            except Exception as e:
                                self.logger.debug(f"덴올 상품 파싱 오류: {e}")
                                continue
                        
                        if products:
                            break
                
                self.logger.info(f"덴올 대체 검색 완료: {len(products)}개 상품")
                return products
            else:
                self.logger.warning(f"덴올 대체 검색 실패 (상태 코드: {response.status_code})")
                return []
                
        except Exception as e:
            self.logger.error(f"덴올 대체 검색 중 오류: {e}")
            return []
    
    # ===== 덴올과 블루팜코리아 개선된 검색 메서드 =====
    
    def _search_denall_improved(self, material_name):
        """덴올 개선된 검색 (문제 해결 버전)"""
        results = []
        try:
            self.logger.info(f"덴올 개선된 검색 시작: {material_name}")
            
            # 1. 덴올 쇼핑몰 직접 접근
            self.driver.get("https://mall.denall.com")
            time.sleep(5)
            
            # 2. 실제 로그인 시도 (쿠키 대신)
            if hasattr(self, 'denall_username') and hasattr(self, 'denall_password'):
                self.logger.info("덴올 실제 로그인 시도")
                if self._login_denall(self.denall_username, self.denall_password):
                    self.logger.info("덴올 로그인 성공")
                    # 로그인 성공 후 쇼핑몰로 이동하여 세션 확인
                    time.sleep(3)
                    self.driver.get("https://mall.denall.com")
                    time.sleep(5)
                    
                    # 알림창 처리
                    alert_text = self._handle_alerts()
                    if alert_text and "로그인" in alert_text:
                        self.logger.warning("덴올: 쇼핑몰에서 로그인 상태 확인 실패")
                    else:
                        self.logger.info("덴올: 쇼핑몰에서 로그인 상태 확인 성공")
                        
                        # 쇼핑몰 세션 쿠키를 메인 도메인에도 복사
                        try:
                            cookies = self.driver.get_cookies()
                            for cookie in cookies:
                                if cookie['domain'] in ['mall.denall.com', '.denall.com']:
                                    # 메인 도메인에도 동일한 쿠키 설정
                                    try:
                                        self.driver.add_cookie({
                                            'name': cookie['name'],
                                            'value': cookie['value'],
                                            'domain': '.denall.com',
                                            'path': '/'
                                        })
                                    except:
                                        pass
                            self.logger.info("덴올: 쇼핑몰 세션 쿠키를 메인 도메인에 복사 완료")
                        except Exception as e:
                            self.logger.warning(f"덴올: 쿠키 복사 실패: {e}")
                else:
                    self.logger.warning("덴올 로그인 실패")
            else:
                # 3. 쿠키 설정 (로그인 상태 유지) - 개선된 버전
                cookies = self._load_cookies()
                if cookies and 'denall_jsessionid' in cookies:
                    self.driver.delete_all_cookies()
                    
                    # 메인 도메인에 access_token 설정
                    self.driver.add_cookie({
                        'name': 'access_token',
                        'value': cookies['denall_jsessionid'],
                        'domain': 'denall.com',
                        'path': '/'
                    })
                    
                    # 쇼핑몰 도메인에 JSESSIONID 설정
                    self.driver.add_cookie({
                        'name': 'JSESSIONID',
                        'value': cookies['denall_jsessionid'],
                        'domain': 'mall.denall.com',
                        'path': '/'
                    })
                    
                    # lang 쿠키도 설정
                    self.driver.add_cookie({
                        'name': 'lang',
                        'value': 'ko_KR',
                        'domain': 'mall.denall.com',
                        'path': '/'
                    })
                    
                    self.driver.refresh()
                    time.sleep(5)
                    self.logger.info("덴올 쿠키 설정 완료")
            
            # 4. 알림창 처리 및 로그인 상태 확인
            alert_text = self._handle_alerts()
            if alert_text and ("로그인" in alert_text or "권한" in alert_text):
                self.logger.warning("덴올: 로그인이 필요하거나 권한이 없습니다.")
                # 로그인 재시도
                if hasattr(self, 'denall_username') and hasattr(self, 'denall_password'):
                    self.logger.info("덴올: 로그인 재시도")
                    if self._login_denall(self.denall_username, self.denall_password):
                        self.logger.info("덴올 재로그인 성공")
                        time.sleep(3)
                        # 쇼핑몰로 다시 이동
                        self.driver.get("https://mall.denall.com")
                        time.sleep(5)
                    else:
                        self.logger.warning("덴올 재로그인 실패")
                        return self._search_denall_public(material_name)
                else:
                    return self._search_denall_public(material_name)
            
            # 4. 검색 실행 (여러 방법 시도)
            search_success = False
            
            # 방법 1: 검색창 직접 사용 (정확한 선택자 + 알림창 처리)
            try:
                # 먼저 알림창 처리
                alert_text = self._handle_alerts()
                if alert_text and "로그인" in alert_text:
                    self.logger.warning("덴올: 검색 전 알림창에서 로그인 필요 메시지 발견")
                    # 로그인 상태 재확인
                    if hasattr(self, 'denall_username') and hasattr(self, 'denall_password'):
                        self.logger.info("덴올: 로그인 재시도")
                        if self._login_denall(self.denall_username, self.denall_password):
                            self.logger.info("덴올 재로그인 성공")
                            time.sleep(3)
                        else:
                            self.logger.warning("덴올 재로그인 실패")
                
                search_selectors = [
                    "#search_word",  # 덴올 정확한 선택자
                    "input[name='search_word']",
                    "input[name='keyword']",
                    "input[name='q']",
                    "input[placeholder*='검색']",
                    "input[placeholder*='Search']",
                    "input[type='text']",
                    "#search",
                    "#keyword"
                ]
                
                search_box = None
                for selector in search_selectors:
                    try:
                        search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if search_box.is_displayed() and search_box.is_enabled():
                            self.logger.info(f"덴올 검색창 발견: {selector}")
                            break
                    except:
                        continue
                
                if search_box:
                    # 검색 전 알림창 한 번 더 처리
                    self._handle_alerts()
                    
                    search_box.clear()
                    search_box.send_keys(material_name)
                    from selenium.webdriver.common.keys import Keys
                    search_box.send_keys(Keys.RETURN)
                    time.sleep(3)
                    
                    # 검색 후 알림창 처리
                    alert_text = self._handle_alerts()
                    if alert_text and "로그인" in alert_text:
                        self.logger.warning("덴올: 검색 후 로그인 필요 알림창")
                        search_success = False
                    else:
                        search_success = True
                        self.logger.info("덴올 검색창 사용 성공")
            except Exception as e:
                self.logger.warning(f"덴올 검색창 사용 실패: {e}")
            
            # 방법 2: 검색 버튼 클릭 (개선된 선택자)
            # 방법 2: 검색 버튼 클릭 (정확한 선택자 + 알림창 처리)
            if not search_success:
                try:
                    # 검색창 다시 찾기
                    search_box = None
                    for selector in search_selectors:
                        try:
                            search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if search_box.is_displayed() and search_box.is_enabled():
                                break
                        except:
                            continue
                    
                    if search_box:
                        # 검색 전 알림창 처리
                        self._handle_alerts()
                        
                        # 검색 버튼 찾기 (정확한 선택자)
                        search_btn_selectors = [
                            "#header_search_btn",  # 덴올 정확한 선택자
                            "a[onclick*='search']", "button[onclick*='search']",
                            "input[type='submit']", "button[type='submit']",
                            "img[src*='search']", "img[alt*='검색']",
                            "button:contains('검색')", "input[value*='검색']",
                            ".btn_search", "#btn_search", ".search_btn",
                            "a[href*='search']", "button[class*='search']"
                        ]
                        
                        search_btn = None
                        for btn_selector in search_btn_selectors:
                            try:
                                search_btn = self.driver.find_element(By.CSS_SELECTOR, btn_selector)
                                if search_btn.is_displayed() and search_btn.is_enabled():
                                    self.logger.info(f"덴올 검색 버튼 발견: {btn_selector}")
                                    break
                            except:
                                continue
                        
                        if search_btn:
                            search_box.clear()
                            search_box.send_keys(material_name)
                            search_btn.click()
                            time.sleep(3)
                            
                            # 검색 후 알림창 처리
                            alert_text = self._handle_alerts()
                            if alert_text and "로그인" in alert_text:
                                self.logger.warning("덴올: 검색 버튼 클릭 후 로그인 필요 알림창")
                                search_success = False
                            else:
                                search_success = True
                                self.logger.info("덴올 검색 버튼 클릭 성공")
                        else:
                            # 버튼이 없으면 Enter 키만 사용
                            search_box.clear()
                            search_box.send_keys(material_name)
                            search_box.send_keys(Keys.RETURN)
                            time.sleep(3)
                            
                            # Enter 키 검색 후 알림창 처리
                            alert_text = self._handle_alerts()
                            if alert_text and "로그인" in alert_text:
                                self.logger.warning("덴올: Enter 키 검색 후 로그인 필요 알림창")
                                search_success = False
                            else:
                                search_success = True
                                self.logger.info("덴올 Enter 키 검색 성공")
                except Exception as e:
                    self.logger.warning(f"덴올 검색 버튼 클릭 실패: {e}")
            
            # 방법 3: 직접 URL 접근 (개선된 URL)
            if not search_success:
                try:
                    from urllib.parse import quote
                    search_url = f"https://mall.denall.com/product/productList.do?method=productList&search_word={quote(material_name)}"
                    self.driver.get(search_url)
                    time.sleep(5)
                    search_success = True
                    self.logger.info("덴올 직접 URL 접근 성공")
                except Exception as e:
                    self.logger.warning(f"덴올 직접 URL 접근 실패: {e}")
            
            # 방법 4: JavaScript 실행으로 검색
            if not search_success:
                try:
                    # JavaScript로 검색 실행
                    js_script = f"""
                    var searchInput = document.querySelector('input[name="search_word"], input[name="keyword"], input[type="text"]');
                    if (searchInput) {{
                        searchInput.value = '{material_name}';
                        searchInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        searchInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        
                        // Enter 키 이벤트 발생
                        var enterEvent = new KeyboardEvent('keydown', {{
                            key: 'Enter',
                            code: 'Enter',
                            keyCode: 13,
                            which: 13,
                            bubbles: true
                        }});
                        searchInput.dispatchEvent(enterEvent);
                    }}
                    """
                    self.driver.execute_script(js_script)
                    time.sleep(5)
                    search_success = True
                    self.logger.info("덴올 JavaScript 검색 성공")
                except Exception as e:
                    self.logger.warning(f"덴올 JavaScript 검색 실패: {e}")
            
            # 5. 알림창 재처리
            alert_text = self._handle_alerts()
            if alert_text and ("로그인" in alert_text or "권한" in alert_text):
                self.logger.warning("덴올: 검색에 로그인이 필요합니다.")
                return self._search_denall_public(material_name)
            
            # 6. 검색 결과 파싱
            if search_success:
                results = self._parse_denall_results_improved()
            
        except Exception as e:
            self.logger.error(f"덴올 검색 실패: {e}")
        
        if not results:
            # 공개 정보 검색 시도
            results = self._search_denall_public(material_name)
        
        self.logger.info(f"덴올 검색 완료: {len(results)}개 결과")
        return results
    
    def _search_denall_public(self, material_name):
        """덴올 공개 정보 검색 (로그인 없이) - 404 오류 완전 수정"""
        results = []
        try:
            self.logger.info(f"덴올 공개 정보 검색 시도: {material_name}")
            
            # 방법 1: 덴올 메인 페이지에서 검색 시도
            try:
                self.logger.info("덴올 메인 페이지 접근 시도")
                self.driver.get("https://mall.denall.com")
                time.sleep(5)
                
                # 알림창 처리
                self._handle_alerts()
                
                # 검색창 찾기 및 검색
                search_selectors = [
                    "#search_word",  # 덴올 정확한 선택자
                    "input[name='search_word']",
                    "input[name='keyword']",
                    "input[name='q']",
                    "input[placeholder*='검색']",
                    "input[type='text']",
                    "#search",
                    "#keyword"
                ]
                
                search_box = None
                for selector in search_selectors:
                    try:
                        search_box = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if search_box.is_displayed() and search_box.is_enabled():
                            self.logger.info(f"덴올 검색창 발견: {selector}")
                            break
                    except:
                        continue
                
                if search_box:
                    # 방법 1: 일반적인 검색 실행
                    try:
                        search_box.clear()
                        search_box.send_keys(material_name)
                        from selenium.webdriver.common.keys import Keys
                        search_box.send_keys(Keys.ENTER)
                        time.sleep(5)
                        
                        # 알림창 처리
                        alert_text = self._handle_alerts()
                        if alert_text and ("로그인" in alert_text or "권한" in alert_text):
                            self.logger.warning("덴올: 메인 페이지 검색에서 로그인 필요")
                        else:
                            # 검색 결과 파싱
                            results = self._parse_denall_results_improved()
                            if results:
                                self.logger.info(f"덴올 메인 페이지 검색 성공: {len(results)}개 결과")
                                return results
                    except Exception as e:
                        self.logger.warning(f"덴올 일반 검색 실패: {e}")
                    
                    # 방법 2: JavaScript로 검색 실행
                    try:
                        self.logger.info("덴올 JavaScript 검색 시도")
                        js_script = f"""
                        var searchInput = document.querySelector('input[name="search_word"], input[name="keyword"], input[type="text"]');
                        if (searchInput) {{
                            searchInput.value = '{material_name}';
                            searchInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
                            searchInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            
                            // Enter 키 이벤트 발생
                            var enterEvent = new KeyboardEvent('keydown', {{
                                key: 'Enter',
                                code: 'Enter',
                                keyCode: 13,
                                which: 13,
                                bubbles: true
                            }});
                            searchInput.dispatchEvent(enterEvent);
                        }}
                        """
                        self.driver.execute_script(js_script)
                        time.sleep(5)
                        
                        # 알림창 처리
                        alert_text = self._handle_alerts()
                        if alert_text and ("로그인" in alert_text or "권한" in alert_text):
                            self.logger.warning("덴올: JavaScript 검색에서 로그인 필요")
                        else:
                            # 검색 결과 파싱
                            results = self._parse_denall_results_improved()
                            if results:
                                self.logger.info(f"덴올 JavaScript 검색 성공: {len(results)}개 결과")
                                return results
                    except Exception as e:
                        self.logger.warning(f"덴올 JavaScript 검색 실패: {e}")
                    
                    # 방법 3: 검색 버튼 클릭
                    try:
                        self.logger.info("덴올 검색 버튼 클릭 시도")
                        search_button_selectors = [
                            'button[type="submit"]',
                            'input[type="submit"]',
                            'button:contains("검색")',
                            'input[value*="검색"]',
                            '.search-btn',
                            '.btn-search',
                            'button.search',
                            'input.search'
                        ]
                        
                        for selector in search_button_selectors:
                            try:
                                search_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                                if search_button.is_displayed() and search_button.is_enabled():
                                    self.logger.info(f"덴올 검색 버튼 발견: {selector}")
                                    search_button.click()
                                    time.sleep(5)
                                    break
                            except:
                                continue
                        
                        # 알림창 처리
                        alert_text = self._handle_alerts()
                        if alert_text and ("로그인" in alert_text or "권한" in alert_text):
                            self.logger.warning("덴올: 검색 버튼 클릭에서 로그인 필요")
                        else:
                            # 검색 결과 파싱
                            results = self._parse_denall_results_improved()
                            if results:
                                self.logger.info(f"덴올 검색 버튼 클릭 성공: {len(results)}개 결과")
                                return results
                    except Exception as e:
                        self.logger.warning(f"덴올 검색 버튼 클릭 실패: {e}")
                
            except Exception as e:
                self.logger.warning(f"덴올 메인 페이지 검색 실패: {e}")
            
            # 방법 2: 덴올의 실제 존재하는 URL들로 시도 (수정된 버전)
            search_urls = [
                # 덴올 메인 페이지 기반 URL들
                f"https://mall.denall.com/main/main.do?method=search&search_word={material_name}",
                f"https://mall.denall.com/main/search.do?search_word={material_name}",
                f"https://mall.denall.com/main/productList.do?search_word={material_name}",
                f"https://mall.denall.com/main/list.do?search_word={material_name}",
                # 상품 관련 URL들
                f"https://mall.denall.com/product/productList.do?search_word={material_name}",
                f"https://mall.denall.com/product/searchList.do?search_word={material_name}",
                f"https://mall.denall.com/product/list.do?search_word={material_name}",
                # 검색 관련 URL들
                f"https://mall.denall.com/search/searchList.do?search_word={material_name}",
                f"https://mall.denall.com/search/list.do?search_word={material_name}",
                # 기타 URL 패턴들
                f"https://mall.denall.com/goods/list.do?search_word={material_name}",
                f"https://mall.denall.com/item/list.do?search_word={material_name}",
                f"https://mall.denall.com/main.do?method=productList&search_word={material_name}",
                f"https://mall.denall.com/main.do?method=search&search_word={material_name}",
                f"https://mall.denall.com/main.do?method=list&search_word={material_name}",
                # 추가 URL 패턴들 (덴올의 실제 구조 기반)
                f"https://mall.denall.com/main/main.do?method=main&search_word={material_name}",
                f"https://mall.denall.com/main/main.do?method=product&search_word={material_name}",
                f"https://mall.denall.com/main/main.do?method=goods&search_word={material_name}",
                f"https://mall.denall.com/main/main.do?method=item&search_word={material_name}",
                f"https://mall.denall.com/main/main.do?method=list&search_word={material_name}",
                f"https://mall.denall.com/main/main.do?method=searchList&search_word={material_name}",
                f"https://mall.denall.com/main/main.do?method=productList&search_word={material_name}",
                f"https://mall.denall.com/main/main.do?method=goodsList&search_word={material_name}",
                f"https://mall.denall.com/main/main.do?method=itemList&search_word={material_name}"
            ]
            
            for i, search_url in enumerate(search_urls, 1):
                try:
                    self.logger.info(f"덴올 공개 검색 URL 시도 {i}: {search_url}")
                    response = self.session.get(search_url, timeout=10)
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, 'html.parser')
                        
                        # 로그인 필요 메시지 확인
                        page_text = soup.get_text().lower()
                        if "로그인 후 이용 가능" in page_text or "로그인 후 이용해 주세요" in page_text:
                            self.logger.warning(f"덴올 URL {i}: 로그인이 필요합니다")
                            continue
                        
                        # 상품 정보 추출 시도
                        products = soup.find_all(['div', 'li', 'tr'], class_=re.compile(r'(product|item|goods|list)'))
                        
                        if not products:
                            # 다른 선택자로 시도
                            products = soup.find_all(['div', 'li'], class_=re.compile(r'(item|goods)'))
                        
                        if not products:
                            # 테이블 형태로 시도
                            products = soup.find_all('tr')
                        
                        for j, product in enumerate(products[:10], 1):
                            try:
                                # 상품명 추출
                                name_selectors = [
                                    'h3', 'h4', 'h5', 'a[href*="product"]', 'a[href*="goods"]',
                                    '.name', '.title', '.product-name', '.item-name',
                                    'strong', 'b', 'span', 'div'
                                ]
                                
                                name = ""
                                for selector in name_selectors:
                                    name_elem = product.select_one(selector)
                                    if name_elem:
                                        name = name_elem.get_text(strip=True)
                                        if name and len(name) > 2 and material_name.lower() in name.lower():
                                            break
                                
                                if not name:
                                    # 텍스트에서 검색어 포함 확인
                                    text_content = product.get_text(strip=True)
                                    if material_name.lower() in text_content.lower():
                                        lines = text_content.split('\n')
                                        name = lines[0] if lines else text_content[:50]
                                
                                # 가격 정보 찾기
                                price_selectors = [
                                    '.price', '.cost', '.amount', '.won',
                                    'span[class*="price"]', 'div[class*="price"]',
                                    'td', 'span', 'div'
                                ]
                                
                                price = 0
                                for selector in price_selectors:
                                    price_elem = product.select_one(selector)
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        price_match = re.search(r'[\d,]+', price_text)
                                        if price_match:
                                            try:
                                                price = int(price_match.group().replace(',', ''))
                                                if price > 0:
                                                    break
                                            except:
                                                continue
                                
                                if name:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '덴올',
                                        'note': f'공개 정보 (URL {i})'
                                    })
                                    self.logger.info(f"덴올 공개 상품 {j}: {name} - {price:,}원")
                            
                            except Exception as e:
                                continue
                        
                        if results:
                            self.logger.info(f"덴올 URL {i} 검색 성공: {len(results)}개 결과")
                            break
                    else:
                        self.logger.warning(f"덴올 URL {i} 실패: HTTP {response.status_code}")
                
                except Exception as e:
                    self.logger.warning(f"덴올 URL {i} 시도 실패: {e}")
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
    
    def _parse_denall_results_improved(self):
        """덴올 검색 결과 파싱 (개선된 버전)"""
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
    
    def _search_bluepharm_improved(self, material_name):
        """블루팜코리아 개선된 검색 (문제 해결 버전)"""
        results = []
        try:
            self.logger.info(f"블루팜코리아 개선된 검색 시작: {material_name}")
            
            # 1. 블루팜코리아 메인 페이지 접근 (타임아웃 증가)
            try:
                self.driver.get("https://bluepharmkorea.co.kr/")
                time.sleep(8)  # 대기 시간 증가
                self.logger.info("블루팜코리아 메인 페이지 접근 성공")
            except Exception as e:
                self.logger.warning(f"블루팜코리아 메인 페이지 접근 실패: {e}")
                # 대체 URL 시도
                try:
                    self.driver.get("https://www.bluepharmkorea.co.kr/")
                    time.sleep(8)
                    self.logger.info("블루팜코리아 대체 URL 접근 성공")
                except Exception as e2:
                    self.logger.error(f"블루팜코리아 모든 URL 접근 실패: {e2}")
                    return self._search_bluepharm_public(material_name)
            
            # 2. 실제 로그인 시도 (쿠키 대신)
            if hasattr(self, 'bluepharm_username') and hasattr(self, 'bluepharm_password'):
                self.logger.info("블루팜코리아 실제 로그인 시도")
                if self._login_bluepharm(self.bluepharm_username, self.bluepharm_password):
                    self.logger.info("블루팜코리아 로그인 성공")
                else:
                    self.logger.warning("블루팜코리아 로그인 실패")
            else:
                # 3. 쿠키 설정 (로그인 상태 유지) - 개선된 버전
                cookies = self._load_cookies()
                if cookies and 'bluepharm_phpsessid' in cookies:
                    self.driver.delete_all_cookies()
                    
                    # PHPSESSID 설정
                    self.driver.add_cookie({
                        'name': 'PHPSESSID',
                        'value': cookies['bluepharm_phpsessid'],
                        'domain': 'bluepharmkorea.co.kr',
                        'path': '/'
                    })
                    
                    # 추가 인증 쿠키들도 설정 (있는 경우)
                    for cookie_name in ['AuthShopCOOKIEID', 'AuthIndividualMember', 'AuthCounterCOOKIEID', 'user_id', 'login_id', 'member_id']:
                        if f'bluepharm_{cookie_name.lower()}' in cookies:
                            self.driver.add_cookie({
                                'name': cookie_name,
                                'value': cookies[f'bluepharm_{cookie_name.lower()}'],
                                'domain': 'bluepharmkorea.co.kr',
                                'path': '/'
                            })
                            self.logger.info(f"블루팜 추가 쿠키 설정: {cookie_name}")
                    
                    self.driver.refresh()
                    time.sleep(5)
                    self.logger.info("블루팜코리아 쿠키 설정 완료")
            
            # 3. 알림창 처리
            alert_text = self._handle_alerts()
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
                        from selenium.webdriver.common.keys import Keys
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
            alert_text = self._handle_alerts()
            if alert_text and "로그인이 필요한 서비스" in alert_text:
                self.logger.warning("블루팜코리아: 검색에 로그인이 필요합니다.")
                return self._search_bluepharm_public(material_name)
            
            # 6. 검색 결과 파싱
            if search_success:
                results = self._parse_bluepharm_results_improved()
            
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
    
    def _parse_bluepharm_results_improved(self):
        """블루팜코리아 검색 결과 파싱 (개선된 버전 - 무한 루프 방지)"""
        results = []
        try:
            # 디버그용 HTML 저장
            with open("bluepharm_search_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("블루팜코리아 검색 결과 HTML 저장: bluepharm_search_debug.html")
            
            # 상품 목록 찾기 (더 많은 선택자)
            product_selectors = [
                "li.js_active_list_col",  # 블루팜코리아 실제 상품 선택자
                "li[data-listidx]",  # 데이터 속성으로 상품 식별
                ".item_box",  # 상품 박스
                ".item",  # 블루팜코리아 실제 선택자
                "div.item", "li.item",  # 구체적인 선택자
                ".product-item", ".product", ".goods",
                "div[class*='product']", "li[class*='item']",
                ".product-list .item", ".goods-list .goods",
                ".search-result .item", 
                "table tr", "tr[class*='item']",  # 테이블 형태도 시도
                "[class*='item']", "[class*='product']"  # 모든 클래스에 item/product 포함된 요소
            ]
            
            products = []
            for selector in product_selectors:
                try:
                    products = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if products:
                        self.logger.info(f"블루팜코리아 상품 컨테이너 찾음: {selector} - {len(products)}개")
                        break
                except Exception as e:
                    self.logger.debug(f"블루팜코리아 선택자 {selector} 실패: {e}")
                    continue
            
            # 상품이 없으면 대체 방법 시도
            if not products:
                self.logger.warning("블루팜코리아: 상품 컨테이너를 찾을 수 없음, 대체 방법 시도")
                # 모든 div에서 상품 정보 찾기
                all_divs = self.driver.find_elements(By.TAG_NAME, "div")
                for div in all_divs:
                    try:
                        text = div.text.strip()
                        if text and len(text) > 10 and len(text) < 200:
                            # 상품명으로 보이는 텍스트 찾기
                            if any(keyword in text.lower() for keyword in ['마스크', '글러브', '임플란트', '치과', '의료']):
                                results.append({
                                    'name': text[:100],
                                    'price': 0,
                                    'site': '블루팜코리아',
                                    'note': '로그인 필요 (제한된 정보)'
                                })
                                self.logger.info(f"블루팜코리아 대체 상품: {text[:50]}...")
                    except:
                        continue
                
                if results:
                    return results
            
            # 상품 파싱 (무한 루프 방지를 위해 최대 50개)
            max_products = min(len(products), 50)
            for i, product in enumerate(products[:max_products]):
                try:
                    # 상품명 추출 (더 많은 선택자)
                    name_selectors = [
                        ".item_name",  # 블루팜코리아 실제 상품명 선택자
                        ".name", ".title", ".product-name", ".item-name", ".goods-name",
                        "h3", "h4", "h5", "a[href*='product']", ".product-title",
                        "span.name", "div.name", "p.name", "strong", "b",
                        "a", "td a", "td", "span", "div",  # 더 일반적인 선택자
                        "[class*='name']", "[class*='title']"  # 클래스에 name/title 포함된 모든 요소
                    ]
                    
                    name = ""
                    for selector in name_selectors:
                        try:
                            name_elem = product.find_element(By.CSS_SELECTOR, selector)
                            name = name_elem.text.strip()
                            if name and len(name) > 2:
                                break
                        except:
                            continue
                    
                    # 상품명이 없으면 전체 텍스트에서 추출
                    if not name:
                        try:
                            text = product.text.strip()
                            lines = text.split('\n')
                            for line in lines:
                                line = line.strip()
                                if line and len(line) > 3 and len(line) < 100:
                                    name = line
                                    break
                        except:
                            pass
                    
                    # 가격 추출 (더 많은 선택자)
                    price_selectors = [
                        ".price", ".cost", ".amount", ".won",
                        "span[class*='price']", "div[class*='price']",
                        ".product-price", ".item-price", ".goods-price",
                        "span.price", "div.price", "p.price"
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
                        self.logger.info(f"블루팜코리아 상품 {i+1}: {name} - {price:,}원")
                
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 상품 {i+1} 파싱 실패: {e}")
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
            self.logger.error(f"블루팜코리아 결과 파싱 실패: {e}")
            # 오류 시에도 기본 메시지 추가
            results.append({
                'name': '파싱 오류',
                'price': 0,
                'site': '블루팜코리아',
                'note': f'파싱 중 오류 발생: {str(e)}'
            })
        
        return results
    
    def _load_cookies(self):
        """쿠키 설정 로드"""
        try:
            import json
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                return cookies
        except Exception as e:
            self.logger.warning(f"쿠키 설정 로드 실패: {e}")
            return {}
    
    def _search_denall_ajax_only(self, material_name):
        """덴올 AJAX API만 사용하는 검색 (검색창/버튼 클릭 완전 방지) - 완전 재작성 버전"""
        results = []
        try:
            self.logger.info(f"덴올 AJAX API 전용 검색 시작: {material_name}")
            
            # 1. 로그인 상태 확인 및 세션 설정 (완전 재작성)
            cookies = self._load_cookies()
            if cookies and 'denall_jsessionid' in cookies:
                self.driver.delete_all_cookies()
                
                # 메인 도메인에 access_token 설정
                self.driver.add_cookie({
                    'name': 'access_token',
                    'value': cookies['denall_jsessionid'],
                    'domain': 'denall.com',
                    'path': '/'
                })
                
                # 쇼핑몰 도메인에 JSESSIONID 설정
                self.driver.add_cookie({
                    'name': 'JSESSIONID',
                    'value': cookies['denall_jsessionid'],
                    'domain': 'mall.denall.com',
                    'path': '/'
                })
                
                # 추가 세션 쿠키 설정
                self.driver.add_cookie({
                    'name': 'JSESSIONID',
                    'value': cookies['denall_jsessionid'],
                    'domain': '.denall.com',
                    'path': '/'
                })
                
                # 메인 도메인에도 JSESSIONID 설정
                self.driver.add_cookie({
                    'name': 'JSESSIONID',
                    'value': cookies['denall_jsessionid'],
                    'domain': 'denall.com',
                    'path': '/'
                })
                
                # 추가 인증 쿠키 설정
                self.driver.add_cookie({
                    'name': 'AuthToken',
                    'value': cookies['denall_jsessionid'],
                    'domain': 'mall.denall.com',
                    'path': '/'
                })
                
                self.driver.refresh()
                time.sleep(3)
                self.logger.info("덴올 쿠키 설정 완료")
            
            # 2. 덴올 쇼핑몰 메인 페이지로 이동
            self.driver.get("https://mall.denall.com")
            time.sleep(3)
            
            # 3. 알림창 처리 (완전 강화된 버전)
            alert_handled = False
            for attempt in range(15):  # 최대 15번 시도 (10번에서 증가)
                try:
                    alert = self.driver.switch_to.alert
                    alert_text = alert.text
                    self.logger.info(f"덴올 알림창 감지 (시도 {attempt + 1}): {alert_text}")
                    alert.accept()
                    time.sleep(1)
                    alert_handled = True
                    break
                except:
                    time.sleep(0.5)
                    continue
            
            if alert_handled:
                self.logger.info("덴올 알림창 처리 완료")
            
            # 4. 로그인 상태 확인 (완전 강화된 버전)
            page_source = self.driver.page_source.lower()
            if "로그아웃" in page_source or "마이페이지" in page_source:
                self.logger.info("덴올: 로그인 상태 확인됨")
            else:
                self.logger.warning("덴올: 로그인 상태 아님, 공개 정보 검색으로 폴백")
                return self._search_denall_public(material_name)
            
            # 5. 세션 재확인 및 재설정 (완전 강화된 버전)
            try:
                # 메인 페이지로 다시 이동하여 세션 재확인
                self.driver.get("https://mall.denall.com")
                time.sleep(3)
                
                # 알림창 재처리
                try:
                    alert = self.driver.switch_to.alert
                    alert.accept()
                    time.sleep(1)
                except:
                    pass
                
                # 로그인 상태 재확인
                page_source = self.driver.page_source.lower()
                if "로그아웃" not in page_source and "마이페이지" not in page_source:
                    self.logger.warning("덴올: 세션 재확인 실패, 공개 정보 검색으로 폴백")
                    return self._search_denall_public(material_name)
                
            except Exception as e:
                self.logger.warning(f"덴올 세션 재확인 실패: {e}")
                return self._search_denall_public(material_name)
            
            # 6. 여러 검색 URL 패턴 시도 (완전 강화된 버전)
            search_urls = [
                f"https://mall.denall.com/search/search.do?search_word={material_name}&page=1&size=20",
                f"https://mall.denall.com/product/search.do?search_word={material_name}",
                f"https://mall.denall.com/search?keyword={material_name}",
                f"https://mall.denall.com/product/list.html?search_word={material_name}",
                f"https://mall.denall.com/product/search/list.html?search_word={material_name}",
                f"https://mall.denall.com/search/list.html?search_word={material_name}",
                f"https://mall.denall.com/product/search/list.do?search_word={material_name}",
                f"https://mall.denall.com/search/list.do?search_word={material_name}",
                f"https://mall.denall.com/product/list.do?search_word={material_name}"
            ]
            
            for i, search_url in enumerate(search_urls, 1):
                try:
                    self.logger.info(f"덴올 검색 URL 시도 {i}: {search_url}")
                    
                    # 검색 전 세션 재확인
                    self.driver.get("https://mall.denall.com")
                    time.sleep(2)
                    
                    # 알림창 처리
                    try:
                        alert = self.driver.switch_to.alert
                        alert.accept()
                        time.sleep(1)
                    except:
                        pass
                    
                    # 검색 URL로 이동
                    self.driver.get(search_url)
                    time.sleep(3)
                    
                    # 검색 후 알림창 처리 (더 강화된 버전)
                    alert_detected = False
                    for alert_attempt in range(10):  # 최대 10번 알림창 처리 시도
                        try:
                            alert = self.driver.switch_to.alert
                            alert_text = alert.text
                            self.logger.warning(f"덴올 URL {i} 실패: Alert Text: {alert_text}")
                            alert.accept()
                            time.sleep(1)
                            alert_detected = True
                            break  # 알림창 처리 후 다음 URL로
                        except:
                            time.sleep(0.5)
                            continue
                    
                    if alert_detected:
                        continue  # 다음 URL 시도
                    
                    # 검색 결과 페이지에서 상품 정보 추출
                    soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                    
                    # 상품 목록 찾기 (더 포괄적인 선택자)
                    product_selectors = [
                        '.item', '.product', '.goods', '.item-list li',
                        'div[class*="item"]', 'div[class*="product"]', 'div[class*="goods"]',
                        '.product-list .item', '.search-result .item', 'tr[class*="item"]',
                        'table tr', 'tbody tr', 'tr', 'li', 'div[class*="list"]',
                        'div[class*="search"]', 'div[class*="result"]',
                        'div[class*="box"]', 'div[class*="card"]', 'div[class*="grid"]'
                    ]
                    
                    products = []
                    for selector in product_selectors:
                        products = soup.select(selector)
                        if products and len(products) > 1:
                            self.logger.info(f"덴올 상품 컨테이너 찾음: {selector} - {len(products)}개")
                            break
                    
                    if products:
                        # 상품 정보 파싱 (최대 20개)
                        max_products = min(len(products), 20)
                        for j, product in enumerate(products[:max_products], 1):
                            try:
                                # 상품명 추출 (더 포괄적인 선택자)
                                name_selectors = [
                                    '.name', '.title', '.product-name', '.item-name',
                                    'h3', 'h4', 'h5', 'strong', 'b', 'a[href*="product"]',
                                    'td', 'span', 'div', 'a'
                                ]
                                
                                name = ""
                                for selector in name_selectors:
                                    name_elem = product.select_one(selector)
                                    if name_elem:
                                        name = name_elem.get_text(strip=True)
                                        if name and len(name) > 2:
                                            break
                                
                                # 가격 추출 (더 포괄적인 선택자)
                                price_selectors = [
                                    '.price', '.cost', '.amount', '.won',
                                    'span[class*="price"]', 'div[class*="price"]',
                                    'td', 'span', 'div'
                                ]
                                
                                price = 0
                                for selector in price_selectors:
                                    price_elem = product.select_one(selector)
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        price_match = re.search(r'[\d,]+', price_text)
                                        if price_match:
                                            price = int(price_match.group().replace(',', ''))
                                            break
                                
                                if name:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '덴올',
                                        'note': f'URL {i} 검색 {j}'
                                    })
                                    self.logger.info(f"덴올 상품 {j}: {name} - {price:,}원")
                            
                            except Exception as e:
                                continue
                        
                        if results:
                            self.logger.info(f"덴올 URL {i} 검색 성공: {len(results)}개 결과")
                            return results
                
                except Exception as e:
                    self.logger.warning(f"덴올 URL {i} 시도 실패: {e}")
                    continue
            
            # 7. 모든 URL 실패 시 공개 정보 검색으로 폴백
            self.logger.info("덴올 모든 검색 URL 실패, 공개 정보 검색으로 폴백")
            return self._search_denall_public(material_name)
            
        except Exception as e:
            self.logger.error(f"덴올 AJAX API 전용 검색 실패: {e}")
            return self._search_denall_public(material_name)