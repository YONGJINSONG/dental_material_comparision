#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 로그인 상태 및 검색 기능 디버깅
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import os

def debug_bluepharm_login():
    """블루팜코리아 로그인 상태 디버깅"""
    
    # WebDriver 설정
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    driver = webdriver.Edge(options=options)
    driver.implicitly_wait(10)
    
    try:
        print("=== 블루팜코리아 로그인 상태 디버깅 ===")
        
        # 1. 쿠키 로드
        cookies = {}
        if os.path.exists('cookie_settings.json'):
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            print(f"쿠키 로드: {cookies.get('bluepharm_phpsessid', '없음')}")
        
        # 2. 메인 페이지 접근
        print("\n1. 메인 페이지 접근...")
        driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(3)
        
        # 3. 쿠키 설정
        if cookies.get('bluepharm_phpsessid'):
            print("\n2. 쿠키 설정...")
            driver.delete_all_cookies()
            time.sleep(1)
            
            # PHPSESSID 설정
            driver.add_cookie({
                'name': 'PHPSESSID',
                'value': cookies['bluepharm_phpsessid'],
                'domain': 'bluepharmkorea.co.kr',
                'path': '/'
            })
            
            # 추가 쿠키들 설정
            additional_cookies = [
                {'name': 'login_id', 'value': 'user'},
                {'name': 'login_yn', 'value': 'Y'},
                {'name': 'member_id', 'value': 'user'},
                {'name': 'is_login', 'value': 'Y'},
                {'name': 'user_id', 'value': 'user'}
            ]
            
            for cookie in additional_cookies:
                try:
                    driver.add_cookie({
                        'name': cookie['name'],
                        'value': cookie['value'],
                        'domain': 'bluepharmkorea.co.kr',
                        'path': '/'
                    })
                except:
                    continue
            
            # 페이지 새로고침
            driver.refresh()
            time.sleep(3)
            print("쿠키 설정 완료")
        
        # 4. 현재 쿠키 확인
        print("\n3. 현재 쿠키 확인...")
        current_cookies = driver.get_cookies()
        for cookie in current_cookies:
            print(f"  - {cookie['name']}: {cookie['value']}")
        
        # 5. 페이지 소스 분석
        print("\n4. 페이지 소스 분석...")
        page_source = driver.page_source
        
        # 로그인 상태 확인
        login_indicators = {
            "로그아웃": "로그아웃" in page_source,
            "마이페이지": "마이페이지" in page_source,
            "회원정보": "회원정보" in page_source,
            "주문조회": "주문조회" in page_source,
            "장바구니": "장바구니" in page_source,
            "로그인": "로그인" in page_source,
            "회원가입": "회원가입" in page_source
        }
        
        print("로그인 상태 지표:")
        for indicator, found in login_indicators.items():
            status = "✅" if found else "❌"
            print(f"  {status} {indicator}: {found}")
        
        # 6. 검색 기능 테스트
        print("\n5. 검색 기능 테스트...")
        
        # 검색창 찾기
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
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        search_box = element
                        print(f"검색창 발견: {selector}")
                        break
                if search_box:
                    break
            except:
                continue
        
        if search_box:
            print("검색창 사용 가능")
            
            # 검색 시도
            try:
                search_box.clear()
                search_box.send_keys("마스크")
                time.sleep(1)
                search_box.submit()
                time.sleep(3)
                print("검색 실행 완료")
                
                # 알림창 확인
                try:
                    alert = driver.switch_to.alert
                    alert_text = alert.text
                    print(f"알림창 감지: {alert_text}")
                    alert.accept()
                except:
                    print("알림창 없음")
                
                # 검색 결과 확인
                current_url = driver.current_url
                print(f"검색 후 URL: {current_url}")
                
                # 검색 결과 페이지 분석
                search_page_source = driver.page_source
                if "검색결과" in search_page_source or "상품" in search_page_source:
                    print("검색 결과 페이지 확인됨")
                else:
                    print("검색 결과 페이지가 아닙니다")
                
            except Exception as e:
                print(f"검색 실행 실패: {e}")
        else:
            print("검색창을 찾을 수 없습니다")
        
        # 7. 직접 URL 접근 테스트
        print("\n6. 직접 URL 접근 테스트...")
        try:
            search_url = "https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word=마스크"
            driver.get(search_url)
            time.sleep(3)
            
            # 알림창 확인
            try:
                alert = driver.switch_to.alert
                alert_text = alert.text
                print(f"직접 URL 접근 시 알림창: {alert_text}")
                alert.accept()
            except:
                print("직접 URL 접근 시 알림창 없음")
            
            direct_url_source = driver.page_source
            if "검색결과" in direct_url_source or "상품" in direct_url_source:
                print("직접 URL 접근 성공")
            else:
                print("직접 URL 접근 실패")
                
        except Exception as e:
            print(f"직접 URL 접근 실패: {e}")
        
        # 8. 디버그 정보 저장
        print("\n7. 디버그 정보 저장...")
        with open("bluepharm_debug_page.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("디버그 페이지 저장: bluepharm_debug_page.html")
        
    except Exception as e:
        print(f"디버깅 중 오류 발생: {e}")
    
    finally:
        driver.quit()
        print("\n=== 디버깅 완료 ===")

if __name__ == "__main__":
    debug_bluepharm_login() 