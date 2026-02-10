#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
from urllib.parse import quote

def test_bluepharm_product_link():
    """블루팜코리아 상품 링크 테스트"""
    
    # Chrome 옵션 설정
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    driver = None
    try:
        print("=== 블루팜코리아 상품 링크 테스트 시작 ===")
        
        # WebDriver 초기화
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)
        
        # 1. 블루팜코리아 메인 페이지 접근
        print("1. 블루팜코리아 메인 페이지 접근...")
        driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(3)
        
        # 2. 검색 페이지로 이동 (글러브 검색)
        print("2. 검색 페이지로 이동...")
        search_url = "https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word=글러브"
        driver.get(search_url)
        time.sleep(5)
        
        # 3. 알림창 처리
        try:
            alert = driver.switch_to.alert
            alert.accept()
            time.sleep(1)
        except:
            pass
        
        # 4. 검색 결과 페이지 HTML 저장
        with open("bluepharm_search_test.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("3. 검색 결과 페이지 HTML 저장: bluepharm_search_test.html")
        
        # 5. 상품 링크 찾기
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # 상품 링크 찾기 (여러 방법 시도)
        product_links = []
        
        # 방법 1: CSS 선택자로 상품 링크 찾기
        links = soup.select('a[href*="pcode="]')
        for link in links[:5]:  # 상위 5개만
            href = link.get('href')
            if href and 'pcode=' in href:
                product_links.append(href)
                print(f"   발견된 상품 링크: {href}")
        
        # 방법 2: 상품 ID에서 링크 생성
        product_items = soup.select('[id^="item_"]')
        for item in product_items[:5]:  # 상위 5개만
            item_id = item.get('id')
            if item_id and item_id.startswith('item_'):
                product_code = item_id.replace('item_', '')
                if product_code.isdigit():
                    generated_link = f"https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode={product_code}&utm_content=search_result"
                    product_links.append(generated_link)
                    print(f"   생성된 상품 링크: {generated_link}")
        
        if not product_links:
            print("   상품 링크를 찾을 수 없습니다.")
            return
        
        # 6. 첫 번째 상품 링크로 이동 테스트
        test_link = product_links[0]
        print(f"4. 상품 상세 페이지 테스트: {test_link}")
        
        # 현재 URL 저장
        current_url = driver.current_url
        print(f"   현재 URL: {current_url}")
        
        # 상품 상세 페이지로 이동
        driver.get(test_link)
        time.sleep(5)
        
        # 이동 후 URL 확인
        new_url = driver.current_url
        print(f"   이동 후 URL: {new_url}")
        
        # URL 비교
        if new_url != current_url:
            print("   ✅ 성공: 상품 상세 페이지로 이동됨")
            
            # 상세 페이지 HTML 저장
            with open("bluepharm_detail_test.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("   상세 페이지 HTML 저장: bluepharm_detail_test.html")
            
            # 상세 페이지에서 상품 정보 확인
            detail_soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # 상품명 찾기
            product_name = None
            name_selectors = [
                'h1', 'h2', 'h3', '.product-name', '.item-name', 
                '[class*="name"]', '[class*="title"]'
            ]
            
            for selector in name_selectors:
                name_elem = detail_soup.select_one(selector)
                if name_elem:
                    product_name = name_elem.get_text(strip=True)
                    if product_name and len(product_name) > 2:
                        break
            
            if product_name:
                print(f"   상품명: {product_name}")
            else:
                print("   상품명을 찾을 수 없습니다.")
            
            # 가격 찾기
            price = None
            price_selectors = [
                '.price', '.cost', '[class*="price"]', '[class*="cost"]',
                'strong', 'span', 'div'
            ]
            
            for selector in price_selectors:
                price_elem = detail_soup.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    if price_text and any(char.isdigit() for char in price_text):
                        # 숫자만 추출
                        import re
                        price_match = re.search(r'[\d,]+', price_text)
                        if price_match:
                            price = price_match.group()
                            break
            
            if price:
                print(f"   가격: {price}원")
            else:
                print("   가격을 찾을 수 없습니다.")
                
        else:
            print("   ❌ 실패: URL이 변경되지 않음 (검색 페이지로 리다이렉트됨)")
            
            # 현재 페이지에서 상품 정보 확인
            current_soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # 로그인 필요 메시지 확인
            login_messages = current_soup.find_all(text=lambda text: text and '로그인' in text)
            if login_messages:
                print("   로그인 필요 메시지 발견:")
                for msg in login_messages[:3]:
                    print(f"     - {msg.strip()}")
        
        print("\n=== 테스트 완료 ===")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        
    finally:
        if driver:
            driver.quit()

def test_http_request():
    """HTTP 요청으로 상품 링크 테스트"""
    print("\n=== HTTP 요청 테스트 ===")
    
    # 테스트할 상품 링크
    test_url = "https://bluepharmkorea.co.kr/?pn=product.view&cuid=&pcode=4149706424&utm_content=search_result"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        print(f"요청 URL: {test_url}")
        response = requests.get(test_url, headers=headers, timeout=10)
        
        print(f"응답 상태 코드: {response.status_code}")
        print(f"응답 URL: {response.url}")
        
        if response.status_code == 200:
            # 응답 HTML 저장
            with open("bluepharm_http_test.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            print("응답 HTML 저장: bluepharm_http_test.html")
            
            # HTML 파싱
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 제목 확인
            title = soup.find('title')
            if title:
                print(f"페이지 제목: {title.get_text()}")
            
            # 로그인 관련 키워드 확인
            login_keywords = ['로그인', 'login', 'member', '회원']
            found_keywords = []
            
            for keyword in login_keywords:
                if keyword in response.text.lower():
                    found_keywords.append(keyword)
            
            if found_keywords:
                print(f"로그인 관련 키워드 발견: {found_keywords}")
            else:
                print("로그인 관련 키워드 없음")
                
        else:
            print(f"요청 실패: {response.status_code}")
            
    except Exception as e:
        print(f"HTTP 요청 테스트 중 오류: {e}")

if __name__ == "__main__":
    # Selenium 테스트
    test_bluepharm_product_link()
    
    # HTTP 요청 테스트
    test_http_request() 