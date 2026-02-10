#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 실제 검색 페이지 찾기 및 테스트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import os

def debug_bluepharm_search():
    """블루팜코리아 검색 기능 디버깅"""
    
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
        print("=== 블루팜코리아 검색 기능 디버깅 ===")
        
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
        
        # 4. 다양한 검색 URL 시도
        search_urls = [
            "https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word=마스크",
            "https://bluepharmkorea.co.kr/?pn=product.search.list&search_word=마스크",
            "https://bluepharmkorea.co.kr/?pn=product.search&search_word=마스크",
            "https://bluepharmkorea.co.kr/?pn=search&search_word=마스크",
            "https://bluepharmkorea.co.kr/?pn=product.list&search_word=마스크",
            "https://bluepharmkorea.co.kr/product/search?search_word=마스크",
            "https://bluepharmkorea.co.kr/search?search_word=마스크",
            "https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=all&search_word=마스크"
        ]
        
        print("\n3. 다양한 검색 URL 테스트...")
        
        for i, url in enumerate(search_urls, 1):
            try:
                print(f"\n{i}. URL 테스트: {url}")
                driver.get(url)
                time.sleep(3)
                
                # 알림창 확인
                try:
                    alert = driver.switch_to.alert
                    alert_text = alert.text
                    print(f"  알림창: {alert_text}")
                    alert.accept()
                    time.sleep(1)
                except:
                    print("  알림창 없음")
                
                # 페이지 분석
                current_url = driver.current_url
                page_title = driver.title
                page_source = driver.page_source
                
                print(f"  현재 URL: {current_url}")
                print(f"  페이지 제목: {page_title}")
                
                # 검색 결과 확인
                if "검색결과" in page_source or "상품" in page_source or "product" in page_source.lower():
                    print("  ✅ 검색 결과 페이지로 판단됨")
                    
                    # 상품 목록 찾기
                    product_selectors = [
                        ".item", ".product", ".goods", ".item-list li",
                        "div[class*='item']", "div[class*='product']", "div[class*='goods']",
                        ".product-list .item", ".search-result .item", "tr[bgcolor]"
                    ]
                    
                    products_found = 0
                    for selector in product_selectors:
                        try:
                            products = driver.find_elements(By.CSS_SELECTOR, selector)
                            if products:
                                products_found = len(products)
                                print(f"  상품 컨테이너 발견: {selector} - {products_found}개")
                                break
                        except:
                            continue
                    
                    if products_found > 0:
                        print(f"  ✅ 상품 {products_found}개 발견!")
                        
                        # 디버그 페이지 저장
                        debug_filename = f"bluepharm_search_debug_{i}.html"
                        with open(debug_filename, "w", encoding="utf-8") as f:
                            f.write(page_source)
                        print(f"  디버그 페이지 저장: {debug_filename}")
                        
                        # 첫 번째 상품 정보 추출 시도
                        try:
                            first_product = products[0]
                            name_selectors = [".item-name", ".product-name", ".goods-name", ".name", "h3", "h4", "a"]
                            price_selectors = [".price", ".cost", ".amount", ".won"]
                            
                            name = ""
                            for selector in name_selectors:
                                try:
                                    name_elem = first_product.find_element(By.CSS_SELECTOR, selector)
                                    name = name_elem.text.strip()
                                    if name:
                                        break
                                except:
                                    continue
                            
                            price = ""
                            for selector in price_selectors:
                                try:
                                    price_elem = first_product.find_element(By.CSS_SELECTOR, selector)
                                    price = price_elem.text.strip()
                                    if price:
                                        break
                                except:
                                    continue
                            
                            if name:
                                print(f"  첫 번째 상품: {name} - {price}")
                            
                        except Exception as e:
                            print(f"  상품 정보 추출 실패: {e}")
                        
                        break  # 성공한 URL을 찾았으므로 중단
                    else:
                        print("  ❌ 상품을 찾을 수 없음")
                else:
                    print("  ❌ 검색 결과 페이지가 아님")
                
            except Exception as e:
                print(f"  오류: {e}")
        
        # 5. 상품 목록 페이지 직접 접근
        print("\n4. 상품 목록 페이지 직접 접근...")
        product_list_urls = [
            "https://bluepharmkorea.co.kr/?pn=product.list",
            "https://bluepharmkorea.co.kr/?pn=product.list&category=",
            "https://bluepharmkorea.co.kr/?pn=product.list&category=all"
        ]
        
        for i, url in enumerate(product_list_urls, 1):
            try:
                print(f"\n{i}. 상품 목록 URL: {url}")
                driver.get(url)
                time.sleep(3)
                
                # 알림창 확인
                try:
                    alert = driver.switch_to.alert
                    alert_text = alert.text
                    print(f"  알림창: {alert_text}")
                    alert.accept()
                    time.sleep(1)
                except:
                    print("  알림창 없음")
                
                page_source = driver.page_source
                if "상품" in page_source or "product" in page_source.lower():
                    print("  ✅ 상품 목록 페이지로 판단됨")
                    
                    # 디버그 페이지 저장
                    debug_filename = f"bluepharm_product_list_{i}.html"
                    with open(debug_filename, "w", encoding="utf-8") as f:
                        f.write(page_source)
                    print(f"  디버그 페이지 저장: {debug_filename}")
                    break
                else:
                    print("  ❌ 상품 목록 페이지가 아님")
                
            except Exception as e:
                print(f"  오류: {e}")
        
    except Exception as e:
        print(f"디버깅 중 오류 발생: {e}")
    
    finally:
        driver.quit()
        print("\n=== 디버깅 완료 ===")

if __name__ == "__main__":
    debug_bluepharm_search() 