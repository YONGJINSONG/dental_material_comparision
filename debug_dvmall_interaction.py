#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 상호작용 문제 해결
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import time

def debug_dvmall_interaction():
    """DV몰 상호작용 문제 해결"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== DV몰 상호작용 문제 해결 시작 ===")
        
        # 메인 페이지로 이동
        driver.get("https://www.dvmall.co.kr")
        time.sleep(5)
        
        print(f"페이지 제목: {driver.title}")
        print(f"현재 URL: {driver.current_url}")
        
        # 모달 닫기
        try:
            driver.execute_script("""
                var modals = document.querySelectorAll('[class*="modal"], [class*="Modal"], [class*="popup"], [class*="Popup"]');
                for (var i = 0; i < modals.length; i++) {
                    if (modals[i].style.display !== 'none') {
                        modals[i].style.display = 'none';
                    }
                }
                var overlays = document.querySelectorAll('[class*="overlay"], [class*="backdrop"], [class*="dim"]');
                for (var i = 0; i < overlays.length; i++) {
                    if (overlays[i].style.display !== 'none') {
                        overlays[i].style.display = 'none';
                    }
                }
            """)
            time.sleep(2)
            print("모달 닫기 완료")
        except:
            pass
        
        # 검색창 찾기
        print("=== 검색창 찾기 ===")
        
        search_box = None
        search_selectors = [
            "input[name='searchWord']",
            ".header-pc__inp--2JFcy",
            "input[type='text']",
            "input[placeholder*='검색']",
            "input[placeholder*='상품']",
            "div[class*='search'] input",
            "div[class*='header'] input",
            "form input[type='text']"
        ]
        
        for selector in search_selectors:
            try:
                search_box = driver.find_element(By.CSS_SELECTOR, selector)
                if search_box.is_displayed() and search_box.is_enabled():
                    print(f"✅ CSS 선택자로 검색창 발견: {selector}")
                    break
            except:
                continue
        
        if not search_box:
            print("❌ 검색창을 찾을 수 없음")
            return
        
        # 검색창 상태 확인
        print("=== 검색창 상태 확인 ===")
        
        try:
            is_displayed = search_box.is_displayed()
            is_enabled = search_box.is_enabled()
            print(f"화면에 표시됨: {is_displayed}")
            print(f"활성화됨: {is_enabled}")
            
            if not is_displayed:
                print("⚠️ 검색창이 화면에 표시되지 않음")
                
                # JavaScript로 표시하기
                driver.execute_script("arguments[0].style.display = 'block';", search_box)
                driver.execute_script("arguments[0].style.visibility = 'visible';", search_box)
                driver.execute_script("arguments[0].style.opacity = '1';", search_box)
                print("JavaScript로 검색창 표시 시도")
                time.sleep(2)
                
                is_displayed = search_box.is_displayed()
                print(f"표시 시도 후 화면에 표시됨: {is_displayed}")
            
            # 검색창으로 스크롤
            driver.execute_script("arguments[0].scrollIntoView(true);", search_box)
            time.sleep(2)
            print("검색창으로 스크롤 완료")
            
        except Exception as e:
            print(f"검색창 상태 확인 실패: {e}")
        
        # 검색어 입력 시도
        print("=== 검색어 입력 시도 ===")
        
        try:
            # 방법 1: 일반적인 입력
            search_box.clear()
            search_box.send_keys("마스크")
            print("✅ 일반적인 입력 성공")
        except Exception as e:
            print(f"일반적인 입력 실패: {e}")
            
            try:
                # 방법 2: JavaScript로 입력
                driver.execute_script("arguments[0].value = '마스크';", search_box)
                print("✅ JavaScript 입력 성공")
            except Exception as e:
                print(f"JavaScript 입력 실패: {e}")
                
                try:
                    # 방법 3: 클릭 후 입력
                    driver.execute_script("arguments[0].click();", search_box)
                    time.sleep(1)
                    search_box.send_keys("마스크")
                    print("✅ 클릭 후 입력 성공")
                except Exception as e:
                    print(f"클릭 후 입력 실패: {e}")
                    return
        
        # 검색 버튼 찾기
        print("=== 검색 버튼 찾기 ===")
        
        search_btn = None
        button_selectors = [
            "img[src='/Assets/img/ico/search-red.png']",
            "button[type='submit']",
            ".search_btn",
            ".btn_search",
            "form button",
            "form input[type='submit']",
            "div[class*='search'] button",
            "div[class*='search'] img",
            "div[class*='header'] button",
            "div[class*='header'] img"
        ]
        
        for selector in button_selectors:
            try:
                search_btn = driver.find_element(By.CSS_SELECTOR, selector)
                if search_btn.is_displayed() and search_btn.is_enabled():
                    print(f"✅ CSS 선택자로 검색 버튼 발견: {selector}")
                    break
            except:
                continue
        
        if not search_btn:
            print("❌ 검색 버튼을 찾을 수 없음")
            return
        
        # 검색 버튼 클릭 시도
        print("=== 검색 버튼 클릭 시도 ===")
        
        try:
            # 방법 1: JavaScript로 클릭
            driver.execute_script("arguments[0].click();", search_btn)
            print("✅ JavaScript 클릭 성공")
        except Exception as e:
            print(f"JavaScript 클릭 실패: {e}")
            
            try:
                # 방법 2: 일반적인 클릭
                search_btn.click()
                print("✅ 일반적인 클릭 성공")
            except Exception as e:
                print(f"일반적인 클릭 실패: {e}")
                
                try:
                    # 방법 3: Enter 키로 검색
                    search_box.send_keys(Keys.RETURN)
                    print("✅ Enter 키로 검색 성공")
                except Exception as e:
                    print(f"Enter 키 검색 실패: {e}")
                    return
        
        time.sleep(5)
        
        # 검색 결과 확인
        print("=== 검색 결과 확인 ===")
        
        current_url = driver.current_url
        print(f"검색 후 URL: {current_url}")
        
        # 페이지 소스 분석
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        print(f"페이지 소스 길이: {len(driver.page_source)}")
        
        # 상품 목록 찾기
        products = []
        product_selectors = [
            '[class*="product"]',
            'div[class*="item"]', 'li[class*="item"]',
            'div[class*="goods"]', 'li[class*="goods"]',
            'div.product-item', 'div.item', 'li.product',
            'div.goods', 'div.prd_item', 'div.item_box'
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
                '.no-result', '.empty-result', '.search-empty'
            ]
            
            for selector in no_result_selectors:
                no_result = soup.select_one(selector)
                if no_result:
                    print(f"검색 결과 없음 메시지: {no_result.get_text(strip=True)}")
                    break
        else:
            print(f"✅ {len(products)}개 상품 발견")
            
            # 첫 번째 상품 정보 출력
            if products:
                first_product = products[0]
                print(f"첫 번째 상품 HTML: {first_product}")
        
        # 페이지 소스 저장
        with open("dvmall_interaction_result.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("페이지 소스 저장: dvmall_interaction_result.html")
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_dvmall_interaction() 