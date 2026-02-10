#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 직접 검색 URL 사용
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time
import urllib.parse

def debug_dvmall_direct():
    """DV몰 직접 검색 URL 사용"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== DV몰 직접 검색 URL 사용 시작 ===")
        
        # 검색어 설정
        search_keyword = "마스크"
        encoded_keyword = urllib.parse.quote(search_keyword)
        
        # 다양한 검색 URL 패턴 시도
        search_urls = [
            f"https://www.dvmall.co.kr/search?keyword={encoded_keyword}",
            f"https://www.dvmall.co.kr/search/search.php?keyword={encoded_keyword}",
            f"https://www.dvmall.co.kr/search-result?query={encoded_keyword}",
            f"https://www.dvmall.co.kr/goods/search.php?keyword={encoded_keyword}",
            f"https://www.dvmall.co.kr/product/search.php?keyword={encoded_keyword}",
            f"https://www.dvmall.co.kr/search?searchWord={encoded_keyword}",
            f"https://www.dvmall.co.kr/search?search_word={encoded_keyword}",
            f"https://www.dvmall.co.kr/search?q={encoded_keyword}"
        ]
        
        success_url = None
        
        for i, url in enumerate(search_urls):
            print(f"\n=== 검색 URL {i+1} 시도 ===")
            print(f"URL: {url}")
            
            try:
                driver.get(url)
                time.sleep(5)
                
                current_url = driver.current_url
                print(f"현재 URL: {current_url}")
                
                # 검색 결과 페이지인지 확인
                if any(keyword in current_url.lower() for keyword in ['search', 'result', 'goods', 'product']):
                    print("✅ 검색 결과 페이지로 이동 성공")
                    success_url = url
                    break
                else:
                    print("❌ 검색 결과 페이지가 아님")
                    
            except Exception as e:
                print(f"URL 접근 실패: {e}")
                continue
        
        if not success_url:
            print("❌ 모든 검색 URL 시도 실패")
            return
        
        # 검색 결과 페이지 분석
        print(f"\n=== 검색 결과 분석 ===")
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        print(f"페이지 소스 길이: {len(driver.page_source)}")
        
        # 페이지 제목 확인
        title = soup.find('title')
        if title:
            print(f"페이지 제목: {title.get_text()}")
        
        # 상품 목록 찾기
        products = []
        product_selectors = [
            '[class*="product"]',
            'div[class*="item"]', 'li[class*="item"]',
            'div[class*="goods"]', 'li[class*="goods"]',
            'div.product-item', 'div.item', 'li.product',
            'div.goods', 'div.prd_item', 'div.item_box',
            'div[class*="list"]', 'li[class*="list"]',
            'table tr', 'div[class*="row"]'
        ]
        
        for selector in product_selectors:
            products = soup.select(selector)
            if products:
                print(f"상품 컨테이너 발견: {selector} - {len(products)}개")
                break
        
        if not products:
            print("❌ 상품을 찾을 수 없음")
            
            # 검색 결과 없음 메시지 확인
            no_result_selectors = [
                'div.no-result', 'div.empty-result', 'div.search-empty',
                '.no-result', '.empty-result', '.search-empty',
                'p', 'div', 'span', 'h1', 'h2', 'h3'
            ]
            
            for selector in no_result_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    text = elem.get_text(strip=True)
                    if text and any(keyword in text for keyword in ['검색 결과', '상품이 없', '결과가 없', '찾을 수 없']):
                        print(f"검색 결과 없음 메시지: {text}")
                        break
                else:
                    continue
                break
            
            # 페이지 소스 저장
            with open("dvmall_no_products_direct.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("페이지 소스 저장: dvmall_no_products_direct.html")
            
        else:
            print(f"✅ {len(products)}개 상품 발견")
            
            # 상품 정보 추출 시도
            extracted_products = []
            
            for i, product in enumerate(products[:15]):  # 처음 15개만
                try:
                    # 상품명 추출
                    name = None
                    name_selectors = [
                        '[class*="desc"]', '[class*="name"]', '[class*="title"]',
                        'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span'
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
                        '[class*="price"]', '[class*="cost"]', '[class*="amount"]',
                        'span', 'div', 'strong', 'b', 'em', 'td'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                # 숫자 추출
                                import re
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
            
            print(f"\n=== 추출 결과 ===")
            print(f"총 상품 수: {len(products)}")
            print(f"추출 성공: {len(extracted_products)}개")
            
            if extracted_products:
                print("✅ DV몰에서 상품 정보를 성공적으로 추출했습니다!")
                
                # 가격이 있는 상품 수 계산
                price_found = sum(1 for p in extracted_products if p['price'] > 0)
                print(f"가격 발견: {price_found}개")
                print(f"가격 없음: {len(extracted_products) - price_found}개")
            else:
                print("❌ 상품 정보 추출 실패")
            
            # 페이지 소스 저장
            with open("dvmall_direct_result.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("페이지 소스 저장: dvmall_direct_result.html")
        
        # 다른 검색어로도 테스트
        print(f"\n=== 다른 검색어 테스트 ===")
        
        test_keywords = ["임플란트", "치과용 마스크", "글러브"]
        
        for keyword in test_keywords:
            print(f"\n검색어: {keyword}")
            encoded = urllib.parse.quote(keyword)
            test_url = f"https://www.dvmall.co.kr/search?keyword={encoded}"
            
            try:
                driver.get(test_url)
                time.sleep(3)
                
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                products = soup.select('[class*="product"], div[class*="item"], li[class*="item"]')
                
                if products:
                    print(f"  - {len(products)}개 상품 발견")
                    
                    # 첫 번째 상품 정보 출력
                    if products:
                        first_product = products[0]
                        name_elem = first_product.select_one('[class*="name"], h3, h4, strong')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            print(f"  - 첫 번째: {name}")
                else:
                    print(f"  - 상품 없음")
                    
            except Exception as e:
                print(f"  - 검색 실패: {e}")
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_dvmall_direct() 