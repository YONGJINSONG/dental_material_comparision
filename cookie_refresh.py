#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
쿠키 자동 갱신 스크립트
블루팜코리아와 메디컴몰의 쿠키를 자동으로 갱신합니다.
"""

import json
import time
from selenium import webdriver
from selenium.webdriver.edge.options import Options

def refresh_cookies():
    """쿠키 자동 갱신"""
    print("=== 쿠키 자동 갱신 시작 ===")
    
    # WebDriver 설정
    options = Options()
    options.add_argument('--start-maximized')
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    
    driver = webdriver.Edge(options=options)
    
    try:
        cookie_settings = {}
        
        # 1. 블루팜코리아 쿠키 갱신
        print("\n1. 블루팜코리아 쿠키 갱신")
        print("   - https://bluepharmkorea.co.kr 접속 중...")
        driver.get("https://bluepharmkorea.co.kr")
        time.sleep(3)
        
        print("   - 블루팜코리아에 수동으로 로그인해주세요.")
        print("   - 로그인 완료 후 Enter를 누르세요...")
        input()
        
        # 쿠키 확인
        cookies = driver.get_cookies()
        bluepharm_cookie = next((c for c in cookies if c['name'] == 'PHPSESSID'), None)
        
        if bluepharm_cookie:
            cookie_settings['bluepharm_phpsessid'] = bluepharm_cookie['value']
            print(f"   ✅ 블루팜코리아 쿠키 갱신 완료: {bluepharm_cookie['value'][:10]}...")
        else:
            print("   ❌ 블루팜코리아 쿠키를 찾을 수 없습니다.")
        
        # 2. 메디컴몰 쿠키 갱신
        print("\n2. 메디컴몰 쿠키 갱신")
        print("   - https://www.medicommall.co.kr 접속 중...")
        driver.get("https://www.medicommall.co.kr")
        time.sleep(3)
        
        print("   - 메디컴몰에 수동으로 로그인해주세요.")
        print("   - 로그인 완료 후 Enter를 누르세요...")
        input()
        
        # 쿠키 확인
        cookies = driver.get_cookies()
        medicommall_cookie = next((c for c in cookies if c['name'] == 'GD5SESSID'), None)
        
        if medicommall_cookie:
            cookie_settings['medicommall_gd5sessid'] = medicommall_cookie['value']
            print(f"   ✅ 메디컴몰 쿠키 갱신 완료: {medicommall_cookie['value'][:10]}...")
        else:
            print("   ❌ 메디컴몰 쿠키를 찾을 수 없습니다.")
        
        # 3. 기존 쿠키 유지 (덴올)
        try:
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                existing_cookies = json.load(f)
                if 'denall_jsessionid' in existing_cookies:
                    cookie_settings['denall_jsessionid'] = existing_cookies['denall_jsessionid']
                    print(f"   ✅ 덴올 쿠키 유지: {existing_cookies['denall_jsessionid'][:10]}...")
        except:
            pass
        
        # 4. 쿠키 설정 저장
        with open('cookie_settings.json', 'w', encoding='utf-8') as f:
            json.dump(cookie_settings, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ 쿠키 갱신 완료!")
        print(f"   저장된 쿠키: {list(cookie_settings.keys())}")
        
        # 5. 테스트 제안
        print(f"\n📝 다음 단계:")
        print(f"   1. GUI에서 '쿠키 로그인 사용' 체크박스를 활성화")
        print(f"   2. 검색 테스트 실행")
        print(f"   3. 블루팜코리아와 메디컴몰 검색 확인")
        
    except Exception as e:
        print(f"❌ 쿠키 갱신 중 오류 발생: {e}")
    
    finally:
        driver.quit()
        print("\n=== 쿠키 갱신 종료 ===")

if __name__ == "__main__":
    refresh_cookies() 