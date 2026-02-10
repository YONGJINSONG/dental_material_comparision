#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
import logging
from scraper import DentalScraper
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('denall_logged_in_parsing_test.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

def test_denall_logged_in_parsing():
    """덴올 로그인 후 검색 파싱 테스트"""
    scraper = None
    try:
        print("=== 덴올 로그인 후 검색 파싱 테스트 시작 ===")
        
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)  # 브라우저 표시
        scraper.setup_driver()
        
        # 덴올 메인 페이지로 이동
        scraper.driver.get("https://www.denall.com")
        time.sleep(3)
        
        # 로그인 상태 확인
        page_source = scraper.driver.page_source
        if "로그아웃" in page_source or "마이페이지" in page_source:
            print("✅ 덴올 로그인 상태 확인됨")
        else:
            print("❌ 덴올 로그인 상태가 아닙니다. 수동으로 로그인해주세요.")
            print("로그인 후 Enter 키를 눌러주세요...")
            input()
        
        # 테스트 검색어
        test_materials = ["마스크", "글러브", "치과용"]
        
        for material in test_materials:
            print(f"\n--- {material} 로그인 후 검색 파싱 테스트 ---")
            
            try:
                # 방법 1: 검색창을 통한 검색
                print(f"방법 1: 검색창을 통한 검색")
                
                # 검색창 찾기
                search_input = None
                search_selectors = [
                    "input[name='search_word']",
                    "input[name='keyword']",
                    "input[type='text']",
                    "input[placeholder*='검색']",
                    "#search",
                    ".search input"
                ]
                
                for selector in search_selectors:
                    try:
                        search_input = WebDriverWait(scraper.driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                        if search_input.is_displayed() and search_input.is_enabled():
                            print(f"덴올 검색창 발견: {selector}")
                            break
                    except:
                        continue
                
                if search_input:
                    # 검색 실행
                    search_input.clear()
                    search_input.send_keys(material)
                    time.sleep(1)
                    
                    # Enter 키로 검색
                    from selenium.webdriver.common.keys import Keys
                    search_input.send_keys(Keys.RETURN)
                    time.sleep(3)
                    
                    # 검색 결과 페이지 확인
                    current_url = scraper.driver.current_url
                    print(f"덴올 검색 후 URL: {current_url}")
                    
                    # 검색 결과 파싱
                    soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
                    
                    # 디버그용 HTML 저장
                    with open(f"denall_{material}_search_debug.html", "w", encoding="utf-8") as f:
                        f.write(scraper.driver.page_source)
                    print(f"덴올 검색 결과 HTML 저장: denall_{material}_search_debug.html")
                    
                    # 상품 목록 찾기 (덴올 특화 선택자)
                    products = []
                    product_selectors = [
                        '.item', '.product', '.goods', '.item-list li',
                        'div[class*="item"]', 'div[class*="product"]', 'div[class*="goods"]',
                        '.product-list .item', '.search-result .item', '.list-item',
                        'table tr', '.table tr', 'tbody tr'  # 테이블 형태일 수도 있음
                    ]
                    
                    for selector in product_selectors:
                        products = soup.select(selector)
                        if products:
                            print(f"덴올 상품 컨테이너 찾음: {selector} - {len(products)}개")
                            break
                    
                    if products:
                        results = []
                        for i, product in enumerate(products[:10]):
                            try:
                                # 상품명 추출 (덴올 특화)
                                name_selectors = [
                                    '.item-name', '.product-name', '.goods-name', '.name',
                                    'h3', 'h4', 'a[href*="product"]', '.title', '.product-title',
                                    'td:nth-child(2)', 'td:nth-child(1)', '.text', 'strong'
                                ]
                                
                                name = ""
                                for selector in name_selectors:
                                    name_elem = product.select_one(selector)
                                    if name_elem:
                                        name = name_elem.get_text(strip=True)
                                        if name and len(name) > 2:
                                            break
                                
                                if name and material.lower() in name.lower():
                                    # 가격 추출 (덴올 특화)
                                    price = 0
                                    price_selectors = [
                                        '.price', '.cost', '.amount', '.money', '.won',
                                        'td:nth-child(3)', 'td:nth-child(4)', '.text-right',
                                        'span[class*="price"]', 'div[class*="price"]'
                                    ]
                                    
                                    for price_selector in price_selectors:
                                        price_elem = product.select_one(price_selector)
                                        if price_elem:
                                            price_text = price_elem.get_text(strip=True)
                                            if price_text and any(char.isdigit() for char in price_text):
                                                price = scraper._extract_price(price_text)
                                                break
                                    
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '덴올',
                                        'note': '로그인 후 검색 결과'
                                    })
                                    print(f"덴올 상품 {i+1}: {name} - {price:,}원")
                            except Exception as e:
                                print(f"덴올 상품 {i+1} 파싱 실패: {e}")
                                continue
                        
                        if results:
                            print(f"✅ {material} 검색창 검색 성공: {len(results)}개 결과")
                        else:
                            print(f"❌ {material} 검색창 검색 결과 없음")
                    else:
                        print(f"❌ {material} 상품 목록을 찾을 수 없음")
                else:
                    print("❌ 덴올 검색창을 찾을 수 없음")
                
                # 방법 2: 직접 검색 URL 시도
                print(f"\n방법 2: 직접 검색 URL 시도")
                try:
                    from urllib.parse import quote
                    search_url = f"https://www.denall.com/search/search.do?search_word={quote(material)}"
                    scraper.driver.get(search_url)
                    time.sleep(3)
                    
                    # 검색 결과 파싱
                    soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
                    
                    # 디버그용 HTML 저장
                    with open(f"denall_{material}_direct_url_debug.html", "w", encoding="utf-8") as f:
                        f.write(scraper.driver.page_source)
                    print(f"덴올 직접 URL 검색 결과 HTML 저장: denall_{material}_direct_url_debug.html")
                    
                    # 상품 목록 찾기
                    products = soup.select('.item, .product, .goods, .item-list li, div[class*="item"]')
                    
                    if products:
                        results = []
                        for i, product in enumerate(products[:10]):
                            try:
                                name_elem = product.select_one('.name, .title, h3, h4, a, strong')
                                if name_elem:
                                    name = name_elem.get_text(strip=True)
                                    if name and len(name) > 2 and material.lower() in name.lower():
                                        # 가격 추출
                                        price = 0
                                        price_elem = product.select_one('.price, .cost, .amount')
                                        if price_elem:
                                            price_text = price_elem.get_text(strip=True)
                                            price = scraper._extract_price(price_text)
                                        
                                        results.append({
                                            'name': name,
                                            'price': price,
                                            'site': '덴올',
                                            'note': '직접 URL 검색 결과'
                                        })
                                        print(f"덴올 직접 URL 상품 {i+1}: {name} - {price:,}원")
                            except:
                                continue
                        
                        if results:
                            print(f"✅ {material} 직접 URL 검색 성공: {len(results)}개 결과")
                        else:
                            print(f"❌ {material} 직접 URL 검색 결과 없음")
                    else:
                        print(f"❌ {material} 직접 URL 상품 목록을 찾을 수 없음")
                        
                except Exception as e:
                    print(f"❌ {material} 직접 URL 검색 중 오류: {e}")
                
            except Exception as e:
                print(f"❌ {material} 전체 검색 과정 중 오류: {e}")
            
            time.sleep(2)  # 검색 간격
        
        print("\n=== 덴올 로그인 후 검색 파싱 테스트 완료 ===")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")
        logging.error(f"테스트 오류: {e}", exc_info=True)
        
    finally:
        if scraper:
            scraper.close()
            print("브라우저 종료됨")

if __name__ == "__main__":
    test_denall_logged_in_parsing() 