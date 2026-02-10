#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 로그인 테스트 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import time

def test_medicommall_login():
    """메디컴몰 로그인 테스트"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== 메디컴몰 로그인 테스트 시작 ===")
        
        # 메인 페이지로 이동
        driver.get("https://www.medicommall.co.kr")
        time.sleep(5)
        
        print(f"1. 현재 URL: {driver.current_url}")
        print(f"2. 페이지 제목: {driver.title}")
        
        # 로그인 버튼 찾기
        login_buttons = []
        login_selectors = [
            'a[href*="login"]', 'a[href*="Login"]',
            'button[onclick*="login"]', 'button[onclick*="Login"]',
            'a[class*="login"]', 'button[class*="login"]',
            '.login', '.btn-login', '#login', '#btn-login',
            'a:contains("로그인")', 'button:contains("로그인")',
            'a:contains("Login")', 'button:contains("Login")'
        ]
        
        for selector in login_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed():
                        login_buttons.append({
                            'selector': selector,
                            'text': element.text,
                            'href': element.get_attribute('href'),
                            'onclick': element.get_attribute('onclick')
                        })
            except:
                continue
        
        print(f"3. 발견된 로그인 버튼 수: {len(login_buttons)}")
        for i, btn in enumerate(login_buttons):
            print(f"   {i+1}. {btn['selector']} - {btn['text']} - {btn['href']}")
        
        # 로그인 페이지로 직접 이동
        print("\n4. 로그인 페이지로 직접 이동:")
        login_urls = [
            "https://www.medicommall.co.kr/login",
            "https://www.medicommall.co.kr/member/login",
            "https://www.medicommall.co.kr/user/login",
            "https://www.medicommall.co.kr/account/login"
        ]
        
        for login_url in login_urls:
            try:
                print(f"   시도: {login_url}")
                driver.get(login_url)
                time.sleep(3)
                
                current_url = driver.current_url
                print(f"   결과 URL: {current_url}")
                
                # 로그인 폼 찾기
                login_form = driver.find_elements(By.CSS_SELECTOR, "form")
                print(f"   발견된 폼 수: {len(login_form)}")
                
                if login_form:
                    # 로그인 입력 필드 찾기
                    username_fields = driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[name*='id'], input[name*='user'], input[name*='email']")
                    password_fields = driver.find_elements(By.CSS_SELECTOR, "input[type='password']")
                    
                    print(f"   사용자명 필드: {len(username_fields)}개")
                    print(f"   비밀번호 필드: {len(password_fields)}개")
                    
                    if username_fields and password_fields:
                        print("   ✅ 로그인 폼 발견!")
                        break
                        
            except Exception as e:
                print(f"   ❌ 실패: {e}")
                continue
        
        # 페이지 소스 분석
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # 로그인 관련 요소 찾기
        login_elements = soup.find_all(['input', 'form', 'button', 'a'])
        login_related = []
        
        for elem in login_elements:
            elem_name = elem.get('name', '')
            elem_id = elem.get('id', '')
            elem_class = elem.get('class', [])
            elem_type = elem.get('type', '')
            elem_text = elem.get_text(strip=True)
            
            # 로그인 관련 키워드 확인
            login_keywords = ['login', '로그인', 'id', 'user', 'password', 'pw', 'pass']
            is_login_related = any(keyword in (elem_name + elem_id + ' '.join(elem_class) + elem_text).lower() 
                                  for keyword in login_keywords)
            
            if is_login_related:
                login_related.append({
                    'tag': elem.name,
                    'type': elem_type,
                    'name': elem_name,
                    'id': elem_id,
                    'class': elem_class,
                    'text': elem_text
                })
        
        print(f"\n5. 로그인 관련 요소 수: {len(login_related)}")
        for i, elem in enumerate(login_related[:10]):
            print(f"   {i+1}. {elem['tag']} type={elem['type']} name={elem['name']} id={elem['id']} text={elem['text']}")
        
        # 로그인 상태 확인
        print("\n6. 로그인 상태 확인:")
        
        # 로그아웃 버튼이 있는지 확인
        logout_selectors = [
            'a[href*="logout"]', 'a[href*="Logout"]',
            'button[onclick*="logout"]', 'button[onclick*="Logout"]',
            'a:contains("로그아웃")', 'button:contains("로그아웃")',
            'a:contains("Logout")', 'button:contains("Logout")'
        ]
        
        logged_in = False
        for selector in logout_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    logged_in = True
                    print(f"   로그인됨 (로그아웃 버튼 발견: {selector})")
                    break
            except:
                continue
        
        if not logged_in:
            print("   로그아웃 상태")
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    test_medicommall_login() 