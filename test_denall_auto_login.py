#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
from scraper import DentalScraper
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_denall_auto_login():
    """덴올 자동 로그인 테스트"""
    print("=== 덴올 자동 로그인 테스트 ===")
    
    scraper = None
    try:
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)  # 브라우저 표시
        
        # 덴올 로그인 시도
        print("덴올 로그인 시도 중...")
        
        # 덴올 로그인 페이지로 이동
        scraper.driver.get("https://www.denall.com/login")
        time.sleep(2)
        
        # 로그인 폼 찾기
        try:
            # 아이디/비밀번호 입력 필드 찾기
            username_input = scraper.driver.find_element("css selector", "input[name='username'], input[name='id'], input[name='user_id'], input[type='text']")
            password_input = scraper.driver.find_element("css selector", "input[name='password'], input[name='pw'], input[type='password']")
            
            # 로그인 정보 입력 (실제 계정 정보로 변경 필요)
            username_input.send_keys("your_username_here")
            password_input.send_keys("your_password_here")
            
            # 로그인 버튼 클릭
            login_button = scraper.driver.find_element("css selector", "button[type='submit'], .login_btn, .btn_login, input[type='submit']")
            login_button.click()
            
            time.sleep(3)
            
            # 로그인 성공 확인
            if "로그인" not in scraper.driver.current_url:
                print("✅ 덴올 로그인 성공!")
                
                # 쿠키 정보 출력
                cookies = scraper.driver.get_cookies()
                print(f"로그인 후 쿠키 수: {len(cookies)}")
                
                # JSESSIONID 찾기
                for cookie in cookies:
                    if 'JSESSIONID' in cookie['name']:
                        print(f"JSESSIONID: {cookie['value']}")
                
                # 로그인 후 검색 테스트
                print("\n--- 로그인 후 검색 테스트 ---")
                results = scraper._search_denall_fast("니트릴장갑")
                
                if results:
                    print(f"✅ 검색 성공: {len(results)}개 결과")
                    for i, result in enumerate(results[:3], 1):
                        print(f"  {i}. {result['name']} - {result['price']}원")
                else:
                    print("❌ 검색 실패")
                    
            else:
                print("❌ 덴올 로그인 실패")
                
        except Exception as e:
            print(f"❌ 로그인 폼 찾기 실패: {e}")
            
            # 로그인 페이지 HTML 저장
            with open("denall_login_page.html", "w", encoding="utf-8") as f:
                f.write(scraper.driver.page_source)
            print("로그인 페이지 HTML 저장: denall_login_page.html")
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        
    finally:
        if scraper:
            scraper.close()

if __name__ == "__main__":
    test_denall_auto_login() 