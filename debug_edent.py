#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
이덴트 검색 결과 문제 디버깅 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time

def debug_edent():
    """이덴트 검색 결과 문제 디버깅"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== 이덴트 검색 결과 디버깅 시작 ===")
        
        # 메인 페이지로 이동
        driver.get("https://www.edent.co.kr")
        time.sleep(3)
        
        print("1. 메인 페이지 로드 완료")
        
        # 검색창 찾기
        search_box = driver.find_element(By.CSS_SELECTOR, "input[name='top_stx']")
        search_box.clear()
        search_box.send_keys("마스크")
        
        print("2. 검색어 입력 완료")
        
        # 검색 버튼 클릭
        search_btn = driver.find_element(By.CSS_SELECTOR, "img[src='/images/btn_sch_down.gif']")
        search_btn.click()
        time.sleep(5)
        
        print("3. 검색 실행 완료")
        
        # 결과 페이지 HTML 분석
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        print("4. HTML 파싱 완료")
        
        # 상품 링크 찾기 (기존 방식)
        product_links = soup.select('a[href*="/shop/item.php?pd_idx="]')
        print(f"5. 기존 방식으로 발견된 상품 링크 수: {len(product_links)}")
        
        # 새로운 방식으로 상품 찾기
        print("\n=== 새로운 상품 검색 방식 ===")
        
        # 테이블 기반 상품 찾기
        tables = soup.select('table')
        print(f"발견된 테이블 수: {len(tables)}")
        
        for i, table in enumerate(tables[:3]):  # 처음 3개 테이블만 확인
            print(f"\n--- 테이블 {i+1} ---")
            rows = table.select('tr')
            print(f"행 수: {len(rows)}")
            
            for j, row in enumerate(rows[:5]):  # 처음 5행만 확인
                cells = row.select('td')
                if cells:
                    print(f"  행 {j+1}: {len(cells)}개 셀")
                    
                    # 각 셀의 내용 확인
                    for k, cell in enumerate(cells[:3]):  # 처음 3개 셀만 확인
                        cell_text = cell.get_text(strip=True)
                        if cell_text and len(cell_text) > 5:
                            print(f"    셀 {k+1}: {cell_text[:50]}...")
        
        # 상품 목록 컨테이너 찾기
        print("\n=== 상품 목록 컨테이너 검색 ===")
        
        # 가능한 상품 컨테이너 선택자들
        container_selectors = [
            'div.product-list',
            'div.item-list',
            'div.goods-list',
            'table.product-table',
            'div.search-result',
            'div.list-wrap',
            'div.item-wrap'
        ]
        
        for selector in container_selectors:
            containers = soup.select(selector)
            if containers:
                print(f"{selector}: {len(containers)}개 발견")
                for container in containers[:1]:  # 첫 번째 컨테이너만 확인
                    links = container.select('a')
                    print(f"  링크 수: {len(links)}")
                    for link in links[:3]:  # 처음 3개 링크만 확인
                        href = link.get('href', '')
                        text = link.get_text(strip=True)
                        if text and len(text) > 5:
                            print(f"    링크: {text[:30]}... -> {href}")
        
        # 전체 페이지에서 상품 관련 링크 찾기
        print("\n=== 전체 페이지 상품 링크 검색 ===")
        
        all_links = soup.select('a')
        product_related_links = []
        
        for link in all_links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            
            # 상품 관련 링크 필터링
            if (href and ('item' in href or 'product' in href or 'goods' in href) and 
                text and len(text) > 5 and len(text) < 100):
                product_related_links.append((text, href))
        
        print(f"상품 관련 링크 수: {len(product_related_links)}")
        for text, href in product_related_links[:10]:  # 처음 10개만 출력
            print(f"  {text[:40]}... -> {href}")
        
        # 가격 정보가 있는 요소 찾기
        print("\n=== 가격 정보 검색 ===")
        
        price_elements = soup.select('b')  # 이덴트는 <b> 태그에 가격이 있음
        print(f"<b> 태그 수: {len(price_elements)}")
        
        for i, elem in enumerate(price_elements[:10]):  # 처음 10개만 확인
            text = elem.get_text(strip=True)
            if text and ('원' in text or '@' in text):
                print(f"  가격 요소 {i+1}: {text}")
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_edent() 