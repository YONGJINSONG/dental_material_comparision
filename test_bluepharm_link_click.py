#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import json
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from bs4 import BeautifulSoup
from urllib.parse import quote

def test_bluepharm_link_click_behavior():
    """블루팜코리아 상품 링크 클릭 동작 테스트"""
    
    # Chrome 옵션 설정 (헤드리스 모드 해제)
    chrome_options = Options()
    # chrome_options.add_argument('--headless')  # 헤드리스 모드 해제
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    driver = None
    try:
        print("=== 블루팜코리아 상품 링크 클릭 동작 테스트 시작 ===")
        
        # WebDriver 초기화
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)
        
        # 1. 블루팜코리아 메인 페이지 접근
        print("1. 블루팜코리아 메인 페이지 접근...")
        driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(3)
        
        # 2. 로그인 페이지로 이동
        print("2. 로그인 페이지로 이동...")
        driver.get("https://bluepharmkorea.co.kr/?pn=member.login.form")
        time.sleep(3)
        
        # 3. 수동 로그인 대기
        print("3. 수동 로그인을 기다립니다...")
        print("   브라우저에서 로그인을 완료한 후 Enter를 눌러주세요.")
        input("   로그인 완료 후 Enter를 누르세요: ")
        
        # 4. 로그인 상태 확인
        print("4. 로그인 상태 확인...")
        current_url = driver.current_url
        print(f"   현재 URL: {current_url}")
        
        # 5. 검색 페이지로 이동
        print("5. 검색 페이지로 이동...")
        search_url = "https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word=마스크"
        driver.get(search_url)
        time.sleep(5)
        
        # 6. 검색 결과 페이지 HTML 저장
        with open("bluepharm_link_test_search.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("6. 검색 결과 페이지 HTML 저장: bluepharm_link_test_search.html")
        
        # 7. 상품 링크 찾기
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # 상품 링크 찾기 (여러 방법 시도)
        product_links = []
        
        # 방법 1: upper_link 클래스 찾기 (사용자가 언급한 선택자)
        upper_links = soup.select('a.upper_link.p_link')
        print(f"   upper_link.p_link 링크 수: {len(upper_links)}")
        for i, link in enumerate(upper_links[:5]):
            href = link.get('href')
            if href:
                if not href.startswith('http'):
                    href = "https://bluepharmkorea.co.kr" + href
                product_links.append(href)
                print(f"   upper_link {i+1}: {href}")
        
        # 방법 2: 상품 ID에서 링크 생성
        product_items = soup.select('[id^="item_"]')
        print(f"   item_ ID 요소 수: {len(product_items)}")
        for i, item in enumerate(product_items[:5]):
            item_id = item.get('id')
            if item_id and item_id.startswith('item_'):
                product_code = item_id.replace('item_', '')
                if product_code.isdigit():
                    generated_link = f"https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode={product_code}&utm_content=search_result"
                    product_links.append(generated_link)
                    print(f"   item_ ID {i+1}: {generated_link}")
        
        # 방법 3: pcode가 포함된 링크 찾기
        pcode_links = soup.select('a[href*="pcode="]')
        print(f"   pcode 링크 수: {len(pcode_links)}")
        for i, link in enumerate(pcode_links[:5]):
            href = link.get('href')
            if href and 'pcode=' in href:
                if not href.startswith('http'):
                    href = "https://bluepharmkorea.co.kr" + href
                product_links.append(href)
                print(f"   pcode 링크 {i+1}: {href}")
        
        if not product_links:
            print("   상품 링크를 찾을 수 없습니다.")
            return
        
        # 8. 첫 번째 상품 링크로 이동 테스트 (직접 URL 입력)
        test_link = product_links[0]
        print(f"7. 상품 상세 페이지 테스트 (직접 URL): {test_link}")
        
        # 현재 URL 저장
        current_url = driver.current_url
        print(f"   현재 URL: {current_url}")
        
        # 상품 상세 페이지로 직접 이동
        driver.get(test_link)
        time.sleep(5)
        
        # 이동 후 URL 확인
        new_url = driver.current_url
        print(f"   이동 후 URL: {new_url}")
        
        # URL 비교
        if new_url != current_url:
            print("   ✅ 성공: 상품 상세 페이지로 이동됨")
            
            # 상세 페이지 HTML 저장
            with open("bluepharm_link_test_detail.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("   상세 페이지 HTML 저장: bluepharm_link_test_detail.html")
            
        else:
            print("   ❌ 실패: URL이 변경되지 않음")
        
        # 9. 검색 페이지로 돌아가서 실제 링크 클릭 테스트
        print("8. 검색 페이지로 돌아가서 실제 링크 클릭 테스트...")
        driver.get(search_url)
        time.sleep(3)
        
        # 상품 링크 요소 찾기
        try:
            # upper_link 클래스를 가진 링크 찾기
            link_element = driver.find_element(By.CSS_SELECTOR, 'a.upper_link.p_link')
            print(f"   찾은 링크 요소: {link_element.get_attribute('href')}")
            
            # 링크 클릭 전 URL 저장
            before_click_url = driver.current_url
            print(f"   클릭 전 URL: {before_click_url}")
            
            # 링크 클릭
            print("   링크 클릭 중...")
            link_element.click()
            time.sleep(5)
            
            # 클릭 후 URL 확인
            after_click_url = driver.current_url
            print(f"   클릭 후 URL: {after_click_url}")
            
            if after_click_url != before_click_url:
                print("   ✅ 성공: 링크 클릭으로 상품 상세 페이지로 이동됨")
                
                # 상세 페이지 HTML 저장
                with open("bluepharm_link_click_detail.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                print("   클릭으로 이동한 상세 페이지 HTML 저장: bluepharm_link_click_detail.html")
                
            else:
                print("   ❌ 실패: 링크 클릭 후 URL이 변경되지 않음")
                
                # 현재 페이지에서 로그인 필요 메시지 확인
                page_source = driver.page_source
                if '로그인이 필요한 서비스' in page_source:
                    print("   로그인 필요 메시지 발견")
                elif '검색' in page_source:
                    print("   검색 페이지로 리다이렉트됨")
                
        except Exception as e:
            print(f"   링크 클릭 테스트 실패: {e}")
        
        # 10. JavaScript 이벤트 처리 테스트
        print("9. JavaScript 이벤트 처리 테스트...")
        try:
            # JavaScript로 링크 클릭 이벤트 처리
            script = """
            var link = document.querySelector('a.upper_link.p_link');
            if (link) {
                console.log('링크 발견:', link.href);
                link.click();
                return '링크 클릭됨';
            } else {
                return '링크를 찾을 수 없음';
            }
            """
            result = driver.execute_script(script)
            print(f"   JavaScript 실행 결과: {result}")
            time.sleep(3)
            
            # URL 확인
            js_click_url = driver.current_url
            print(f"   JavaScript 클릭 후 URL: {js_click_url}")
            
        except Exception as e:
            print(f"   JavaScript 테스트 실패: {e}")
        
        print("\n=== 테스트 완료 ===")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        
    finally:
        if driver:
            print("브라우저를 닫으시겠습니까? (y/n): ", end="")
            choice = input().lower()
            if choice == 'y':
                driver.quit()
            else:
                print("브라우저를 열어둡니다.")

def analyze_link_behavior():
    """링크 동작 분석"""
    print("\n=== 링크 동작 분석 ===")
    
    # 브라우저 콘솔에서 발견된 문제점들:
    print("브라우저 콘솔에서 발견된 문제점:")
    print("1. 'Feature is disabled' - 특정 기능이 비활성화됨")
    print("2. Mixed Content 경고 - HTTP/HTTPS 혼합 콘텐츠")
    print("3. 상품 링크 클릭 시 검색 페이지로 리다이렉트")
    
    print("\n가능한 원인:")
    print("1. JavaScript 이벤트 처리 문제")
    print("2. 로그인 상태 확인 실패")
    print("3. 서버 측 리다이렉트")
    print("4. 브라우저 보안 정책")
    
    print("\n해결 방안:")
    print("1. 로그인 상태 확인 강화")
    print("2. JavaScript 이벤트 처리 개선")
    print("3. 직접 URL 접근 방식 사용")
    print("4. 쿠키/세션 관리 개선")

def test_direct_url_access():
    """직접 URL 접근 테스트"""
    print("\n=== 직접 URL 접근 테스트 ===")
    
    # 테스트할 상품 URL
    test_urls = [
        "https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode=4149706424&utm_content=search_result",
        "https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode=4149706424",
        "https://bluepharmkorea.co.kr/?pn=product.view&pcode=4149706424"
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    for i, url in enumerate(test_urls):
        try:
            print(f"테스트 URL {i+1}: {url}")
            response = requests.get(url, headers=headers, timeout=10)
            
            print(f"   상태 코드: {response.status_code}")
            print(f"   응답 URL: {response.url}")
            
            if response.status_code == 200:
                # HTML 저장
                filename = f"bluepharm_direct_test_{i+1}.html"
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(response.text)
                print(f"   HTML 저장: {filename}")
                
                # 로그인 관련 키워드 확인
                if '로그인이 필요한 서비스' in response.text:
                    print("   로그인 필요")
                elif 'product.view' in response.url:
                    print("   상품 상세 페이지 접근 성공")
                else:
                    print("   기타 응답")
            else:
                print(f"   요청 실패")
                
        except Exception as e:
            print(f"   오류: {e}")
        
        print()

if __name__ == "__main__":
    # 링크 동작 분석
    analyze_link_behavior()
    
    # 직접 URL 접근 테스트
    test_direct_url_access()
    
    # 상품 링크 클릭 동작 테스트
    test_bluepharm_link_click_behavior() 