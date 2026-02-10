#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
로그인 상태 확인 도구
현재 설정된 쿠키의 유효성을 확인하고 로그인 상태를 체크
"""

import json
import time
import requests
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
import logging

class LoginStatusChecker:
    """로그인 상태 확인 클래스"""
    
    def __init__(self):
        self.logger = self._setup_logging()
        self.driver = None
        self.cookies = self._load_cookies()
        
    def _setup_logging(self):
        """로깅 설정"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)
    
    def _load_cookies(self):
        """쿠키 설정 로드"""
        try:
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                self.logger.info("쿠키 설정 파일 로드 성공")
                return cookies
        except Exception as e:
            self.logger.warning(f"쿠키 설정 파일 로드 실패: {e}")
            return {}
    
    def _setup_driver(self):
        """브라우저 설정"""
        try:
            options = Options()
            options.add_argument('--headless')  # 백그라운드 실행
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--window-size=1200,800')
            
            self.driver = webdriver.Edge(options=options)
            self.driver.implicitly_wait(5)
            self.logger.info("브라우저 초기화 성공")
            return True
        except Exception as e:
            self.logger.error(f"브라우저 초기화 실패: {e}")
            return False
    
    def check_denall_login(self):
        """덴올 로그인 상태 확인"""
        try:
            if 'denall_jsessionid' not in self.cookies:
                return False, "쿠키 정보 없음"
            
            # 덴올 사이트 접속
            self.driver.get("https://mall.denall.com")
            time.sleep(2)
            
            # 쿠키 설정
            self.driver.delete_all_cookies()
            self.driver.add_cookie({
                'name': 'JSESSIONID',
                'value': self.cookies['denall_jsessionid'],
                'domain': 'mall.denall.com',
                'path': '/'
            })
            
            # 페이지 새로고침
            self.driver.refresh()
            time.sleep(3)
            
            # 로그인 상태 확인
            page_source = self.driver.page_source
            
            if "로그아웃" in page_source or "마이페이지" in page_source:
                return True, "로그인 성공"
            elif "로그인" in page_source:
                return False, "로그인 필요"
            else:
                # 검색 시도로 추가 확인
                try:
                    search_box = self.driver.find_element(By.CSS_SELECTOR, "input[name='search_word']")
                    search_box.send_keys("test")
                    search_box.submit()
                    time.sleep(2)
                    
                    # 알림창 확인
                    try:
                        alert = self.driver.switch_to.alert
                        alert_text = alert.text
                        alert.accept()
                        if "로그인" in alert_text:
                            return False, "로그인 필요 (검색 시 확인됨)"
                        else:
                            return True, "로그인 성공 (검색 가능)"
                    except:
                        return True, "로그인 성공 (알림창 없음)"
                except:
                    return False, "상태 확인 불가"
                    
        except Exception as e:
            return False, f"오류: {str(e)}"
    
    def check_bluepharm_login(self):
        """블루팜코리아 로그인 상태 확인"""
        try:
            if 'bluepharm_phpsessid' not in self.cookies:
                return False, "쿠키 정보 없음"
            
            # 블루팜코리아 사이트 접속
            self.driver.get("https://bluepharmkorea.co.kr")
            time.sleep(2)
            
            # 쿠키 설정
            self.driver.delete_all_cookies()
            self.driver.add_cookie({
                'name': 'PHPSESSID',
                'value': self.cookies['bluepharm_phpsessid'],
                'domain': 'bluepharmkorea.co.kr',
                'path': '/'
            })
            
            # 페이지 새로고침
            self.driver.refresh()
            time.sleep(3)
            
            # 알림창 확인
            try:
                alert = self.driver.switch_to.alert
                alert_text = alert.text
                alert.accept()
                if "로그인이 필요한 서비스" in alert_text:
                    return False, "로그인 필요 (알림창 확인)"
            except:
                pass
            
            # 로그인 상태 확인
            page_source = self.driver.page_source
            
            if "로그아웃" in page_source or "마이페이지" in page_source:
                return True, "로그인 성공"
            elif "로그인이 필요한 서비스" in page_source:
                return False, "로그인 필요"
            else:
                return True, "로그인 성공 (추정)"
                    
        except Exception as e:
            return False, f"오류: {str(e)}"
    
    def check_medicommall_login(self):
        """메디컴몰 로그인 상태 확인"""
        try:
            if 'medicommall_gd5sessid' not in self.cookies:
                return False, "쿠키 정보 없음"
            
            # 메디컴몰 사이트 접속
            self.driver.get("https://www.medicommall.co.kr")
            time.sleep(2)
            
            # 쿠키 설정
            self.driver.delete_all_cookies()
            self.driver.add_cookie({
                'name': 'GD5SESSID',
                'value': self.cookies['medicommall_gd5sessid'],
                'domain': '.medicommall.co.kr',
                'path': '/'
            })
            
            # 페이지 새로고침
            self.driver.refresh()
            time.sleep(3)
            
            # 로그인 상태 확인
            page_source = self.driver.page_source
            
            if "로그아웃" in page_source or "마이페이지" in page_source:
                return True, "로그인 성공"
            elif "로그인" in page_source and "로그아웃" not in page_source:
                return False, "로그인 필요"
            else:
                return True, "로그인 성공 (추정)"
                    
        except Exception as e:
            return False, f"오류: {str(e)}"
    
    def close(self):
        """브라우저 종료"""
        if self.driver:
            self.driver.quit()
    
    def run(self):
        """로그인 상태 확인 실행"""
        print("🔍 치과 재료 사이트 로그인 상태 확인")
        print("=" * 50)
        
        if not self.cookies:
            print("❌ 쿠키 설정 파일이 없거나 비어있습니다.")
            print("💡 cookie_extractor.py를 실행하여 쿠키를 설정하세요.")
            return
        
        if not self._setup_driver():
            print("❌ 브라우저 초기화 실패")
            return
        
        try:
            sites = [
                ("덴올", self.check_denall_login),
                ("블루팜코리아", self.check_bluepharm_login),
                ("메디컴몰", self.check_medicommall_login)
            ]
            
            print("\n📊 로그인 상태 확인 결과:")
            print("-" * 50)
            
            all_success = True
            
            for site_name, check_func in sites:
                print(f"\n🔍 {site_name} 확인 중...")
                
                try:
                    is_logged_in, message = check_func()
                    
                    if is_logged_in:
                        print(f"✅ {site_name}: {message}")
                    else:
                        print(f"❌ {site_name}: {message}")
                        all_success = False
                        
                except Exception as e:
                    print(f"⚠️ {site_name}: 확인 실패 - {e}")
                    all_success = False
            
            print("\n" + "=" * 50)
            
            if all_success:
                print("🎉 모든 사이트 로그인 상태 양호!")
                print("💡 치과 재료 검색을 정상적으로 이용할 수 있습니다.")
            else:
                print("⚠️ 일부 사이트의 로그인이 필요합니다.")
                print("💡 다음 방법으로 해결하세요:")
                print("   1. cookie_extractor.py 실행하여 새 쿠키 추출")
                print("   2. 해당 사이트에 직접 로그인 후 쿠키 갱신")
            
            # 쿠키 정보 표시
            print("\n📋 현재 쿠키 정보:")
            for key, value in self.cookies.items():
                print(f"  - {key}: {value[:20]}... (길이: {len(value)})")
                
        except KeyboardInterrupt:
            print("\n\n⏹️ 사용자에 의해 중단되었습니다.")
        except Exception as e:
            print(f"\n❌ 오류 발생: {e}")
        finally:
            self.close()

def main():
    """메인 함수"""
    checker = LoginStatusChecker()
    checker.run()

if __name__ == "__main__":
    main()