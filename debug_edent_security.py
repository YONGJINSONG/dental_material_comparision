#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
이덴트 보안 절차 문제 해결 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time

def debug_edent_security():
    """이덴트 보안 절차 문제 해결"""
    
    # Edge 옵션 설정 (보안 우회를 위한 추가 옵션)
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    edge_options.add_argument("--disable-blink-features=AutomationControlled")
    edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    edge_options.add_experimental_option('useAutomationExtension', False)
    
    # User-Agent 설정
    edge_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    # JavaScript 실행으로 자동화 감지 방지
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        print("=== 이덴트 보안 절차 문제 해결 시작 ===")
        
        # 메인 페이지로 이동
        driver.get("https://www.edent.co.kr")
        time.sleep(3)
        
        print("1. 메인 페이지 로드 완료")
        
        # 현재 페이지 확인
        current_url = driver.current_url
        print(f"현재 URL: {current_url}")
        
        # 보안 페이지인지 확인
        page_source = driver.page_source
        if "자동등록방지를 위해 보안절차를 거치고 있습니다" in page_source:
            print("⚠️ 보안 절차 페이지 감지됨")
            
            # 보안 페이지에서 대기
            print("2. 보안 절차 대기 중...")
            time.sleep(10)  # 10초 대기
            
            # 페이지 새로고침
            driver.refresh()
            time.sleep(5)
            
            # 다시 확인
            page_source = driver.page_source
            if "자동등록방지를 위해 보안절차를 거치고 있습니다" in page_source:
                print("⚠️ 여전히 보안 절차 페이지에 있음")
                
                # 직접 검색 URL로 이동 시도
                search_url = "https://edent.co.kr/search/search.php?top_search_sca_cookie=&inc_wish=1&top_stx=%EB%A7%88%EC%8A%A4%ED%81%AC&top_sca=5"
                print(f"3. 직접 검색 URL로 이동: {search_url}")
                driver.get(search_url)
                time.sleep(5)
                
                # 다시 확인
                page_source = driver.page_source
                if "자동등록방지를 위해 보안절차를 거치고 있습니다" in page_source:
                    print("❌ 보안 절차를 우회할 수 없음")
                    return
                else:
                    print("✅ 검색 페이지 접근 성공")
            else:
                print("✅ 보안 절차 통과")
        else:
            print("✅ 정상 페이지 접근")
        
        # 검색창 찾기 및 검색 실행
        try:
            # 검색창이 있는지 확인
            search_box = driver.find_element(By.CSS_SELECTOR, "input[name='top_stx']")
            print("4. 검색창 발견")
            
            # 검색어 입력
            search_box.clear()
            search_box.send_keys("마스크")
            print("5. 검색어 입력 완료")
            
            # 검색 버튼 클릭
            search_btn = driver.find_element(By.CSS_SELECTOR, "img[src='/images/btn_sch_down.gif']")
            search_btn.click()
            time.sleep(5)
            
            print("6. 검색 실행 완료")
            
            # 결과 페이지 확인
            current_url = driver.current_url
            print(f"검색 후 URL: {current_url}")
            
            # 결과 파싱
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # 상품 링크 찾기
            product_links = soup.select('a[href*="/shop/item.php?pd_idx="]')
            print(f"7. 발견된 상품 링크 수: {len(product_links)}")
            
            # 가격 정보 찾기
            price_elements = soup.select('b')
            price_texts = []
            for elem in price_elements:
                text = elem.get_text(strip=True)
                if text and ('원' in text or '@' in text):
                    price_texts.append(text)
            
            print(f"8. 발견된 가격 요소 수: {len(price_texts)}")
            
            # 처음 5개 상품과 가격 출력
            for i in range(min(5, len(product_links), len(price_texts))):
                name = product_links[i].get_text(strip=True)
                price = price_texts[i]
                print(f"  상품 {i+1}: {name} - {price}")
            
        except Exception as e:
            print(f"검색 중 오류: {e}")
            
            # 직접 검색 URL로 재시도
            try:
                search_url = "https://edent.co.kr/search/search.php?top_search_sca_cookie=&inc_wish=1&top_stx=%EB%A7%88%EC%8A%A4%ED%81%AC&top_sca=5"
                driver.get(search_url)
                time.sleep(5)
                
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                product_links = soup.select('a[href*="/shop/item.php?pd_idx="]')
                print(f"직접 URL 접근 후 상품 수: {len(product_links)}")
                
            except Exception as e2:
                print(f"직접 URL 접근 실패: {e2}")
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_edent_security() 