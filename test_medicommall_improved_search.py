#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
import logging
from scraper import DentalScraper
from bs4 import BeautifulSoup
from urllib.parse import quote

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('medicommall_improved_search_test.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

def test_medicommall_improved_search():
    """메디컴몰 개선된 검색 테스트"""
    scraper = None
    try:
        print("=== 메디컴몰 개선된 검색 테스트 시작 ===")
        
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)  # 브라우저 표시
        scraper.setup_driver()
        
        # 새로운 GD5SESSID 쿠키 설정
        new_gd5sessid = "29kmdtr2laf3n0g62dfetm9gdvcinutq05ljc22lb25h928dqhgcqvpmptj3vbasc1mqrbku24cbsl0rpp0jhcdkvr5qu936m0osot2"
        
        print(f"새로운 GD5SESSID 설정: {new_gd5sessid[:20]}...")
        
        # 쿠키 설정
        cookie_success = scraper.set_medicommall_cookie(new_gd5sessid)
        
        if cookie_success:
            print("✅ 메디컴몰 쿠키 설정 성공")
        else:
            print("❌ 메디컴몰 쿠키 설정 실패")
        
        # 테스트 검색어들 (더 구체적인 검색어 사용)
        test_materials = [
            "니트릴장갑", "라텍스장갑", "치과용장갑",
            "KF94마스크", "KF80마스크", "치과용마스크",
            "치과용기구", "치과용재료", "치과용품"
        ]
        
        for material in test_materials:
            print(f"\n--- {material} 개선된 검색 테스트 ---")
            
            # 방법 1: 직접 검색 URL 시도
            try:
                print(f"방법 1: 직접 검색 URL 시도")
                search_url = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={quote(material)}&recentCount=10"
                scraper.driver.get(search_url)
                time.sleep(3)
                
                # 모달 창 처리
                scraper._handle_popups_and_modals()
                
                # 검색 결과 파싱
                soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
                
                # "상품이 존재하지 않습니다" 메시지 확인
                no_data_elem = soup.select_one('.no-data')
                if no_data_elem and "상품이 존재하지 않습니다" in no_data_elem.get_text():
                    print(f"❌ {material} 직접 URL 검색 결과 없음")
                else:
                    # 상품 목록 찾기
                    products = []
                    product_selectors = [
                        'div.item-display li', '.item', '.product', '[class*="item"]', '[class*="product"]',
                        'li[class*="item"]', 'div[class*="item"]', '.product-item', '.item-display',
                        '.search-result .item', '.list-item', '.goods-item'
                    ]
                    
                    for selector in product_selectors:
                        products = soup.select(selector)
                        if products:
                            print(f"메디컴몰 상품 컨테이너 찾음: {selector} - {len(products)}개")
                            break
                    
                    if products:
                        results = []
                        for i, product in enumerate(products[:10]):
                            try:
                                # 상품명 추출
                                name_elem = product.select_one('div.txt strong, .name, .title, h3, h4, a')
                                if name_elem:
                                    name = name_elem.get_text(strip=True)
                                    if name and len(name) > 2:
                                        # 가격 추출
                                        price = 0
                                        price_selectors = [
                                            'div.price span.cost strong', 'div.price strong',
                                            'div.price span.cost', 'div.price', 'span.cost strong',
                                            'span.cost', 'div.price span', 'div.price em', 'div.price b'
                                        ]
                                        
                                        for price_selector in price_selectors:
                                            price_elem = product.select_one(price_selector)
                                            if price_elem:
                                                price_text = price_elem.get_text(strip=True)
                                                if price_text and any(char.isdigit() for char in price_text):
                                                    price = scraper._extract_price(price_text)
                                                    break
                                        
                                        if price > 0:
                                            results.append({
                                                'name': name,
                                                'price': price,
                                                'site': '메디컴몰'
                                            })
                                            print(f"메디컴몰 상품 {i+1}: {name} - {price:,}원")
                            except Exception as e:
                                print(f"메디컴몰 상품 {i+1} 파싱 실패: {e}")
                                continue
                        
                        if results:
                            print(f"✅ {material} 직접 URL 검색 성공: {len(results)}개 결과")
                        else:
                            print(f"❌ {material} 직접 URL 검색 결과 없음")
                    else:
                        print(f"❌ {material} 직접 URL 상품 목록을 찾을 수 없음")
                        
            except Exception as e:
                print(f"❌ {material} 직접 URL 검색 중 오류: {e}")
            
            # 방법 2: 카테고리별 검색 시도
            try:
                print(f"방법 2: 카테고리별 검색 시도")
                
                # 카테고리별 URL 시도
                category_urls = [
                    f"https://www.medicommall.co.kr/goods/goods_list.php?category=001",
                    f"https://www.medicommall.co.kr/goods/goods_list.php?category=002",
                    f"https://www.medicommall.co.kr/goods/goods_list.php?category=003",
                    f"https://www.medicommall.co.kr/goods/goods_list.php?category=004"
                ]
                
                for category_url in category_urls:
                    scraper.driver.get(category_url)
                    time.sleep(2)
                    
                    # 모달 창 처리
                    scraper._handle_popups_and_modals()
                    
                    # 페이지 소스에서 상품 정보 추출
                    soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
                    
                    # 상품 목록 찾기
                    products = soup.select('div.item-display li, .item, .product, [class*="item"]')
                    
                    if products:
                        results = []
                        for i, product in enumerate(products[:5]):
                            try:
                                name_elem = product.select_one('div.txt strong, .name, .title, h3, h4, a')
                                if name_elem:
                                    name = name_elem.get_text(strip=True)
                                    if name and len(name) > 2 and material.lower() in name.lower():
                                        # 가격 추출
                                        price = 0
                                        price_elem = product.select_one('div.price span.cost strong, div.price strong')
                                        if price_elem:
                                            price_text = price_elem.get_text(strip=True)
                                            price = scraper._extract_price(price_text)
                                        
                                        if price > 0:
                                            results.append({
                                                'name': name,
                                                'price': price,
                                                'site': '메디컴몰'
                                            })
                                            print(f"메디컴몰 카테고리 상품 {i+1}: {name} - {price:,}원")
                            except:
                                continue
                        
                        if results:
                            print(f"✅ {material} 카테고리 검색 성공: {len(results)}개 결과")
                            break
                
                if not results:
                    print(f"❌ {material} 카테고리 검색 결과 없음")
                    
            except Exception as e:
                print(f"❌ {material} 카테고리 검색 중 오류: {e}")
            
            # 방법 3: 메인 페이지에서 전체 상품 검색
            try:
                print(f"방법 3: 메인 페이지 전체 상품 검색")
                
                scraper.driver.get("https://www.medicommall.co.kr")
                time.sleep(3)
                
                # 모달 창 처리
                scraper._handle_popups_and_modals()
                
                # 페이지 소스에서 상품 정보 추출
                soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
                
                # 메인 페이지의 상품 목록 찾기
                products = soup.select('div.item-display li, .item, .product, [class*="item"]')
                
                if products:
                    results = []
                    for i, product in enumerate(products[:10]):
                        try:
                            name_elem = product.select_one('div.txt strong, .name, .title, h3, h4, a')
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2 and material.lower() in name.lower():
                                    # 가격 추출
                                    price = 0
                                    price_elem = product.select_one('div.price span.cost strong, div.price strong')
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        price = scraper._extract_price(price_text)
                                    
                                    if price > 0:
                                        results.append({
                                            'name': name,
                                            'price': price,
                                            'site': '메디컴몰'
                                        })
                                        print(f"메디컴몰 메인 상품 {i+1}: {name} - {price:,}원")
                        except:
                            continue
                    
                    if results:
                        print(f"✅ {material} 메인 페이지 검색 성공: {len(results)}개 결과")
                    else:
                        print(f"❌ {material} 메인 페이지 검색 결과 없음")
                else:
                    print(f"❌ {material} 메인 페이지 상품 목록을 찾을 수 없음")
                    
            except Exception as e:
                print(f"❌ {material} 메인 페이지 검색 중 오류: {e}")
            
            time.sleep(2)  # 검색 간격
        
        print("\n=== 메디컴몰 개선된 검색 테스트 완료 ===")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")
        logging.error(f"테스트 오류: {e}", exc_info=True)
        
    finally:
        if scraper:
            scraper.close()
            print("브라우저 종료됨")

if __name__ == "__main__":
    test_medicommall_improved_search() 