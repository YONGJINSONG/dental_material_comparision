#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
쿠키 자동 추출 도구
브라우저에서 로그인 후 쿠키를 자동으로 추출하여 설정 파일에 저장
"""

import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
import logging
import os

class CookieExtractor:
    """쿠키 자동 추출 클래스"""
    
    def __init__(self):
        self.logger = self._setup_logging()
        self.driver = None
        self.cookies = {}
        self.credentials = self._load_credentials()
        
    def _setup_logging(self):
        """로깅 설정"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)
    
    def _setup_driver(self):
        """브라우저 설정"""
        try:
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--window-size=1200,800')
            
            self.driver = webdriver.Edge(options=options)
            self.driver.implicitly_wait(10)
            self.logger.info("브라우저 초기화 성공")
            return True
        except Exception as e:
            self.logger.error(f"브라우저 초기화 실패: {e}")
            return False
    
    def _load_credentials(self):
        """로그인 정보 로드"""
        try:
            if os.path.exists('login_credentials.json'):
                with open('login_credentials.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.warning(f"로그인 정보 로드 실패: {e}")
        return {}
    
    def extract_denall_cookie(self):
        """덴올 쿠키 추출 (자동 로그인 지원)"""
        try:
            self.logger.info("=== 덴올 쿠키 추출 시작 ===")
            self.driver.get("https://mall.denall.com")
            time.sleep(3)
            cred = self.credentials.get('denall', {})
            if cred.get('enabled') and cred.get('username') and cred.get('password'):
                # 자동 로그인 시도
                self.logger.info("덴올 자동 로그인 시도...")
                self.driver.get(cred.get('login_url', 'https://member.denall.com/idp/login?channel-id=DenALL&lang=ko&opener-domain=https://mall.denall.com/'))
                time.sleep(3)
                try:
                    # 덴올 SSO 로그인 폼 필드 찾기 (여러 가능성 시도)
                    username_field = None
                    password_field = None
                    
                    # 사용자명 필드 찾기 (여러 선택자 시도)
                    username_selectors = [
                        "input[name='username']",
                        "input[name='id']", 
                        "input[name='user_id']",
                        "input[name='login_id']",
                        "input[name='email']",
                        "input[type='text']",
                        "input[placeholder*='아이디']",
                        "input[placeholder*='ID']",
                        "input[placeholder*='로그인']",
                        #"username", #id", "#user_id", "#login_id"
                    ]
                    
                    for selector in username_selectors:
                        try:
                            username_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if username_field.is_displayed() and username_field.is_enabled():
                                self.logger.info(f"덴올 사용자명 필드 찾음: {selector}")
                                break
                        except:
                            continue
                    
                    # 비밀번호 필드 찾기
                    password_selectors = [
                        "input[name='password']",
                        "input[name='pw']",
                        "input[name='pass']",
                        "input[type='password']",
                        "input[placeholder*='비밀번호']",
                        "input[placeholder*='Password']",
                        #"password",                    
                    ]
                    
                    for selector in password_selectors:
                        try:
                            password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if password_field.is_displayed() and password_field.is_enabled():
                                self.logger.info(f"덴올 비밀번호 필드 찾음: {selector}")
                                break
                        except:
                            continue
                    
                    if username_field and password_field:
                        # 로그인 정보 입력
                        username_field.clear()
                        username_field.send_keys(cred['username'])
                        time.sleep(1)
                        password_field.clear()
                        password_field.send_keys(cred['password'])
                        time.sleep(1)
                        
                        # 로그인 버튼 클릭 (여러 방법 시도)
                        login_clicked = False
                        
                        # 1. JavaScript 함수 호출 시도
                        try:
                            self.driver.execute_script("$.Login()")
                            login_clicked = True
                            self.logger.info("덴올 JavaScript 로그인 함수 호출")
                        except:
                            pass
                        
                        # 2. 버튼 클릭 시도
                        if not login_clicked:
                            submit_selectors = [
                                "button[type='submit']",
                                "input[type='submit']",
                                "button:contains('로그인')",
                                "input[value*='로그인']",
                                ".btn_login"
                            ]
                            for selector in submit_selectors:
                                try:
                                    submit_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                                    if submit_btn.is_displayed() and submit_btn.is_enabled():
                                        submit_btn.click()
                                        login_clicked = True
                                        self.logger.info(f"덴올 로그인 버튼 클릭: {selector}")
                                        break
                                except:
                                    continue
                        
                        # 3. Enter 키로 로그인 시도
                        if not login_clicked:
                            from selenium.webdriver.common.keys import Keys
                            password_field.send_keys(Keys.RETURN)
                            self.logger.info("덴올 Enter 키로 로그인 시도")
                        
                        time.sleep(5)
                        
                        # 알림 처리
                        try:
                            alert = self.driver.switch_to.alert
                            alert.accept()
                            time.sleep(1)
                        except:
                            pass
                            
                        # 로그인 성공 확인
                        if "로그인" in self.driver.page_source.lower() or "login" in self.driver.page_source.lower():
                            self.logger.warning("덴올 로그인 실패 - 다시 시도")
                            # 메인 페이지로 이동하여 다시 시도
                            self.driver.get("https://mall.denall.com")
                            time.sleep(2)
                    else:
                        self.logger.warning("덴올 로그인 폼 필드를 찾을 수 없음")
                        
                except Exception as e:
                    self.logger.warning(f"덴올 자동 로그인 입력 실패: {e}")
            else:
                print("\n🔑 덴올 로그인을 진행해주세요.")
                print("1. 브라우저에서 덴올에 로그인하세요.")
                print("2. 로그인이 완료되면 아무 키나 눌러주세요.")
                input("로그인 완료 후 Enter 키를 눌러주세요...")
            # 쿠키 추출
            cookies = self.driver.get_cookies()
            for cookie in cookies:
                if cookie['name'] == 'JSESSIONID':
                    self.cookies['denall_jsessionid'] = cookie['value']
                    self.logger.info(f"덴올 JSESSIONID 추출 성공: {cookie['value'][:20]}...")
                    return True
            self.logger.warning("덴올 JSESSIONID를 찾을 수 없습니다.")
            return False
        except Exception as e:
            self.logger.error(f"덴올 쿠키 추출 실패: {e}")
            return False
    
    def extract_bluepharm_cookie(self):
        """블루팜코리아 쿠키 추출 (자동 로그인 지원)"""
        try:
            self.logger.info("=== 블루팜코리아 쿠키 추출 시작 ===")
            self.driver.get("https://bluepharmkorea.co.kr")
            time.sleep(3)
            cred = self.credentials.get('bluepharm', {})
            if cred.get('enabled') and cred.get('username') and cred.get('password'):
                self.logger.info("블루팜코리아 자동 로그인 시도...")
                self.driver.get(cred.get('login_url', 'https://bluepharmkorea.co.kr/member/login.php'))
                time.sleep(2)
                try:
                    # 블루팜코리아의 실제 로그인 폼 필드명 사용
                    self.driver.find_element(By.NAME, 'login_id').send_keys(cred['username'])
                    self.driver.find_element(By.NAME, 'login_password').send_keys(cred['password'])
                    
                    # 로그인 버튼 클릭
                    submit_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                    for button in submit_buttons:
                        if button.text.strip() == "로그인":
                            button.click()
                            time.sleep(3)
                            break
                    
                    # 알림 처리
                    try:
                        alert = self.driver.switch_to.alert
                        alert.accept()
                        time.sleep(1)
                    except:
                        pass
                        
                    # 로그인 성공 확인
                    if "로그인" in self.driver.page_source.lower() or "login" in self.driver.page_source.lower():
                        self.logger.warning("블루팜코리아 로그인 실패 - 다시 시도")
                        # 메인 페이지로 이동하여 다시 시도
                        self.driver.get("https://bluepharmkorea.co.kr")
                        time.sleep(2)
                        
                except Exception as e:
                    self.logger.warning(f"블루팜코리아 자동 로그인 입력 실패: {e}")
            else:
                print("\n🔑 블루팜코리아 로그인을 진행해주세요.")
                print("1. 브라우저에서 블루팜코리아에 로그인하세요.")
                print("2. 로그인이 완료되면 아무 키나 눌러주세요.")
                input("로그인 완료 후 Enter 키를 눌러주세요...")
            cookies = self.driver.get_cookies()
            for cookie in cookies:
                if cookie['name'] == 'PHPSESSID':
                    self.cookies['bluepharm_phpsessid'] = cookie['value']
                    self.logger.info(f"블루팜코리아 PHPSESSID 추출 성공: {cookie['value'][:20]}...")
                    return True
            self.logger.warning("블루팜코리아 PHPSESSID를 찾을 수 없습니다.")
            return False
        except Exception as e:
            self.logger.error(f"블루팜코리아 쿠키 추출 실패: {e}")
            return False
    
    def extract_medicommall_cookie(self):
        """메디컴몰 쿠키 추출 (자동 로그인 지원)"""
        try:
            self.logger.info("=== 메디컴몰 쿠키 추출 시작 ===")
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(3)
            cred = self.credentials.get('medicommall', {})
            if cred.get('enabled') and cred.get('username') and cred.get('password'):
                self.logger.info("메디컴몰 자동 로그인 시도...")
                self.driver.get(cred.get('login_url', 'https://www.medicommall.co.kr/member/login.php'))
                time.sleep(2)
                try:
                    # 메디컴몰의 실제 로그인 폼 필드명 사용
                    self.driver.find_element(By.NAME, 'loginId').send_keys(cred['username'])
                    self.driver.find_element(By.NAME, 'loginPwd').send_keys(cred['password'])
                    
                    # 로그인 버튼 클릭
                    submit_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                    for button in submit_buttons:
                        if button.is_displayed() and button.is_enabled():
                            button.click()
                            time.sleep(3)
                            break
                    
                    # 알림 처리
                    try:
                        alert = self.driver.switch_to.alert
                        alert.accept()
                        time.sleep(1)
                    except:
                        pass
                        
                    # 로그인 성공 확인
                    if "로그인" in self.driver.page_source.lower() or "login" in self.driver.page_source.lower():
                        self.logger.warning("메디컴몰 로그인 실패 - 다시 시도")
                        # 메인 페이지로 이동하여 다시 시도
                        self.driver.get("https://www.medicommall.co.kr")
                        time.sleep(2)
                        
                except Exception as e:
                    self.logger.warning(f"메디컴몰 자동 로그인 입력 실패: {e}")
            else:
                print("\n🔑 메디컴몰 로그인을 진행해주세요.")
                print("1. 브라우저에서 메디컴몰에 로그인하세요.")
                print("2. 로그인이 완료되면 아무 키나 눌러주세요.")
                input("로그인 완료 후 Enter 키를 눌러주세요...")
            cookies = self.driver.get_cookies()
            for cookie in cookies:
                if cookie['name'] == 'GD5SESSID':
                    self.cookies['medicommall_gd5sessid'] = cookie['value']
                    self.logger.info(f"메디컴몰 GD5SESSID 추출 성공: {cookie['value'][:20]}...")
                    return True
            self.logger.warning("메디컴몰 GD5SESSID를 찾을 수 없습니다.")
            return False
        except Exception as e:
            self.logger.error(f"메디컴몰 쿠키 추출 실패: {e}")
            return False
    
    def save_cookies(self):
        """쿠키를 파일에 저장"""
        try:
            # 기존 쿠키 파일 로드 (있는 경우)
            try:
                with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                    existing_cookies = json.load(f)
            except:
                existing_cookies = {}
            
            # 새로운 쿠키와 병합
            existing_cookies.update(self.cookies)
            
            # 파일에 저장
            with open('cookie_settings.json', 'w', encoding='utf-8') as f:
                json.dump(existing_cookies, f, indent=2, ensure_ascii=False)
            
            self.logger.info("쿠키 설정 파일 저장 완료: cookie_settings.json")
            return True
            
        except Exception as e:
            self.logger.error(f"쿠키 저장 실패: {e}")
            return False
    
    def close(self):
        """브라우저 종료"""
        if self.driver:
            self.driver.quit()
    
    def run(self):
        """쿠키 추출 실행"""
        print("🍪 치과 재료 사이트 쿠키 자동 추출 도구")
        print("=" * 50)
        
        if not self._setup_driver():
            print("❌ 브라우저 초기화 실패")
            return
        
        try:
            sites = [
                ("덴올", self.extract_denall_cookie),
                ("블루팜코리아", self.extract_bluepharm_cookie),
                ("메디컴몰", self.extract_medicommall_cookie)
            ]
            
            print("\n📋 추출할 사이트를 선택하세요:")
            print("1. 모든 사이트")
            print("2. 덴올만")
            print("3. 블루팜코리아만")
            print("4. 메디컴몰만")
            
            choice = input("\n선택 (1-4): ").strip()
            
            if choice == "1":
                # 모든 사이트
                for site_name, extract_func in sites:
                    print(f"\n--- {site_name} 쿠키 추출 ---")
                    extract_func()
                    
            elif choice == "2":
                self.extract_denall_cookie()
            elif choice == "3":
                self.extract_bluepharm_cookie()
            elif choice == "4":
                self.extract_medicommall_cookie()
            else:
                print("❌ 잘못된 선택입니다.")
                return
            
            # 쿠키 저장
            if self.cookies:
                if self.save_cookies():
                    print("\n✅ 쿠키 추출 및 저장 완료!")
                    print("📁 저장 위치: cookie_settings.json")
                    print("\n추출된 쿠키:")
                    for key, value in self.cookies.items():
                        print(f"  - {key}: {value[:20]}...")
                else:
                    print("❌ 쿠키 저장 실패")
            else:
                print("⚠️ 추출된 쿠키가 없습니다.")
                
        except KeyboardInterrupt:
            print("\n\n⏹️ 사용자에 의해 중단되었습니다.")
        except Exception as e:
            print(f"\n❌ 오류 발생: {e}")
        finally:
            self.close()

def main():
    """메인 함수"""
    extractor = CookieExtractor()
    extractor.run()

if __name__ == "__main__":
    main()