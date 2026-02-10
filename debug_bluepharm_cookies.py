#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 쿠키 구조 분석 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time

def analyze_bluepharm_cookies():
    """블루팜코리아 쿠키 구조 분석"""
    
    # Edge 옵션 설정
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=options)
    driver.implicitly_wait(10)
    
    try:
        print("=== 블루팜코리아 쿠키 구조 분석 ===")
        
        # 1. 메인 페이지 접속
        print("1. 메인 페이지 접속...")
        driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(5)
        
        # 2. 현재 쿠키 확인
        print("\n2. 현재 쿠키 목록:")
        cookies = driver.get_cookies()
        for i, cookie in enumerate(cookies, 1):
            print(f"   {i}. {cookie['name']} = {cookie['value']} (도메인: {cookie.get('domain', 'N/A')})")
        
        # 3. 페이지 소스에서 로그인 관련 정보 확인
        print("\n3. 페이지 소스 분석...")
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
            login_keywords = ['login', '로그인', 'id', 'user', 'password', 'pw', 'pass', 'member']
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
        
        print(f"   로그인 관련 요소 수: {len(login_related)}")
        for i, elem in enumerate(login_related[:10]):
            print(f"   {i+1}. {elem['tag']} type={elem['type']} name={elem['name']} id={elem['id']} text={elem['text']}")
        
        # 4. 로그인 상태 확인
        print("\n4. 로그인 상태 확인:")
        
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
        
        # 5. 수동 쿠키 주입 테스트
        print("\n5. 수동 쿠키 주입 테스트...")
        
        # 기존 쿠키 삭제
        driver.delete_all_cookies()
        
        # PHPSESSID 쿠키 주입
        test_sessid = "17jr7cplf71hlv7o2cfhjtkdr7"
        driver.add_cookie({
            'name': 'PHPSESSID',
            'value': test_sessid,
            'domain': 'bluepharmkorea.co.kr',
            'path': '/',
        })
        
        # 추가로 일반적인 쿠키들도 주입
        additional_cookies = [
            {'name': 'login_id', 'value': 'test_user', 'domain': 'bluepharmkorea.co.kr', 'path': '/'},
            {'name': 'member_id', 'value': 'test_user', 'domain': 'bluepharmkorea.co.kr', 'path': '/'},
            {'name': 'user_id', 'value': 'test_user', 'domain': 'bluepharmkorea.co.kr', 'path': '/'},
        ]
        
        for cookie in additional_cookies:
            try:
                driver.add_cookie(cookie)
            except:
                pass
        
        # 페이지 새로고침
        driver.refresh()
        time.sleep(3)
        
        # 주입 후 쿠키 확인
        print("   주입 후 쿠키 목록:")
        cookies_after = driver.get_cookies()
        for i, cookie in enumerate(cookies_after, 1):
            print(f"   {i}. {cookie['name']} = {cookie['value']}")
        
        # 로그인 상태 재확인
        page_source_after = driver.page_source
        if "로그아웃" in page_source_after or "마이페이지" in page_source_after:
            print("   ✅ 쿠키 주입 후 로그인 성공!")
        else:
            print("   ❌ 쿠키 주입 후에도 로그인 실패")
            
            # 페이지에서 로그인 관련 메시지 확인
            if "로그인이 필요한 서비스" in page_source_after:
                print("   → 로그인이 필요한 서비스 메시지 발견")
            if "로그인" in page_source_after:
                print("   → 로그인 관련 텍스트 발견")
        
        # 6. 직접 검색 URL 시도
        print("\n6. 직접 검색 URL 시도...")
        search_url = "https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word=마스크"
        driver.get(search_url)
        time.sleep(5)
        
        current_url = driver.current_url
        print(f"   검색 후 URL: {current_url}")
        
        # 검색 결과 페이지 분석
        soup_search = BeautifulSoup(driver.page_source, 'html.parser')
        
        # 상품 컨테이너 찾기
        product_containers = []
        container_selectors = [
            'div.item', 'div.product', 'div.goods', 'div.product-item',
            'li.item', 'li.product', 'li.goods',
            'tr.item', 'tr.product', 'tr.goods',
            '[class*="item"]', '[class*="product"]', '[class*="goods"]'
        ]
        
        for selector in container_selectors:
            containers = soup_search.select(selector)
            if containers:
                product_containers = containers
                print(f"   상품 컨테이너 발견: {selector} - {len(containers)}개")
                break
        
        if product_containers:
            print("   ✅ 상품 검색 성공!")
        else:
            print("   ❌ 상품 검색 실패")
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    analyze_bluepharm_cookies() 