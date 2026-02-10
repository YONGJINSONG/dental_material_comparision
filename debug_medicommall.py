#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 가격 표시 문제 디버깅 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time

def debug_medicommall():
    """메디컴몰 가격 표시 문제 디버깅"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== 메디컴몰 가격 디버깅 시작 ===")
        
        # 메인 페이지로 이동
        driver.get("https://www.medicommall.co.kr")
        time.sleep(3)
        
        print("1. 메인 페이지 로드 완료")
        
        # 검색창 찾기
        search_box = driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
        search_box.clear()
        search_box.send_keys("마스크")
        
        print("2. 검색어 입력 완료")
        
        # 검색 버튼 클릭
        search_btn = driver.find_element(By.CSS_SELECTOR, "input#btnSearchTop")
        search_btn.click()
        time.sleep(5)
        
        print("3. 검색 실행 완료")
        
        # 결과 페이지 HTML 분석
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        print("4. HTML 파싱 완료")
        
        # 상품 목록 찾기
        products = soup.select('div.item-display li')
        print(f"5. 발견된 상품 수: {len(products)}")
        
        for i, product in enumerate(products[:5]):  # 처음 5개만 분석
            print(f"\n--- 상품 {i+1} ---")
            
            # 상품명
            name_elem = product.select_one('div.txt strong')
            if name_elem:
                name = name_elem.get_text(strip=True)
                print(f"상품명: {name}")
            else:
                print("상품명: 찾을 수 없음")
            
            # 가격 정보
            price_elem = product.select_one('div.price span.cost strong')
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                print(f"가격 텍스트: {price_text}")
                
                # 가격 요소의 부모 구조 확인
                price_parent = price_elem.find_parent('div', class_='price')
                if price_parent:
                    print(f"가격 부모 HTML: {price_parent}")
            else:
                print("가격: 찾을 수 없음")
                
                # 대안 가격 선택자들 시도
                alt_price_selectors = [
                    'div.price strong',
                    'div.price em',
                    'div.price span',
                    'span.price',
                    'em.price',
                    'strong.price'
                ]
                
                for selector in alt_price_selectors:
                    alt_price = product.select_one(selector)
                    if alt_price:
                        print(f"대안 가격 ({selector}): {alt_price.get_text(strip=True)}")
                        break
        
        # 전체 HTML 구조 확인
        print("\n=== 전체 상품 목록 HTML 구조 ===")
        item_display = soup.select_one('div.item-display')
        if item_display:
            print(item_display.prettify()[:2000])  # 처음 2000자만 출력
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_medicommall() 