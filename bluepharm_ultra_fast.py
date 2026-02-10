#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 전용 초고속 스크래퍼 (XPath 최적화 버전)
검색 제한 우회 및 실제 로그인 기반 검색 구현
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import time
import logging
import os
import json
import re

class BluepharmUltraFastScraper:
    def __init__(self):
        # 로깅 설정
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # WebDriver 초기화
        self.driver = self._setup_driver()
        
        # 쿠키 및 로그인 정보 로드
        self.cookies = self._load_cookies()
        self.login_credentials = self._load_login_credentials()

    def _load_cookies(self):
        """쿠키 설정 로드"""
        try:
            if os.path.exists('cookie_settings.json'):
                with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.warning(f"쿠키 로드 실패: {e}")
        return {}
    
    def _load_login_credentials(self):
        """로그인 정보 로드"""
        try:
            if os.path.exists('login_credentials.json'):
                with open('login_credentials.json', 'r', encoding='utf-8') as f:
                    credentials = json.load(f)
                    bluepharm_creds = credentials.get('bluepharm', {})
                    
                    # 필수 필드 확인
                    if not bluepharm_creds:
                        self.logger.warning("블루팜코리아 로그인 정보가 없습니다.")
                        return {}
                    
                    # 기본값 설정
                    default_creds = {
                        'username': '',
                        'password': '',
                        'login_url': 'https://bluepharmkorea.co.kr/',
                        'enabled': False
                    }
                    
                    # 기존 정보와 기본값 병합
                    merged_creds = default_creds.copy()
                    merged_creds.update(bluepharm_creds)
                    
                    self.logger.info(f"블루팜코리아 로그인 정보 로드: enabled={merged_creds.get('enabled')}, username={merged_creds.get('username', '')[:3]}***")
                    return merged_creds
            else:
                self.logger.warning("login_credentials.json 파일이 없습니다.")
                return {}
        except Exception as e:
            self.logger.warning(f"로그인 정보 로드 실패: {e}")
            return {}
    
    def _setup_driver(self):
        """최적화된 WebDriver 설정 (타임아웃 방지 개선)"""
        try:
            options = Options()
            options.add_argument('--headless')  # 헤드리스 모드
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
            options.add_argument('--disable-web-security')
            options.add_argument('--allow-running-insecure-content')
            options.add_argument('--disable-features=VizDisplayCompositor')
            options.add_argument('--disable-logging')
            options.add_argument('--log-level=3')
            options.add_argument('--silent')
            options.add_experimental_option('excludeSwitches', ['enable-logging'])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # 연결 풀 최적화 (타임아웃 방지)
            options.add_argument('--disable-background-timer-throttling')
            options.add_argument('--disable-backgrounding-occluded-windows')
            options.add_argument('--disable-renderer-backgrounding')
            options.add_argument('--disable-features=TranslateUI')
            options.add_argument('--disable-ipc-flooding-protection')
            
            # 타임아웃 방지를 위한 추가 옵션
            options.add_argument('--disable-hang-monitor')
            options.add_argument('--disable-prompt-on-repost')
            options.add_argument('--disable-sync')
            options.add_argument('--disable-translate')
            options.add_argument('--disable-web-resources')
            options.add_argument('--disable-client-side-phishing-detection')
            options.add_argument('--disable-component-update')
            options.add_argument('--disable-default-apps')
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-plugins')
            options.add_argument('--disable-popup-blocking')
            options.add_argument('--disable-save-password-bubble')
            options.add_argument('--disable-single-click-autofill')
            options.add_argument('--disable-web-security')
            options.add_argument('--no-first-run')
            options.add_argument('--no-default-browser-check')
            options.add_argument('--disable-blink-features=AutomationControlled')
            
            driver = webdriver.Edge(options=options)
            driver.implicitly_wait(5)  # 3초에서 5초로 증가 (안정성 향상)
            driver.set_page_load_timeout(15)  # 10초에서 15초로 증가 (안정성 향상)
            driver.set_script_timeout(10)  # 스크립트 타임아웃 설정
            
            # 연결 풀 설정 (병렬 처리 시 연결 충돌 방지)
            try:
                driver.command_executor._commands["setTimeouts"] = ("POST", '/session/$sessionId/timeouts')
                driver.execute("setTimeouts", {"implicit": 5000, "pageLoad": 15000, "script": 10000})
            except:
                pass
            
            self.logger.info("블루팜코리아 WebDriver 초기화 성공")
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
            time.sleep(0.3)  # 0.5초에서 0.3초로 단축
            return alert_text
        except:
            return None
    
    def _perform_actual_login(self):
        """실제 로그인 수행 (검색 권한 획득)"""
        try:
            # WebDriver 확인
            if not self.driver:
                self.logger.error("블루팜코리아 WebDriver가 초기화되지 않았습니다.")
                return False
            
            # 로그인 정보 유효성 검사
            if not self.login_credentials:
                self.logger.warning("블루팜코리아 로그인 정보가 없습니다.")
                return False
            
            enabled = self.login_credentials.get('enabled', False)
            username = self.login_credentials.get('username', '')
            password = self.login_credentials.get('password', '')
            
            if not enabled or not username or not password:
                self.logger.warning("블루팜코리아 로그인 정보가 불완전합니다.")
                return False
            
            self.logger.info("블루팜코리아 실제 로그인 시도...")
            
            # 로그인 페이지로 이동
            login_url = self.login_credentials.get('login_url', 'https://bluepharmkorea.co.kr/member/login.php')
            self.driver.get(login_url)
            time.sleep(0.5)  # 1초에서 0.5초로 단축
            
            # 로그인 폼 찾기 및 입력 (더 많은 XPath 패턴 시도)
            try:
                # 다양한 XPath 패턴으로 로그인 폼 찾기
                username_xpaths = [
                    "//input[@name='login_id']",
                    "//input[@name='user_id']",
                    "//input[@name='username']",
                    "//input[@name='email']",
                    "//input[@type='text' and contains(@placeholder, '아이디')]",
                    "//input[@type='text' and contains(@placeholder, 'ID')]",
                    "//form//input[@type='text'][1]"
                ]
                
                password_xpaths = [
                    "//input[@name='login_password']",
                    "//input[@name='user_pw']",
                    "//input[@name='password']",
                    "//input[@type='password']",
                    "//form//input[@type='password']"
                ]
                
                username_field = None
                password_field = None
                
                # 사용자명 필드 찾기
                for xpath in username_xpaths:
                    try:
                        username_field = self.driver.find_element(By.XPATH, xpath)
                        if username_field.is_displayed() and username_field.is_enabled():
                            self.logger.info(f"사용자명 필드 발견: {xpath}")
                            break
                    except:
                        continue
                
                # 비밀번호 필드 찾기
                for xpath in password_xpaths:
                    try:
                        password_field = self.driver.find_element(By.XPATH, xpath)
                        if password_field.is_displayed() and password_field.is_enabled():
                            self.logger.info(f"비밀번호 필드 발견: {xpath}")
                            break
                    except:
                        continue
                
                if not username_field or not password_field:
                    self.logger.error("로그인 폼 필드를 찾을 수 없습니다.")
                    return False
                
                # 로그인 정보 입력
                username_field.clear()
                username_field.send_keys(username)
                password_field.clear()
                password_field.send_keys(password)
                
                # 로그인 버튼 찾기 (더 많은 패턴)
                login_button_xpaths = [
                    "//button[contains(text(), '로그인')]",
                    "//button[@type='submit']",
                    "//input[@type='submit']",
                    "//button[contains(@class, 'login')]",
                    "//a[contains(text(), '로그인')]",
                    "//button[contains(@onclick, 'login')]"
                ]
                
                login_button = None
                for xpath in login_button_xpaths:
                    try:
                        login_button = self.driver.find_element(By.XPATH, xpath)
                        if login_button.is_displayed() and login_button.is_enabled():
                            self.logger.info(f"로그인 버튼 발견: {xpath}")
                            break
                    except:
                        continue
                
                if not login_button:
                    self.logger.error("로그인 버튼을 찾을 수 없습니다.")
                    return False
                
                # 로그인 버튼 클릭
                login_button.click()
                time.sleep(1)  # 2초에서 1초로 단축
                
                # 로그인 성공 확인 (더 정확하게)
                time.sleep(2)  # 페이지 로딩 대기
                
                # JavaScript로 로그인 상태 확인
                login_status = self.driver.execute_script("""
                    var pageText = document.body.innerText.toLowerCase();
                    var hasLogout = pageText.includes('로그아웃') || pageText.includes('logout');
                    var hasMyPage = pageText.includes('마이페이지') || pageText.includes('mypage');
                    var hasLoginForm = pageText.includes('로그인') && (pageText.includes('아이디') || pageText.includes('비밀번호'));
                    var hasLoginRequired = pageText.includes('로그인이 필요한 서비스');
                    
                    return {
                        hasLogout: hasLogout,
                        hasMyPage: hasMyPage,
                        hasLoginForm: hasLoginForm,
                        hasLoginRequired: hasLoginRequired
                    };
                """)
                
                self.logger.info(f"블루팜코리아 로그인 상태 확인: {login_status}")
                
                # 로그인 성공 판단
                if login_status.get('hasLogout') or login_status.get('hasMyPage'):
                    self.logger.info("블루팜코리아 실제 로그인 성공")
                    return True
                else:
                    self.logger.warning("블루팜코리아 로그인 실패")
                    return False
                    
            except Exception as e:
                self.logger.error(f"블루팜코리아 로그인 실패: {e}")
                return False
                
        except Exception as e:
            self.logger.error(f"블루팜코리아 로그인 실패: {e}")
            return False
    
    def search_material(self, material_name):
        """블루팜코리아 재료 검색 (하이브리드 방식: XPath 로그인 + CSS 파싱)"""
        start_time = time.time()
        results = []
        
        try:
            self.logger.info(f"블루팜코리아 하이브리드 검색 시작: {material_name}")
            
            # WebDriver가 종료되었거나 연결이 끊어진 경우 재초기화
            try:
                # 간단한 테스트로 WebDriver 상태 확인
                self.driver.current_url
            except:
                self.logger.warning("블루팜코리아 WebDriver 연결이 끊어짐, 재초기화")
                try:
                    self.driver.quit()
                except:
                    pass
                self.driver = self._setup_driver()
                if not self.driver:
                    return self._get_default_result(material_name, "WebDriver 초기화 실패")
            
            # 1. 실제 로그인 수행
            if not self._perform_actual_login():
                self.logger.warning("블루팜코리아 로그인 실패")
                return self._get_default_result(material_name, "로그인 실패")
            
            # 2. 세션 유지 및 검색 권한 확인
            if not self._maintain_session():
                self.logger.warning("블루팜코리아 세션 유지 실패")
                return self._get_default_result(material_name, "세션 유지 실패")
            
            # 3. 검색 실행 (XPath 사용)
            if not self._perform_search_xpath(material_name):
                self.logger.warning("블루팜코리아 검색 실패")
                return self._get_default_result(material_name, "검색 실패")
            
            # 4. 검색 결과 파싱 (CSS 사용 - 고속)
            results = self._parse_bluepharm_results_css_fast(material_name)
            
            # 5. 실행 시간 계산
            elapsed_time = time.time() - start_time
            self.logger.info(f"블루팜코리아 하이브리드 검색 완료: {len(results)}개 결과, {elapsed_time:.2f}초")
            
            return results
            
        except Exception as e:
            self.logger.error(f"블루팜코리아 검색 중 오류: {e}")
            return self._get_default_result(material_name, "검색 오류")
        finally:
            # WebDriver는 종료하지 않고 재사용 (연속 검색을 위해)
            pass
    
    def close(self):
        """WebDriver 종료"""
        try:
            if self.driver:
                self.driver.quit()
                self.logger.info("블루팜코리아 WebDriver 종료")
        except Exception as e:
            self.logger.warning(f"블루팜코리아 WebDriver 종료 실패: {e}")
    
    def _maintain_session(self):
        """세션을 유지하고 로그인 상태를 확인하는 메서드 (개선된 버전)"""
        try:
            # 메인 페이지로 이동하여 세션 유지 (타임아웃 방지)
            try:
                self.driver.get("https://bluepharmkorea.co.kr/")
                time.sleep(3)  # 5초에서 3초로 단축
            except Exception as e:
                self.logger.warning(f"블루팜코리아 메인 페이지 접근 실패: {e}")
                # WebDriver 재초기화 시도
                try:
                    self.driver.quit()
                except:
                    pass
                self.driver = self._setup_driver()
                if not self.driver:
                    return False
                self.driver.get("https://bluepharmkorea.co.kr/")
                time.sleep(3)
            
            # 로그인 상태 재확인 (더 안정적인 방법)
            try:
                page_source = self.driver.page_source.lower()
                has_logout = "로그아웃" in page_source or "logout" in page_source
                has_mypage = "마이페이지" in page_source or "mypage" in page_source
                
                if not has_logout and not has_mypage:
                    self.logger.warning("블루팜코리아: 세션이 유지되지 않음, 재로그인 시도")
                    login_success = self._perform_actual_login()
                    if not login_success:
                        self.logger.error("블루팜코리아 세션 유지 실패")
                        return False
                    time.sleep(2)  # 3초에서 2초로 단축
            except Exception as e:
                self.logger.warning(f"블루팜코리아 로그인 상태 확인 실패: {e}")
                return False
            
            # 세션 쿠키 확인 및 재설정 (간소화)
            try:
                current_cookies = self.driver.get_cookies()
                if current_cookies:
                    self.logger.info(f"블루팜코리아 현재 쿠키 수: {len(current_cookies)}")
                    
                    # 세션 쿠키가 있는지 확인
                    session_cookies = [c for c in current_cookies if 'session' in c['name'].lower() or 'login' in c['name'].lower()]
                    if session_cookies:
                        self.logger.info(f"블루팜코리아 세션 쿠키 발견: {[c['name'] for c in session_cookies]}")
                    else:
                        self.logger.warning("블루팜코리아 세션 쿠키가 없습니다")
            except Exception as e:
                self.logger.warning(f"블루팜코리아 쿠키 확인 실패: {e}")
            
            # 메인 페이지에서 로그인 상태 최종 확인 (간소화)
            try:
                self.driver.get("https://bluepharmkorea.co.kr/")
                time.sleep(2)  # 3초에서 2초로 단축
                
                # JavaScript로 로그인 상태 확인 (간소화)
                login_status = self.driver.execute_script("""
                    var pageText = document.body.innerText.toLowerCase();
                    var hasLogout = pageText.includes('로그아웃') || pageText.includes('logout');
                    var hasMyPage = pageText.includes('마이페이지') || pageText.includes('mypage');
                    var hasLogin = pageText.includes('로그인') && !pageText.includes('로그인이 필요한');
                    return {hasLogout: hasLogout, hasMyPage: hasMyPage, hasLogin: hasLogin};
                """)
                
                self.logger.info(f"블루팜코리아 로그인 상태: {login_status}")
                
                if not login_status['hasLogout'] and not login_status['hasMyPage']:
                    self.logger.warning("블루팜코리아: 최종 로그인 상태 확인 실패, 재로그인 시도")
                    login_success = self._perform_actual_login()
                    if not login_success:
                        return False
                    time.sleep(2)
            except Exception as e:
                self.logger.warning(f"블루팜코리아 최종 로그인 상태 확인 실패: {e}")
                return False
            
            return True
        except Exception as e:
            self.logger.error(f"블루팜코리아 세션 유지 중 오류: {e}")
            return False
    
    def _perform_search_xpath(self, material_name):
        """XPath를 사용하여 검색을 수행하고 결과 페이지로 이동하는 메서드 (완전 개선된 버전)"""
        try:
            # 1. 검색 전 세션 완전 재확인 및 재설정
            self.logger.info(f"블루팜코리아 검색 전 세션 완전 재확인 시작: {material_name}")
            
            # 메인 페이지로 이동하여 세션 재확인
            self.driver.get("https://bluepharmkorea.co.kr/")
            time.sleep(3)
            
            # 로그인 상태 재확인
            page_source = self.driver.page_source.lower()
            if "로그아웃" not in page_source and "마이페이지" not in page_source:
                self.logger.warning("블루팜코리아: 검색 전 로그인 상태 확인 실패, 재로그인 시도")
                login_success = self._perform_actual_login()
                if not login_success:
                    self.logger.error("블루팜코리아 검색 전 재로그인 실패")
                    return False
                time.sleep(3)
            
            # 2. 세션 쿠키 수동 설정
            try:
                current_cookies = self.driver.get_cookies()
                self.logger.info(f"블루팜코리아 검색 전 쿠키 수: {len(current_cookies)}")
                
                # 중요한 세션 쿠키들 확인
                session_cookies = [c for c in current_cookies if any(keyword in c['name'].lower() for keyword in ['session', 'login', 'auth', 'token'])]
                if session_cookies:
                    self.logger.info(f"블루팜코리아 세션 쿠키 발견: {[c['name'] for c in session_cookies]}")
                else:
                    self.logger.warning("블루팜코리아 세션 쿠키가 없습니다")
            except Exception as e:
                self.logger.warning(f"블루팜코리아 쿠키 확인 실패: {e}")
            
            # 3. 검색 URL 구성 (더 안전한 방식) - material_name을 동적으로 사용
            from urllib.parse import quote
            encoded_material = quote(material_name)
            
            # 여러 검색 URL 패턴 시도 (material_name을 동적으로 사용)
            search_urls = [
                f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={encoded_material}",
                f"https://bluepharmkorea.co.kr/product/search/list.html?search_word={encoded_material}",
                f"https://bluepharmkorea.co.kr/search?keyword={encoded_material}",
                f"https://bluepharmkorea.co.kr/product/list.html?search_word={encoded_material}",
                f"https://bluepharmkorea.co.kr/?pn=product.search&search_word={encoded_material}",
                f"https://bluepharmkorea.co.kr/?pn=search&search_word={encoded_material}",
                f"https://bluepharmkorea.co.kr/?pn=product.list&search_word={encoded_material}"
            ]
            
            # 4. 각 검색 URL 시도
            for i, search_url in enumerate(search_urls, 1):
                try:
                    self.logger.info(f"블루팜코리아 검색 URL 시도 {i}: {search_url}")
                    
                    # 검색 URL로 이동
                    self.driver.get(search_url)
                    time.sleep(5)  # 충분한 로딩 시간
                    
                    # 검색 결과 페이지에서 로그인 필요 여부 확인
                    page_source = self.driver.page_source.lower()
                    if "로그인이 필요한 서비스" in page_source or "로그인 후 이용" in page_source:
                        self.logger.warning(f"블루팜코리아: URL {i}에서 로그인 필요 메시지 발견")
                        continue  # 다음 URL 시도
                    
                    # 검색 결과 확인 (material_name이 포함된 결과가 있는지 확인)
                    page_text = self.driver.page_source.lower()
                    material_lower = material_name.lower()
                    
                    # 검색 결과가 있는지 확인 (더 포괄적으로)
                    has_results = (
                        "검색결과" in page_text or 
                        "상품" in page_text or 
                        "item" in page_text or 
                        "product" in page_text or
                        material_lower in page_text or  # 검색어가 페이지에 포함되어 있는지 확인
                        "목록" in page_text or
                        "리스트" in page_text
                    )
                    
                    if has_results:
                        self.logger.info(f"블루팜코리아 검색 성공: URL {i} - {material_name}")
                        return True
                    else:
                        self.logger.warning(f"블루팜코리아: URL {i}에서 검색 결과 없음 - {material_name}")
                        continue
                        
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 URL {i} 시도 실패: {e}")
                    continue
            
            # 5. 모든 URL 실패 시 최종 시도 - 검색창을 통한 검색
            self.logger.warning(f"블루팜코리아: 모든 검색 URL 실패, 검색창을 통한 검색 시도 - {material_name}")
            
            # 메인 페이지로 돌아가서 검색창을 통한 검색 시도
            try:
                self.driver.get("https://bluepharmkorea.co.kr/")
                time.sleep(3)
                
                # 검색창 찾기
                search_input = None
                search_xpaths = [
                    "//input[@name='search_word']",
                    "//input[@name='keyword']",
                    "//input[@placeholder*='검색']",
                    "//input[@type='text' and contains(@class, 'search')]",
                    "//input[@id*='search']",
                    "//input[@type='text']"  # 더 일반적인 선택자 추가
                ]
                
                for xpath in search_xpaths:
                    try:
                        search_input = self.driver.find_element(By.XPATH, xpath)
                        if search_input.is_displayed() and search_input.is_enabled():
                            self.logger.info(f"블루팜코리아 검색창 발견: {xpath}")
                            break
                    except:
                        continue
                
                if search_input:
                    # 검색어 입력 (material_name을 동적으로 사용)
                    search_input.clear()
                    search_input.send_keys(material_name)
                    time.sleep(1)
                    
                    # 검색 버튼 찾기 및 클릭
                    search_button_xpaths = [
                        "//button[@type='submit']",
                        "//input[@type='submit']",
                        "//button[contains(text(), '검색')]",
                        "//button[contains(@class, 'search')]",
                        "//a[contains(@onclick, 'search')]",
                        "//button[contains(@onclick, 'search')]",
                        "//input[@value*='검색']"
                    ]
                    
                    for xpath in search_button_xpaths:
                        try:
                            search_button = self.driver.find_element(By.XPATH, xpath)
                            if search_button.is_displayed() and search_button.is_enabled():
                                self.logger.info(f"블루팜코리아 검색 버튼 발견: {xpath}")
                                search_button.click()
                                time.sleep(5)
                                break
                        except:
                            continue
                    
                    # 검색 결과 확인
                    page_source = self.driver.page_source.lower()
                    material_lower = material_name.lower()
                    
                    if "로그인이 필요한 서비스" not in page_source and "로그인 후 이용" not in page_source:
                        # 검색 결과가 있는지 확인
                        has_results = (
                            "검색결과" in page_source or 
                            "상품" in page_source or 
                            material_lower in page_source or
                            "목록" in page_source or
                            "리스트" in page_source
                        )
                        
                        if has_results:
                            self.logger.info(f"블루팜코리아 검색창을 통한 검색 성공 - {material_name}")
                            return True
                
            except Exception as e:
                self.logger.warning(f"블루팜코리아 검색창 검색 실패: {e}")
            
            self.logger.error(f"블루팜코리아: 모든 검색 방법 실패 - {material_name}")
            return False
            
        except Exception as e:
            self.logger.error(f"블루팜코리아 검색 실패: {e}")
            return False
    
    def _parse_bluepharm_results_xpath(self, material_name):
        """블루팜코리아 검색 결과 파싱 (BeautifulSoup 최적화) - 개선된 버전"""
        results = []
        try:
            # 검색 성공 후 세션 재확인 및 페이지 재로드
            self.logger.info("블루팜코리아 파싱 전 세션 재확인")
            
            # 현재 URL에서 페이지 새로고침
            current_url = self.driver.current_url
            self.driver.get(current_url)
            time.sleep(3)
            
            # 로그인 상태 재확인
            page_source = self.driver.page_source.lower()
            if "로그아웃" not in page_source and "마이페이지" not in page_source:
                self.logger.warning("블루팜코리아: 파싱 전 로그인 상태 확인 실패")
                return self._get_default_result(material_name, "세션 만료")
            
            # BeautifulSoup으로 페이지 파싱 (XPath보다 빠름)
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 페이지 텍스트 확인 (더 정확한 검사)
            page_text = soup.get_text().lower()
            if "로그인이 필요한 서비스" in page_text or ("로그인" in page_text and "필요" in page_text and "서비스" in page_text):
                self.logger.warning("블루팜코리아: 로그인이 필요한 서비스입니다.")
                
                # 세션 재설정 시도
                try:
                    self.driver.get("https://bluepharmkorea.co.kr/")
                    time.sleep(3)
                    
                    # 로그인 상태 재확인
                    page_source = self.driver.page_source.lower()
                    if "로그아웃" in page_source or "마이페이지" in page_source:
                        self.logger.info("블루팜코리아: 세션 재설정 성공, 다시 검색 시도")
                        # 다시 검색 시도
                        search_success = self._perform_search_xpath(material_name)
                        if search_success:
                            # 페이지 다시 파싱
                            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                            page_text = soup.get_text().lower()
                            if "로그인이 필요한 서비스" in page_text:
                                return self._get_default_result(material_name, "로그인 필요")
                        else:
                            return self._get_default_result(material_name, "검색 실패")
                    else:
                        return self._get_default_result(material_name, "세션 만료")
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 세션 재설정 실패: {e}")
                    return self._get_default_result(material_name, "세션 재설정 실패")
            
            # 상품 목록 찾기 (더 포괄적인 선택자)
            product_selectors = [
                'div[class*="item"]',
                'div[class*="product"]',
                'li[class*="item"]',
                'div[class*="goods"]',
                'tr[class*="item"]',
                '.item',
                '.product',
                'div[class*="list"]',
                'li[class*="list"]',
                'div[class*="search"]',
                'li[class*="search"]',
                'div[class*="result"]',
                'li[class*="result"]',
                'table tr',
                'tbody tr',
                'tr',
                'div[class*="box"]',
                'li[class*="box"]'
            ]
            
            products = []
            for selector in product_selectors:
                products = soup.select(selector)
                if products and len(products) > 1:  # 최소 2개 이상
                    self.logger.info(f"블루팜코리아 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break
            
            # 상품 수 제한 (더 빠른 처리)
            max_products = min(len(products), 50)  # 20개에서 50개로 증가 (더 많은 상품 처리)
            products_to_process = products[:max_products]
            
            # 고속 배치 처리 (병렬 처리 없이 순차 처리로 최적화)
            self.logger.info(f"블루팜코리아 고속 파싱 시작: {max_products}개 상품")
            
            for i, product in enumerate(products_to_process, 1):
                try:
                    # CSS 선택자로 상품명 추출 (고속 최적화)
                    name_selectors = [
                        'div[class*="name"]',
                        'div[class*="title"]',
                        'span[class*="name"]',
                        'span[class*="title"]',
                        'a[class*="name"]',
                        'a[class*="title"]',
                        'h3',
                        'h4',
                        'h5',
                        'strong',
                        'b',
                        'a[href*="product"]',
                        'div[class*="desc"]',
                        'span[class*="desc"]',
                        'div[class*="text"]',
                        'span[class*="text"]',
                        'div[class*="info"]',
                        'span[class*="info"]',
                        'p',
                        'td',
                        'a',
                        'span',
                        'div'
                    ]
                    
                    name = ""
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                break
                    
                    # 상품명이 없으면 전체 텍스트에서 추출
                    if not name:
                        name = product.get_text(strip=True)
                        if name and len(name) > 2:
                            # 불필요한 텍스트 제거
                            name = re.sub(r'\s+', ' ', name)
                            name = name[:100]  # 길이 제한
                    
                    # 가격 추출 (더 포괄적인 선택자)
                    price_selectors = [
                        'div[class*="price"]',
                        'span[class*="price"]',
                        'div[class*="cost"]',
                        'span[class*="cost"]',
                        'div[class*="amount"]',
                        'span[class*="amount"]',
                        'div[class*="won"]',
                        'span[class*="won"]',
                        '.price',
                        '.cost',
                        '.amount',
                        '.won',
                        'strong',
                        'b',
                        'td',
                        'span',
                        'div'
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
                    
                    # 가격이 없으면 전체 텍스트에서 추출
                    if price == 0:
                        price_text = product.get_text(strip=True)
                        price_match = re.search(r'[\d,]+', price_text)
                        if price_match:
                            price = int(price_match.group().replace(',', ''))
                    
                    # 유효한 상품명인지 확인
                    if name and len(name) > 2 and price > 0:
                        # 불필요한 키워드 필터링
                        invalid_keywords = ['로그인', '필요', '서비스', '이용', '주세요', '검색', '결과', '상품', '목록']
                        if not any(keyword in name.lower() for keyword in invalid_keywords):
                            # 링크 추출
                            link = self._extract_link(product, material_name)
                            
                            results.append({
                                'name': name,
                                'price': price,
                                'site': '블루팜코리아',
                                'link': link
                            })
                            self.logger.info(f"블루팜코리아 상품 {i}: {name} - {price:,}원")
                
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 상품 {i} 파싱 실패: {e}")
                    continue
            
            # 결과가 없으면 기본 메시지 추가
            if not results:
                results.append({
                    'name': '검색 결과 없음',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': '검색 결과를 찾을 수 없습니다.'
                })
            
            self.logger.info(f"블루팜코리아 파싱 완료: {len(results)}개 결과")
            return results
            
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
    
    def _parse_bluepharm_results_xpath_optimized(self):
        """블루팜코리아 검색 결과 파싱 (XPath 기반 고속 배치 처리)"""
        results = []
        try:
            # 페이지 텍스트 확인
            page_text = self.driver.page_source.lower()
            if "로그인이 필요한 서비스" in page_text:
                self.logger.warning("블루팜코리아: 로그인이 필요한 서비스입니다.")
                return self._get_default_result(material_name, "로그인 필요")
            
            # XPath로 상품 컨테이너 찾기 (더 정확한 방법)
            product_xpaths = [
                "//div[contains(@class, 'item')]",
                "//div[contains(@class, 'product')]",
                "//li[contains(@class, 'item')]",
                "//div[contains(@class, 'goods')]",
                "//tr[contains(@class, 'item')]",
                "//div[contains(@class, 'list')]",
                "//li[contains(@class, 'list')]",
                "//div[contains(@class, 'search')]",
                "//li[contains(@class, 'search')]",
                "//div[contains(@class, 'result')]",
                "//li[contains(@class, 'result')]",
                "//table//tr",
                "//tbody//tr",
                "//tr",
                "//div[contains(@class, 'box')]",
                "//li[contains(@class, 'box')]"
            ]
            
            products = []
            for xpath in product_xpaths:
                try:
                    products = self.driver.find_elements(By.XPATH, xpath)
                    if products and len(products) > 1:
                        self.logger.info(f"블루팜코리아 상품 컨테이너 찾음: {xpath} - {len(products)}개")
                        break
                except:
                    continue
            
            if not products:
                self.logger.warning("블루팜코리아: 상품 컨테이너를 찾을 수 없습니다.")
                return self._get_default_result(material_name, "상품 없음")
            
            # 상품 수 제한 (고속 처리)
            max_products = min(len(products), 50)
            products_to_process = products[:max_products]
            
            self.logger.info(f"블루팜코리아 XPath 고속 파싱 시작: {max_products}개 상품")
            
            # XPath 기반 고속 배치 처리
            for i, product in enumerate(products_to_process, 1):
                try:
                    # XPath로 상품명 추출 (고속 최적화)
                    name_xpaths = [
                        ".//div[contains(@class, 'name')]",
                        ".//div[contains(@class, 'title')]",
                        ".//span[contains(@class, 'name')]",
                        ".//span[contains(@class, 'title')]",
                        ".//a[contains(@class, 'name')]",
                        ".//a[contains(@class, 'title')]",
                        ".//h3",
                        ".//h4",
                        ".//h5",
                        ".//strong",
                        ".//b",
                        ".//a[contains(@href, 'product')]",
                        ".//div[contains(@class, 'desc')]",
                        ".//span[contains(@class, 'desc')]",
                        ".//div[contains(@class, 'text')]",
                        ".//span[contains(@class, 'text')]",
                        ".//div[contains(@class, 'info')]",
                        ".//span[contains(@class, 'info')]",
                        ".//p",
                        ".//td",
                        ".//a",
                        ".//span",
                        ".//div"
                    ]
                    
                    name = ""
                    for xpath in name_xpaths:
                        try:
                            name_elem = product.find_element(By.XPATH, xpath)
                            name = name_elem.text.strip()
                            if name and len(name) > 2:
                                break
                        except:
                            continue
                    
                    # 상품명이 없으면 전체 텍스트에서 추출
                    if not name:
                        text = product.text.strip()
                        lines = text.split('\n')
                        for line in lines:
                            line = line.strip()
                            if line and len(line) > 3 and len(line) < 100:
                                name = line
                                break
                    
                    # XPath로 가격 추출 (고속 최적화)
                    price_xpaths = [
                        ".//span[contains(@class, 'price')]",
                        ".//div[contains(@class, 'price')]",
                        ".//span[contains(@class, 'cost')]",
                        ".//div[contains(@class, 'cost')]",
                        ".//span[contains(@class, 'amount')]",
                        ".//div[contains(@class, 'amount')]",
                        ".//span[contains(@class, 'won')]",
                        ".//div[contains(@class, 'won')]",
                        ".//strong",
                        ".//b",
                        ".//span",
                        ".//div"
                    ]
                    
                    price = 0
                    for xpath in price_xpaths:
                        try:
                            price_elem = product.find_element(By.XPATH, xpath)
                            price_text = price_elem.text.strip()
                            # 숫자만 추출 (더 관대하게)
                            price_match = re.search(r'[\d,]+', price_text)
                            if price_match and len(price_match.group()) >= 2:
                                try:
                                    price = int(price_match.group().replace(',', ''))
                                    if price > 0:
                                        break
                                except:
                                    continue
                        except:
                            continue
                    
                    if name:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': '블루팜코리아',
                            'note': f'상품 {i}'
                        })
                        # 개별 상품 로그 (10개마다만 출력하여 로그 속도 향상)
                        if i % 10 == 0 or i <= 5:
                            self.logger.info(f"블루팜코리아 상품 {i}: {name} - {price:,}원")
                
                except Exception as e:
                    continue  # 개별 상품 오류는 무시하고 계속 진행
            
            # 최종 결과 요약
            self.logger.info(f"블루팜코리아 XPath 파싱 완료: {len(products)}개 상품 중 {len(results)}개 성공")
            
            return results
            
        except Exception as e:
            self.logger.error(f"블루팜코리아 XPath 파싱 실패: {e}")
            return self._get_default_result(material_name, "XPath 파싱 실패")
    
    def _parse_bluepharm_results_css(self):
        """블루팜코리아 검색 결과 파싱 (CSS 최적화)"""
        results = []
        try:
            # BeautifulSoup으로 페이지 파싱 (CSS 선택자 사용)
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 페이지 텍스트 확인
            page_text = soup.get_text().lower()
            if "로그인이 필요한 서비스" in page_text or "로그인" in page_text and "필요" in page_text:
                self.logger.warning("블루팜코리아: 로그인이 필요한 서비스입니다.")
                return self._get_default_result(material_name, "로그인 필요")
            
            # 상품 목록 찾기 (CSS 선택자 사용)
            product_selectors = [
                'div[class*="item"]',
                'div[class*="product"]',
                'li[class*="item"]',
                'div[class*="goods"]',
                'tr[class*="item"]',
                '.item',
                '.product',
                'div[class*="list"]',
                'li[class*="list"]',
                'div[class*="search"]',
                'li[class*="search"]',
                'div[class*="result"]',
                'li[class*="result"]',
                'table tr',
                'tbody tr',
                'tr',
                'div[class*="box"]',
                'li[class*="box"]'
            ]
            
            products = []
            for selector in product_selectors:
                products = soup.select(selector)
                if products and len(products) > 1:  # 최소 2개 이상
                    self.logger.info(f"블루팜코리아 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break
            
            # 상품 수 제한 (빠른 처리)
            max_products = min(len(products), 15)  # 30개에서 15개로 제한
            products_to_process = products[:max_products]
            
            # 빠른 파싱 (배치 처리 없이)
            for i, product in enumerate(products_to_process, 1):
                try:
                    # CSS 선택자로 상품명 추출
                    name_selectors = [
                        'div[class*="name"]',
                        'div[class*="title"]',
                        'span[class*="name"]',
                        'span[class*="title"]',
                        'a[class*="name"]',
                        'a[class*="title"]',
                        'h3',
                        'h4',
                        'h5',
                        'a[href*="product"]',
                        'div[class*="desc"]',
                        'span[class*="desc"]',
                        'div[class*="text"]',
                        'span[class*="text"]',
                        'div[class*="info"]',
                        'span[class*="info"]',
                        'strong',
                        'b',
                        'p',
                        'td',
                        'a',
                        'span',
                        'div',
                        'em',
                        'i'
                    ]
                    
                    name = ""
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2 and not name.isdigit():
                                # 잘못된 상품명 필터링
                                invalid_names = [
                                    '더보기', '상세보기', '구매하기', '장바구니 담기',
                                    '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                    '닫기', '확인', '취소', '이전', '다음', '처음', '마지막',
                                    '개', '원', '수량', '가격', '상품', '제품', '품목'
                                ]
                                
                                is_invalid = any(invalid in name.lower() for invalid in invalid_names)
                                if not is_invalid:
                                    break
                    
                    # CSS 선택자로 가격 추출
                    price_selectors = [
                        'span[class*="price"]',
                        'div[class*="price"]',
                        'span[class*="cost"]',
                        'div[class*="cost"]',
                        'span[class*="amount"]',
                        'div[class*="amount"]',
                        'span[class*="won"]',
                        'div[class*="won"]',
                        'strong',
                        'b',
                        'em',
                        'i',
                        'span',
                        'div'
                    ]
                    
                    price = 0
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            # 숫자만 추출
                            price_match = re.search(r'[\d,]+', price_text)
                            if price_match and len(price_match.group()) >= 2:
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
                            'site': '블루팜코리아',
                            'note': f'CSS 파싱 {i}'
                        })
                        # 개별 상품 로그 (빠른 처리)
                        self.logger.info(f"블루팜코리아 상품 {i}: {name} - {price:,}원")
                
                except Exception as e:
                    continue  # 개별 상품 오류는 무시하고 계속 진행
            
            # 최종 결과 요약
            self.logger.info(f"블루팜코리아 총 {len(products)}개 상품 중 {len(results)}개 파싱 성공")
            
        except Exception as e:
            self.logger.error(f"블루팜코리아 CSS 파싱 실패: {e}")
        
        return results
    
    def _parse_bluepharm_results_css_fast(self, material_name):
        """블루팜코리아 검색 결과 파싱 (CSS 고속 최적화) - 세션 재검증 강화"""
        results = []
        try:
            # 1. 페이지 리로드 및 세션 재검증
            self.logger.info(f"블루팜코리아 파싱 전 페이지 리로드 및 세션 재검증 - {material_name}")
            self.driver.refresh()
            time.sleep(3)
            
            # 2. 로그인 상태 재확인
            page_source = self.driver.page_source.lower()
            if "로그아웃" not in page_source and "마이페이지" not in page_source:
                self.logger.warning("블루팜코리아: 파싱 전 로그인 상태 확인 실패, 재로그인 시도")
                login_success = self._perform_actual_login()
                if not login_success:
                    self.logger.error("블루팜코리아 파싱 전 재로그인 실패")
                    return self._get_default_result(material_name, "로그인 필요")
        
            # 재로그인 후 검색 페이지로 다시 이동
            from urllib.parse import quote
            encoded_material = quote(material_name)
            search_url = f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={encoded_material}"
            self.driver.get(search_url)
            time.sleep(5)
        
            # 3. BeautifulSoup으로 페이지 파싱 (CSS 선택자 사용)
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 4. 페이지 텍스트 확인 (로그인 필요 메시지 체크)
            page_text = soup.get_text().lower()
            if "로그인이 필요한 서비스" in page_text or ("로그인" in page_text and "필요" in page_text):
                self.logger.warning("블루팜코리아: 로그인이 필요한 서비스입니다.")
                
                # 마지막 시도: 세션 완전 재설정
                self.logger.info("블루팜코리아: 세션 완전 재설정 시도")
                self.driver.delete_all_cookies()
                time.sleep(2)
                
                login_success = self._perform_actual_login()
                if not login_success:
                    return self._get_default_result(material_name, "로그인 필요")
                
                # 재로그인 후 검색 페이지로 다시 이동
                from urllib.parse import quote
                encoded_material = quote(material_name)
                search_url = f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={encoded_material}"
                self.driver.get(search_url)
                time.sleep(5)
                
                # 재파싱
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                page_text = soup.get_text().lower()
                if "로그인이 필요한 서비스" in page_text:
                    return self._get_default_result(material_name, "로그인 필요")

            # 5. 상품 목록 찾기 (CSS 선택자 사용) - 더 포괄적인 선택자 추가
            product_selectors = [
                # 블루팜코리아 실제 상품 컨테이너 (div[id^="item_"])
                'div[id^="item_"]',
                # 상품 링크가 있는 요소들
                'div:has(a.upper_link.p_link)',
                'div:has(a[href*="product"])',
                'div:has(a[href*="pcode"])',
                # 기존 선택자들 (폴백용)
                'div[class*="product-item"]',
                'div[class*="goods-item"]',
                'li[class*="product-item"]',
                'li[class*="goods-item"]',
                'div[class*="item"][class*="product"]',
                'div[class*="item"][class*="goods"]',
                'li[class*="item"][class*="product"]',
                'li[class*="item"][class*="goods"]',
                # 상품 링크가 있는 요소들
                'div:has(a[href*="product"])',
                'li:has(a[href*="product"])',
                'div:has(a[href*="goods"])',
                'li:has(a[href*="goods"])',
                # 테이블 형태 상품
                'tr:has(td a[href*="product"])',
                'tr:has(td a[href*="goods"])',
                # 일반적인 상품 컨테이너
                'div[class*="item"]:not([class*="header"]):not([class*="nav"]):not([class*="menu"])',
                'li[class*="item"]:not([class*="header"]):not([class*="nav"]):not([class*="menu"])',
                'div[class*="product"]:not([class*="header"]):not([class*="nav"]):not([class*="menu"])',
                'li[class*="product"]:not([class*="header"]):not([class*="nav"]):not([class*="menu"])',
                # 더 일반적인 선택자들
                'div[class*="list"]',
                'li[class*="list"]',
                'div[class*="search"]',
                'li[class*="search"]',
                'div[class*="result"]',
                'li[class*="result"]',
                # 테이블 형태
                'table tr',
                'tbody tr',
                'tr',
                # 모든 링크가 있는 div
                'div:has(a)',
                'li:has(a)'
            ]
            
            products = []
            for selector in product_selectors:
                products = soup.select(selector)
                if products and len(products) > 1:  # 최소 2개 이상
                    self.logger.info(f"블루팜코리아 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break
            
            # 6. 상품 수 제한 (빠른 처리)
            max_products = min(len(products), 30)  # 15개에서 30개로 증가
            products_to_process = products[:max_products]
            
            # 7. 빠른 파싱 (배치 처리 없이)
            for i, product in enumerate(products_to_process, 1):
                try:
                    # CSS 선택자로 상품명 추출 (더 포괄적인 선택자)
                    name_selectors = [
                        # 블루팜코리아 실제 상품명 선택자
                        'a.upper_link.p_link[title]',  # title 속성에서 상품명 추출
                        'a[href*="product"][title]',
                        'a[href*="pcode"][title]',
                        # 기존 선택자들 (폴백용)
                        'div[class*="name"]',
                        'div[class*="title"]',
                        'span[class*="name"]',
                        'span[class*="title"]',
                        'a[class*="name"]',
                        'a[class*="title"]',
                        'h3',
                        'h4',
                        'h5',
                        'a[href*="product"]',
                        'div[class*="desc"]',
                        'span[class*="desc"]',
                        'div[class*="text"]',
                        'span[class*="text"]',
                        'a',
                        'strong',
                        'b',
                        'em',
                        'i',
                        'p',
                        'td',
                        'span',
                        'div'
                    ]
                    
                    product_name = None
                    for name_selector in name_selectors:
                        name_elem = product.select_one(name_selector)
                        if name_elem:
                            # title 속성이 있으면 우선 사용
                            if name_selector.endswith('[title]') and name_elem.get('title'):
                                product_name = name_elem.get('title').strip()
                            else:
                                product_name = name_elem.get_text(strip=True)
                            
                            if product_name and len(product_name) > 2:
                                # 유효하지 않은 상품명 필터링
                                invalid_names = [
                                    '더보기', '상세보기', '구매하기', '장바구니 담기',
                                    '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                    '닫기', '확인', '취소', '이전', '다음', '처음', '마지막',
                                    '개', '원', '수량', '가격', '상품', '제품', '품목'
                                ]
                                
                                is_invalid = any(invalid in product_name.lower() for invalid in invalid_names)
                                if not is_invalid:
                                    break
                    
                    # 상품명이 없으면 전체 텍스트에서 추출
                    if not product_name:
                        full_text = product.get_text(strip=True)
                        lines = full_text.split('\n')
                        for line in lines:
                            line = line.strip()
                            if line and len(line) > 3 and len(line) < 100:
                                # 숫자만으로 구성된 텍스트 제외
                                if not line.replace(',', '').replace('.', '').isdigit():
                                    product_name = line
                                    break
                    
                    if not product_name:
                        continue
                
                    # 가격 추출 (CSS 선택자) - 더 정확한 가격 추출
                    price_selectors = [
                        # 블루팜코리아 특화 가격 선택자
                        'span[class*="price"]',
                        'div[class*="price"]',
                        'span[class*="cost"]',
                        'div[class*="cost"]',
                        'span[class*="amount"]',
                        'div[class*="amount"]',
                        'span[class*="won"]',
                        'div[class*="won"]',
                        'span[class*="money"]',
                        'div[class*="money"]',
                        'span[class*="value"]',
                        'div[class*="value"]',
                        # 가격 관련 클래스
                        '.price',
                        '.cost',
                        '.amount',
                        '.won',
                        '.money',
                        '.value',
                        # 추가 가격 관련 선택자
                        '.price-info',
                        '.price-detail',
                        '.price-current',
                        '.price-sale',
                        '.price-original',
                        '.price-member',
                        '.price-nonmember',
                        '.price-discount',
                        '.price-final',
                        '.price-total',
                        '.price-sum',
                        '.price-result',
                        '.price-display',
                        '.price-show',
                        '.price-visible',
                        '.price-main',
                        '.price-primary',
                        '.price-secondary',
                        '.price-extra',
                        '.price-additional',
                        # 일반적인 텍스트 요소
                        'strong',
                        'span',
                        'div',
                        'b',
                        'em',
                        'i',
                        'p'
                    ]
                    
                    price_found = False
                    price_num = 0
                    
                    # 1. 먼저 상세페이지에서 가격 추출 시도
                    link_elem = product.select_one('a')
                    if link_elem and 'href' in link_elem.attrs:
                        detail_link = link_elem['href']
                        if detail_link and not detail_link.startswith('http'):
                            if detail_link.startswith('/'):
                                detail_link = "https://bluepharmkorea.co.kr" + detail_link
                            else:
                                detail_link = "https://bluepharmkorea.co.kr/" + detail_link
                        
                        # 상세페이지에서 가격 추출
                        detail_price = self._extract_price_from_detail(detail_link)
                        if detail_price > 0:
                            price_num = detail_price
                            price_found = True
                            self.logger.info(f"블루팜코리아 상세페이지에서 가격 추출: {price_num}원")
                    
                    # 2. 상세페이지에서 가격을 찾지 못한 경우 리스트 페이지에서 추출
                    if not price_found:
                        for selector in price_selectors:
                            price_elem = product.select_one(selector)
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                
                                # 원이 포함된 가격 패턴 찾기
                                price_match = re.search(r'([\d,]+)\s*원', price_text)
                                if price_match:
                                    try:
                                        price = int(price_match.group(1).replace(',', ''))
                                        # 가격 검증: 최소 1,000원 이상
                                        if price >= 1000:
                                            # 가격 키워드 검증 (가격 관련 텍스트가 포함된 경우만)
                                            price_keywords = ['원', '가격', '금액', 'cost', 'price', 'amount', 'won', '특가', '할인', '회원가', '판매가', '정가']
                                            if any(keyword in price_text.lower() for keyword in price_keywords):
                                                price_num = price
                                                price_found = True
                                                self.logger.info(f"블루팜코리아 {selector}에서 가격 추출: {price_num}원")
                                                break
                                    except:
                                        continue
                                
                                # 원이 없는 경우에도 숫자 패턴 확인 (더 엄격하게)
                                if not price_found:
                                    # 4자리 이상의 숫자만 가격으로 간주
                                    number_match = re.search(r'([\d,]{4,})', price_text)
                                    if number_match:
                                        try:
                                            price = int(number_match.group(1).replace(',', ''))
                                            # 가격 검증: 1,000원 ~ 1,000,000원 범위
                                            if 1000 <= price <= 1000000:
                                                # 가격 키워드 검증 강화
                                                price_keywords = ['원', '가격', '금액', 'cost', 'price', 'amount', 'won', '특가', '할인', '회원가', '판매가', '정가', '결제', '구매', '주문']
                                                if any(keyword in price_text.lower() for keyword in price_keywords):
                                                    price_num = price
                                                    price_found = True
                                                    self.logger.info(f"블루팜코리아 {selector}에서 숫자 가격 추출: {price_num}원")
                                                    break
                                        except:
                                            continue
                    
                    # 이미지 URL 추출 (블루팜코리아 특화) - 개선된 버전
                    image = ""
                    img_selectors = [
                        'img[src*="product"]',  # 상품 이미지
                        'img[src*="goods"]',    # 상품 이미지
                        'img[src*="item"]',     # 상품 이미지
                        'img[src*="upload"]',   # 업로드된 이미지
                        'img[src*="data"]',     # 데이터 이미지
                        'img:not([src*="blank"])',  # blank.gif가 아닌 이미지
                        'img'  # 모든 이미지 (마지막 시도)
                    ]
                    
                    for selector in img_selectors:
                        img_elem = product.select_one(selector)
                        if img_elem and 'src' in img_elem.attrs:
                            image = img_elem['src']
                            # blank.gif나 빈 이미지 제외
                            if (image and 
                                not image.endswith('blank.gif') and 
                                not image.endswith('blank.png') and
                                'blank' not in image.lower() and
                                len(image) > 10):  # 최소 길이 확인
                                
                                if not image.startswith('http'):
                                    image = f"https://bluepharmkorea.co.kr{image}"
                                break
                    
                    if price_found:
                        results.append({
                            'name': product_name,
                            'price': price_num,
                            'site': '블루팜코리아',
                            'note': f'CSS 고속 파싱 {i}',
                            'image': image
                        })
                        # 개별 상품 로그 (빠른 처리)
                        self.logger.info(f"블루팜코리아 상품 {i}: {product_name} - {price_num:,}원")
                
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 상품 {i} 파싱 실패: {e}")
                    continue
            
            # 결과가 없으면 기본 메시지 추가
            if not results:
                results.append({
                    'name': f'"{material_name}" 검색 결과 없음',
                    'price': 0,
                    'link': '',
                    'site': '블루팜코리아',
                    'source': 'bluepharm',
                    'search_keyword': material_name,
                    'note': f'"{material_name}"에 대한 검색 결과를 찾을 수 없습니다.'
                })
            
            self.logger.info(f"블루팜코리아 CSS 고속 파싱 완료: {len(results)}개 상품")
            return results
        
        except Exception as e:
            self.logger.error(f"블루팜코리아 CSS 고속 파싱 실패: {e}")
            return self._get_default_result(material_name, f"파싱 실패: {e}")

    def _get_default_result(self, material_name, error_message):
        """기본 결과 반환 (블루팜코리아 검색 제한 안내)"""
        return [{
            'name': f'"{material_name}" 검색 결과',
            'price': 0,
            'site': '블루팜코리아',
            'source': 'bluepharm',
            'note': f'블루팜코리아는 검색 기능에 별도 인증이 필요합니다. {error_message}'
        }]

    def _extract_link(self, product, material_name=""):
        """상품 컨테이너에서 상세 페이지 링크를 추출하는 메서드"""
        link_selectors = [
            'a.upper_link.p_link',
            'a[href*="product"]',
            'a[href*="pcode"]',
            'a[href*="goods"]',
            'a[href*="item"]',
            'a[href*="detail"]',
            'a[href*="view"]',
            'a[href*="info"]',
            'a[href*="prd"]',
            'a[href*="prod"]',
            'a[href*="goods_view"]',
            'a[href*="product_view"]',
            'a[href*="item_view"]',
            'a[href*="detail_view"]',
            'a[href*="prd_view"]',
            'a[href*="prod_view"]',
            'a'
        ]
        
        for selector in link_selectors:
            link_elem = product.select_one(selector)
            if link_elem and link_elem.get('href'):
                link = link_elem.get('href')
                # 상품 상세 페이지 링크인지 확인 (검색 페이지나 메인 페이지 링크 제외)
                if link and not any(exclude in link.lower() for exclude in ['search', 'list', 'category', 'main', 'index', 'home']):
                    if not link.startswith('http'):
                        link = f"https://bluepharmkorea.co.kr{link}"
                    return link
        
        # 링크가 없는 경우 검색 결과 페이지 링크 제공
        if material_name:
            from urllib.parse import quote
            return f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={quote(material_name)}"
        return "링크 정보 없음"

    def _extract_price_from_detail(self, url):
        """상세 페이지에서 가격을 추출하는 메서드"""
        try:
            # 현재 페이지 URL 저장
            current_url = self.driver.current_url
            
            # 상세 페이지로 이동
            self.driver.get(url)
            time.sleep(2)  # 페이지 로딩 대기
            
            # BeautifulSoup으로 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 1. 원이 포함된 가격 패턴 찾기
            price_selectors = [
                'span[class*="price"]',
                'div[class*="price"]',
                'span[class*="cost"]',
                'div[class*="cost"]',
                'span[class*="amount"]',
                'div[class*="amount"]',
                'span[class*="won"]',
                'div[class*="won"]',
                'span[class*="money"]',
                'div[class*="money"]',
                'span[class*="value"]',
                'div[class*="value"]',
                '.price',
                '.cost',
                '.amount',
                '.won',
                '.money',
                '.value',
                # 추가 가격 관련 선택자
                '.price-info',
                '.price-detail',
                '.price-current',
                '.price-sale',
                '.price-original',
                '.price-member',
                '.price-nonmember',
                '.price-discount',
                '.price-final',
                '.price-total',
                '.price-sum',
                '.price-result',
                '.price-display',
                '.price-show',
                '.price-visible',
                '.price-main',
                '.price-primary',
                '.price-secondary',
                '.price-extra',
                '.price-additional',
                'strong',
                'span',
                'div',
                'b',
                'em',
                'i',
                'p'
            ]
            
            for selector in price_selectors:
                price_elem = soup.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    
                    # 원이 포함된 가격 패턴 찾기
                    price_match = re.search(r'([\d,]+)\s*원', price_text)
                    if price_match:
                        try:
                            price = int(price_match.group(1).replace(',', ''))
                            # 가격 검증: 최소 1,000원 이상
                            if price >= 1000:
                                # 가격 키워드 검증
                                price_keywords = ['원', '가격', '금액', 'cost', 'price', 'amount', 'won', '특가', '할인', '회원가', '판매가', '정가']
                                if any(keyword in price_text.lower() for keyword in price_keywords):
                                    self.logger.info(f"블루팜코리아 상세페이지 {selector}에서 가격 추출: {price}원")
                                    return price
                        except:
                            continue
                    
                    # 원이 없는 경우에도 숫자 패턴 확인 (더 엄격하게)
                    number_match = re.search(r'([\d,]{4,})', price_text)
                    if number_match:
                        try:
                            price = int(number_match.group(1).replace(',', ''))
                            # 가격 검증: 1,000원 ~ 1,000,000원 범위
                            if 1000 <= price <= 1000000:
                                # 가격 키워드 검증 강화
                                price_keywords = ['원', '가격', '금액', 'cost', 'price', 'amount', 'won', '특가', '할인', '회원가', '판매가', '정가', '결제', '구매', '주문']
                                if any(keyword in price_text.lower() for keyword in price_keywords):
                                    self.logger.info(f"블루팜코리아 상세페이지 {selector}에서 숫자 가격 추출: {price}원")
                                    return price
                        except:
                            continue
            
            # 2. 전체 텍스트에서 가격 찾기 (마지막 수단)
            page_text = soup.get_text()
            
            # 원이 포함된 가격 패턴
            price_match = re.search(r'([\d,]+)\s*원', page_text)
            if price_match:
                try:
                    price = int(price_match.group(1).replace(',', ''))
                    if 1000 <= price <= 1000000:
                        self.logger.info(f"블루팜코리아 상세페이지 전체 텍스트에서 가격 추출: {price}원")
                        return price
                except:
                    pass
            
            # 숫자 + 콤마 패턴 (원이 없지만 가격으로 보이는 경우)
            price_match = re.search(r'([\d,]{4,})', page_text)
            if price_match:
                try:
                    price = int(price_match.group(1).replace(',', ''))
                    if 1000 <= price <= 1000000:
                        # 가격 키워드가 있는지 확인
                        price_keywords = ['원', '가격', '금액', 'cost', 'price', 'amount', 'won', '특가', '할인', '회원가', '정가']
                        if any(keyword in page_text.lower() for keyword in price_keywords):
                            self.logger.info(f"블루팜코리아 상세페이지 전체 텍스트에서 숫자 가격 추출: {price}원")
                            return price
                except:
                    pass
            
            # 원래 페이지로 복귀
            self.driver.get(current_url)
            time.sleep(1)
            
            return 0
            
        except Exception as e:
            self.logger.warning(f"블루팜코리아 상세페이지 가격 추출 실패: {e}")
            # 원래 페이지로 복귀 시도
            try:
                self.driver.get(current_url)
                time.sleep(1)
            except:
                pass
            return 0

def test_bluepharm_xpath_speed():
    """블루팜코리아 XPath 속도 테스트"""
    scraper = BluepharmUltraFastScraper()
    
    if not scraper.driver:
        print("WebDriver 초기화 실패")
        return
    
    test_materials = ['글러브', '마스크', '치과용']
    
    try:
        for material in test_materials:
            print(f"\n=== {material} XPath 검색 테스트 ===")
            start_time = time.time()
            results = scraper.search_material(material)
            end_time = time.time()
            
            print(f"검색 시간: {end_time - start_time:.2f}초")
            print(f"결과 수: {len(results)}")
            for result in results:
                # 가격이 숫자인 경우와 문자열인 경우를 구분하여 처리
                price = result.get('price', 0)
                if isinstance(price, (int, float)) and price > 0:
                    price_str = f"{price:,}원"
                else:
                    price_str = str(price) if price else "가격 정보 없음"
                
                note = result.get('note', '')
                print(f"  - {result['name']} ({price_str}) - {note}")
    finally:
        scraper.close()

if __name__ == "__main__":
    test_bluepharm_xpath_speed() 