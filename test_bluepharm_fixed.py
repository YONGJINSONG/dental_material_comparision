#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
import logging
from scraper import DentalScraper
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, ElementNotInteractableException, StaleElementReferenceException

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bluepharm_fixed_test.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

def test_bluepharm_fixed():
    """블루팜코리아 수정된 검색 테스트"""
    scraper = None
    try:
        print("=== 블루팜코리아 수정된 검색 테스트 시작 ===")
        
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)  # 브라우저 표시
        scraper.setup_driver()
        
        # 테스트 검색어들
        test_materials = ["마스크", "글러브", "치과용"]
        
        for material in test_materials:
            print(f"\n--- {material} 수정된 검색 테스트 ---")
            
            try:
                # 블루팜코리아 메인 페이지로 이동
                scraper.driver.get("https://bluepharmkorea.co.kr/")
                time.sleep(3)
                
                # 알림창 처리
                try:
                    alert = scraper.driver.switch_to.alert
                    alert.accept()
                    time.sleep(0.5)
                except:
                    pass
                
                # 모달 창 처리
                scraper._handle_popups_and_modals()
                
                # 검색창 찾기 (개선된 방법)
                search_input = None
                search_selectors = [
                    "input[name='search_word']",
                    "input#search-form",
                    "input.search_word",
                    "input[placeholder*='필요한 기획전']",
                    "input[type='text']",
                    "input[type='search']",
                    "#search",
                    ".search input"
                ]
                
                for selector in search_selectors:
                    try:
                        # 명시적 대기 사용
                        search_input = WebDriverWait(scraper.driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                        
                        # 요소가 실제로 상호작용 가능한지 확인
                        if search_input.is_displayed() and search_input.is_enabled():
                            print(f"블루팜코리아 검색창 발견: {selector}")
                            break
                        else:
                            search_input = None
                    except (TimeoutException, ElementNotInteractableException, StaleElementReferenceException):
                        continue
                
                if not search_input:
                    print("❌ 블루팜코리아 검색창을 찾을 수 없음")
                    continue
                
                # 검색 실행 (개선된 방법)
                try:
                    # 기존 내용 클리어 (JavaScript 사용)
                    scraper.driver.execute_script("arguments[0].value = '';", search_input)
                    time.sleep(0.5)
                    
                    # 검색어 입력 (JavaScript 사용)
                    scraper.driver.execute_script(f"arguments[0].value = '{material}';", search_input)
                    time.sleep(0.5)
                    
                    # 검색 버튼 찾기 및 클릭
                    search_button = None
                    button_selectors = [
                        "input[type='submit']",
                        "button[type='submit']",
                        "button.search",
                        ".search button",
                        "input[value*='검색']",
                        "button:contains('검색')"
                    ]
                    
                    for selector in button_selectors:
                        try:
                            search_button = scraper.driver.find_element(By.CSS_SELECTOR, selector)
                            if search_button.is_displayed() and search_button.is_enabled():
                                print(f"블루팜코리아 검색 버튼 발견: {selector}")
                                break
                        except:
                            continue
                    
                    if search_button:
                        # JavaScript로 클릭
                        scraper.driver.execute_script("arguments[0].click();", search_button)
                    else:
                        # Enter 키로 검색
                        from selenium.webdriver.common.keys import Keys
                        search_input.send_keys(Keys.RETURN)
                    
                    time.sleep(3)
                    
                    # 검색 결과 페이지 확인
                    current_url = scraper.driver.current_url
                    print(f"블루팜코리아 검색 후 URL: {current_url}")
                    
                    # 검색 결과 파싱
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
                    
                    # 디버그용 HTML 저장
                    with open(f"bluepharm_{material}_search_debug.html", "w", encoding="utf-8") as f:
                        f.write(scraper.driver.page_source)
                    print(f"블루팜코리아 검색 결과 HTML 저장: bluepharm_{material}_search_debug.html")
                    
                    # 상품 목록 찾기
                    products = []
                    product_selectors = [
                        '.item', '.product', '.goods', '[class*="item"]', '[class*="product"]',
                        'li[class*="item"]', 'div[class*="item"]', '.product-item', '.item-display',
                        '.list-item', '.goods-item', 'div[class*="goods"]', 'li[class*="goods"]'
                    ]
                    
                    for selector in product_selectors:
                        products = soup.select(selector)
                        if products:
                            print(f"블루팜코리아 상품 컨테이너 찾음: {selector} - {len(products)}개")
                            break
                    
                    if products:
                        results = []
                        for i, product in enumerate(products[:10]):
                            try:
                                # 상품명 추출
                                name_elem = product.select_one('.name, .title, h3, h4, a, strong, b, [class*="name"]')
                                if name_elem:
                                    name = name_elem.get_text(strip=True)
                                    if name and len(name) > 2:
                                        # 잘못된 상품명 필터링
                                        invalid_names = [
                                            '더보기', '상세보기', '구매하기', '장바구니 담기', '바로가기',
                                            '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                            '문의 제목', '문의 내용', '첨부파일', '닫기', '확인',
                                            '취소', '이전', '다음', '처음', '마지막', '페이지',
                                            '개', '원', '수량', '가격', '상품', '제품', '품목'
                                        ]
                                        
                                        is_invalid = False
                                        for invalid in invalid_names:
                                            if invalid in name or name == invalid:
                                                is_invalid = True
                                                break
                                        
                                        # 숫자만으로 구성된 이름도 제외
                                        if name.isdigit() or name.replace(',', '').replace('.', '').isdigit():
                                            is_invalid = True
                                        
                                        if not is_invalid:
                                            # 가격 추출
                                            price = 0
                                            price_elem = product.select_one('.price, .cost, [class*="price"]')
                                            if price_elem:
                                                price_text = price_elem.get_text(strip=True)
                                                price = scraper._extract_price(price_text)
                                            
                                            if price is not None and price > 0:
                                                results.append({
                                                    'name': name,
                                                    'price': price,
                                                    'site': '블루팜코리아'
                                                })
                                                print(f"블루팜코리아 상품 {i+1}: {name} - {price:,}원")
                            except Exception as e:
                                print(f"블루팜코리아 상품 {i+1} 파싱 실패: {e}")
                                continue
                        
                        if results:
                            print(f"✅ {material} 검색 성공: {len(results)}개 결과")
                        else:
                            print(f"❌ {material} 검색 결과 없음")
                    else:
                        print(f"❌ {material} 상품 목록을 찾을 수 없음")
                        
                except Exception as e:
                    print(f"❌ {material} 검색 실행 중 오류: {e}")
                
            except Exception as e:
                print(f"❌ {material} 전체 검색 과정 중 오류: {e}")
            
            time.sleep(2)  # 검색 간격
        
        print("\n=== 블루팜코리아 수정된 검색 테스트 완료 ===")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")
        logging.error(f"테스트 오류: {e}", exc_info=True)
        
    finally:
        if scraper:
            scraper.close()
            print("브라우저 종료됨")

if __name__ == "__main__":
    test_bluepharm_fixed() 