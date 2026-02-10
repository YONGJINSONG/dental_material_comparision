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
        logging.FileHandler('denall_manual_parsing_test.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

def test_denall_manual_parsing():
    """덴올 수동 로그인 후 검색 파싱 테스트"""
    scraper = None
    try:
        print("=== 덴올 수동 로그인 후 검색 파싱 테스트 시작 ===")
        print("⚠️  이 테스트는 수동으로 덴올에 로그인해야 합니다.")
        print("1. 브라우저가 열리면 덴올(https://www.denall.com)에 수동으로 로그인하세요.")
        print("2. 로그인 후 '마스크'를 검색하세요.")
        print("3. 검색 결과 페이지에서 Enter 키를 눌러주세요.")
        
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)  # 브라우저 표시
        scraper.setup_driver()
        
        # 덴올 메인 페이지로 이동
        scraper.driver.get("https://www.denall.com")
        time.sleep(3)
        
        # 사용자에게 수동 로그인 및 검색 요청
        print("\n🔍 덴올에 로그인하고 '마스크'를 검색한 후 Enter 키를 눌러주세요...")
        input()
        
        # 현재 페이지 URL 확인
        current_url = scraper.driver.current_url
        print(f"현재 URL: {current_url}")
        
        # 페이지 소스 분석
        page_source = scraper.driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # 디버그용 HTML 저장
        with open("denall_manual_search_debug.html", "w", encoding="utf-8") as f:
            f.write(page_source)
        print("덴올 검색 결과 HTML 저장: denall_manual_search_debug.html")
        
        # HTML 구조 분석
        print("\n=== HTML 구조 분석 ===")
        
        # 1. 모든 테이블 찾기
        tables = soup.find_all('table')
        print(f"테이블 개수: {len(tables)}")
        for i, table in enumerate(tables):
            print(f"테이블 {i+1}: {len(table.find_all('tr'))}행")
        
        # 2. 모든 div 찾기 (상품 관련)
        product_divs = soup.find_all('div', class_=lambda x: x and any(keyword in x.lower() for keyword in ['item', 'product', 'goods', 'list']))
        print(f"상품 관련 div 개수: {len(product_divs)}")
        
        # 3. 모든 li 찾기
        list_items = soup.find_all('li')
        print(f"li 개수: {len(list_items)}")
        
        # 4. 모든 링크 찾기 (상품 관련)
        product_links = soup.find_all('a', href=lambda x: x and any(keyword in x.lower() for keyword in ['product', 'goods', 'item']))
        print(f"상품 관련 링크 개수: {len(product_links)}")
        
        # 5. 텍스트에서 "마스크" 포함된 요소 찾기
        mask_elements = []
        for element in soup.find_all(text=lambda text: text and '마스크' in text):
            parent = element.parent
            if parent:
                mask_elements.append(parent)
        
        print(f"'마스크' 텍스트 포함 요소 개수: {len(mask_elements)}")
        
        # 6. 가격 관련 요소 찾기
        price_elements = soup.find_all(text=lambda text: text and any(keyword in text for keyword in ['원', '₩', '가격', 'price']))
        print(f"가격 관련 텍스트 개수: {len(price_elements)}")
        
        # 실제 파싱 시도
        print("\n=== 실제 파싱 시도 ===")
        
        # 방법 1: 테이블 기반 파싱
        print("방법 1: 테이블 기반 파싱")
        for i, table in enumerate(tables):
            rows = table.find_all('tr')
            if len(rows) > 1:  # 헤더 + 데이터 행이 있는 경우
                print(f"테이블 {i+1} 분석:")
                for j, row in enumerate(rows[:5]):  # 상위 5행만
                    cells = row.find_all(['td', 'th'])
                    if cells:
                        row_text = ' | '.join([cell.get_text(strip=True) for cell in cells])
                        print(f"  행 {j+1}: {row_text}")
        
        # 방법 2: div 기반 파싱
        print("\n방법 2: div 기반 파싱")
        for i, div in enumerate(product_divs[:5]):  # 상위 5개만
            print(f"div {i+1}: {div.get('class', 'no-class')}")
            # div 내부의 텍스트 추출
            text_content = div.get_text(strip=True)
            if text_content and len(text_content) > 10:
                print(f"  내용: {text_content[:100]}...")
        
        # 방법 3: 링크 기반 파싱
        print("\n방법 3: 링크 기반 파싱")
        for i, link in enumerate(product_links[:5]):  # 상위 5개만
            href = link.get('href', '')
            text = link.get_text(strip=True)
            print(f"링크 {i+1}: {text} -> {href}")
        
        # 방법 4: "마스크" 포함 요소 파싱
        print("\n방법 4: '마스크' 포함 요소 파싱")
        for i, element in enumerate(mask_elements[:5]):  # 상위 5개만
            text = element.get_text(strip=True)
            tag_name = element.name
            classes = element.get('class', [])
            print(f"요소 {i+1} ({tag_name}): {text}")
            if classes:
                print(f"  클래스: {classes}")
        
        # 방법 5: 가격 요소 파싱
        print("\n방법 5: 가격 요소 파싱")
        for i, element in enumerate(price_elements[:5]):  # 상위 5개만
            parent = element.parent
            if parent:
                parent_text = parent.get_text(strip=True)
                print(f"가격 {i+1}: {parent_text}")
        
        print("\n=== HTML 구조 분석 완료 ===")
        print("위의 분석 결과를 바탕으로 파싱 로직을 개선할 수 있습니다.")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")
        logging.error(f"테스트 오류: {e}", exc_info=True)
        
    finally:
        if scraper:
            print("\n브라우저를 닫으시겠습니까? (y/n): ", end="")
            choice = input().lower()
            if choice == 'y':
                scraper.close()
                print("브라우저 종료됨")
            else:
                print("브라우저를 열어둡니다.")

if __name__ == "__main__":
    test_denall_manual_parsing() 