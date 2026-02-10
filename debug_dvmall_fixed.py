#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 문제 해결 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import time
import re

def debug_dvmall_fixed():
    """DV몰 문제 해결"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    edge_options.add_argument("--disable-blink-features=AutomationControlled")
    edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    edge_options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    # JavaScript 실행으로 자동화 감지 방지
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        print("=== DV몰 문제 해결 시작 ===")
        
        # 1. 메인 페이지로 이동
        driver.get("https://www.dvmall.co.kr")
        time.sleep(5)
        
        print("1. 메인 페이지 로드 완료")
        print(f"현재 URL: {driver.current_url}")
        print(f"페이지 제목: {driver.title}")
        
        # 2. 모달 창 처리 (DV몰의 주요 문제)
        print("2. 모달 창 처리 시작")
        
        # 다양한 모달 닫기 방법 시도
        modal_closed = False
        
        # 방법 1: JavaScript로 모달 닫기
        try:
            driver.execute_script("""
                // 모든 모달 요소 찾기
                var modals = document.querySelectorAll('[class*="modal"], [class*="Modal"], [class*="popup"], [class*="Popup"]');
                for (var i = 0; i < modals.length; i++) {
                    if (modals[i].style.display !== 'none') {
                        modals[i].style.display = 'none';
                        console.log('모달 닫기: ' + modals[i].className);
                    }
                }
                
                // 모달 배경도 닫기
                var overlays = document.querySelectorAll('[class*="overlay"], [class*="backdrop"], [class*="dim"]');
                for (var i = 0; i < overlays.length; i++) {
                    if (overlays[i].style.display !== 'none') {
                        overlays[i].style.display = 'none';
                        console.log('오버레이 닫기: ' + overlays[i].className);
                    }
                }
            """)
            time.sleep(2)
            print("  - JavaScript 모달 닫기 완료")
            modal_closed = True
        except Exception as e:
            print(f"  - JavaScript 모달 닫기 실패: {e}")
        
        # 방법 2: ESC 키로 모달 닫기
        if not modal_closed:
            try:
                body = driver.find_element(By.TAG_NAME, "body")
                body.send_keys(Keys.ESCAPE)
                time.sleep(2)
                print("  - ESC 키 모달 닫기 완료")
                modal_closed = True
            except Exception as e:
                print(f"  - ESC 키 모달 닫기 실패: {e}")
        
        # 방법 3: 모달 닫기 버튼 찾기 및 클릭
        if not modal_closed:
            try:
                close_selectors = [
                    "button[class*='close']", "button[class*='Close']",
                    ".close", ".Close", "[aria-label='Close']", "[aria-label='close']",
                    "button[onclick*='close']", "a[onclick*='close']",
                    "[class*='close']", "[class*='Close']"
                ]
                
                for selector in close_selectors:
                    try:
                        close_buttons = driver.find_elements(By.CSS_SELECTOR, selector)
                        for button in close_buttons:
                            if button.is_displayed():
                                driver.execute_script("arguments[0].click();", button)
                                print(f"  - 모달 닫기 버튼 클릭: {selector}")
                                time.sleep(2)
                                modal_closed = True
                                break
                        if modal_closed:
                            break
                    except:
                        continue
            except Exception as e:
                print(f"  - 모달 닫기 버튼 클릭 실패: {e}")
        
        # 방법 4: 페이지 새로고침으로 모달 제거
        if not modal_closed:
            try:
                driver.refresh()
                time.sleep(5)
                print("  - 페이지 새로고침으로 모달 제거")
                modal_closed = True
            except Exception as e:
                print(f"  - 페이지 새로고침 실패: {e}")
        
        # 3. 검색창 찾기 및 검색 실행
        print("3. 검색창 찾기 시작")
        
        search_box = None
        search_selectors = [
            "input[name='searchWord']",  # DV몰 실제 구조
            "input[name='search']", "input[name='keyword']",
            "input[name='q']", "input[name='search_word']",
            "input[placeholder*='검색']", "input[placeholder*='Search']",
            "input[type='text'][name*='search']", "input[type='text'][name*='keyword']",
            "#search", "#keyword", "#q", "#searchword"
        ]
        
        for selector in search_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        search_box = element
                        print(f"  - 검색창 발견: {selector}")
                        break
                if search_box:
                    break
            except:
                continue
        
        if not search_box:
            print("❌ 검색창을 찾을 수 없음")
            return
        
        # 4. 검색어 입력 및 검색 실행
        print("4. 검색 실행")
        
        search_keyword = "마스크"
        search_box.clear()
        search_box.send_keys(search_keyword)
        time.sleep(1)
        
        # 검색 버튼 찾기 및 클릭
        search_btn = None
        search_btn_selectors = [
            "img[src='/Assets/img/ico/search-red.png']",  # DV몰 실제 구조
            "button[type='submit']", "input[type='submit']",
            "button:contains('검색')", "input[value*='검색']",
            ".btn_search", "#btn_search", "button[onclick*='search']"
        ]
        
        for selector in search_btn_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed():
                        search_btn = element
                        print(f"  - 검색 버튼 발견: {selector}")
                        break
                if search_btn:
                    break
            except:
                continue
        
        if search_btn:
            try:
                driver.execute_script("arguments[0].click();", search_btn)
                print("  - 검색 버튼 클릭 완료")
            except:
                search_btn.click()
                print("  - 검색 버튼 클릭 완료 (일반 클릭)")
        else:
            # Enter 키로 검색
            search_box.send_keys(Keys.RETURN)
            print("  - Enter 키로 검색 실행")
        
        time.sleep(5)
        
        # 5. 검색 결과 확인
        print("5. 검색 결과 확인")
        
        current_url = driver.current_url
        print(f"검색 후 URL: {current_url}")
        
        # 페이지 소스 분석
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        print(f"페이지 소스 길이: {len(driver.page_source)}")
        
        # 6. 상품 목록 찾기
        print("6. 상품 목록 찾기")
        
        products = []
        product_selectors = [
            '[class*="product"]',  # DV몰 실제 구조
            'div[class*="item"]', 'li[class*="item"]',
            'div[class*="goods"]', 'li[class*="goods"]',
            'div.product-item', 'div.item', 'li.product',
            'div.goods', 'div.prd_item', 'div.item_box',
            'div.product', 'div.goods-item', 'div.item-list'
        ]
        
        for selector in product_selectors:
            products = soup.select(selector)
            if products:
                print(f"  - 상품 컨테이너 발견: {selector} - {len(products)}개")
                break
        
        if not products:
            print("❌ 상품을 찾을 수 없음")
            # 디버깅을 위해 페이지 소스 저장
            with open("dvmall_no_products_debug.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("  - 디버그 파일 저장: dvmall_no_products_debug.html")
            return
        
        # 7. 상품 정보 추출
        print("7. 상품 정보 추출")
        
        extracted_products = []
        for i, product in enumerate(products[:10]):  # 처음 10개만
            try:
                # 상품명 추출
                name = None
                name_selectors = [
                    '[class*="desc"]', '[class*="name"]',  # DV몰 실제 구조
                    'h3', 'h4', 'h5', 'strong', 'b',
                    'div.name', 'span.name', 'a.name',
                    'div.title', 'span.title', 'a.title'
                ]
                
                for selector in name_selectors:
                    name_elem = product.select_one(selector)
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            break
                
                # 가격 추출
                price = 0
                price_selectors = [
                    '[class*="price"]', '[class*="cost"]',  # DV몰 실제 구조
                    'span.price', 'div.price', 'strong.price',
                    'span.cost', 'div.cost', 'strong.cost',
                    'strong', 'b', 'em', 'span[class*="amount"]'
                ]
                
                for selector in price_selectors:
                    price_elem = product.select_one(selector)
                    if price_elem:
                        price_text = price_elem.get_text(strip=True)
                        if price_text and any(char.isdigit() for char in price_text):
                            # 숫자 추출
                            price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                            if price_match:
                                price = int(price_match.group().replace(',', ''))
                                break
                
                if name:
                    extracted_products.append({
                        'name': name,
                        'price': price,
                        'index': i + 1
                    })
                    print(f"  - 상품 {i+1}: {name} - {price:,}원")
                
            except Exception as e:
                print(f"  - 상품 {i+1} 파싱 실패: {e}")
                continue
        
        print(f"\n=== 검색 결과 요약 ===")
        print(f"총 상품 수: {len(products)}")
        print(f"추출 성공: {len(extracted_products)}개")
        
        if extracted_products:
            print("✅ DV몰 검색 성공!")
        else:
            print("❌ 상품 정보 추출 실패")
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_dvmall_fixed() 