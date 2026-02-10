#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 최종 문제 해결
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from bs4 import BeautifulSoup
import time

def debug_dvmall_final():
    """DV몰 최종 문제 해결"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== DV몰 최종 문제 해결 시작 ===")
        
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
        search_box = driver.find_element(By.CSS_SELECTOR, "input[name='searchWord']")
        print("✅ 검색창 발견")
        
        # 검색창 상태 확인 및 수정
        try:
            is_displayed = search_box.is_displayed()
            print(f"검색창 표시 상태: {is_displayed}")
            
            if not is_displayed:
                # 검색창을 표시하기 위한 다양한 방법 시도
                driver.execute_script("""
                    var searchBox = document.querySelector('input[name="searchWord"]');
                    if (searchBox) {
                        searchBox.style.display = 'block';
                        searchBox.style.visibility = 'visible';
                        searchBox.style.opacity = '1';
                        searchBox.style.position = 'static';
                        searchBox.style.zIndex = '9999';
                    }
                """)
                time.sleep(2)
                print("검색창 표시 시도 완료")
        except Exception as e:
            print(f"검색창 상태 확인 실패: {e}")
        
        # 검색창으로 스크롤
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", search_box)
        time.sleep(2)
        print("검색창으로 스크롤 완료")
        
        # 검색어 입력 (다양한 방법 시도)
        search_keyword = "마스크"
        print(f"검색어 입력 시도: {search_keyword}")
        
        # 방법 1: JavaScript로 값 설정
        driver.execute_script(f"arguments[0].value = '{search_keyword}';", search_box)
        time.sleep(1)
        
        # 방법 2: 이벤트 발생
        driver.execute_script("""
            var searchBox = arguments[0];
            var event = new Event('input', { bubbles: true });
            searchBox.dispatchEvent(event);
            var changeEvent = new Event('change', { bubbles: true });
            searchBox.dispatchEvent(changeEvent);
        """, search_box)
        time.sleep(1)
        
        # 입력된 값 확인
        input_value = driver.execute_script("return arguments[0].value;", search_box)
        print(f"입력된 값: '{input_value}'")
        
        if input_value != search_keyword:
            print("⚠️ 검색어가 제대로 입력되지 않음")
            
            # 방법 3: 클릭 후 입력
            try:
                driver.execute_script("arguments[0].click();", search_box)
                time.sleep(1)
                search_box.clear()
                search_box.send_keys(search_keyword)
                print("클릭 후 입력 시도 완료")
            except Exception as e:
                print(f"클릭 후 입력 실패: {e}")
        
        # 검색 버튼 찾기 및 클릭
        search_btn = driver.find_element(By.CSS_SELECTOR, "img[src='/Assets/img/ico/search-red.png']")
        print("✅ 검색 버튼 발견")
        
        # 검색 버튼 클릭
        driver.execute_script("arguments[0].click();", search_btn)
        print("검색 버튼 클릭 완료")
        
        # 알림창 처리
        try:
            time.sleep(2)
            alert = driver.switch_to.alert
            alert_text = alert.text
            print(f"알림창 감지: {alert_text}")
            alert.accept()
            print("알림창 닫기 완료")
            
            # 알림창이 나타났다면 검색어를 다시 입력
            if "검색어를 입력해 주세요" in alert_text:
                print("검색어 재입력 시도")
                
                # 검색창 다시 찾기
                search_box = driver.find_element(By.CSS_SELECTOR, "input[name='searchWord']")
                
                # 검색어 입력
                driver.execute_script("arguments[0].value = '마스크';", search_box)
                driver.execute_script("""
                    var searchBox = arguments[0];
                    var event = new Event('input', { bubbles: true });
                    searchBox.dispatchEvent(event);
                """, search_box)
                
                # 검색 버튼 다시 클릭
                search_btn = driver.find_element(By.CSS_SELECTOR, "img[src='/Assets/img/ico/search-red.png']")
                driver.execute_script("arguments[0].click();", search_btn)
                print("재검색 완료")
                
        except:
            print("알림창 없음")
        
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
            'div.goods', 'div.prd_item', 'div.item_box',
            'div[class*="list"]', 'li[class*="list"]'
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
                'p', 'div', 'span'
            ]
            
            for selector in no_result_selectors:
                elements = soup.select(selector)
                for elem in elements:
                    text = elem.get_text(strip=True)
                    if text and any(keyword in text for keyword in ['검색 결과', '상품이 없', '결과가 없']):
                        print(f"검색 결과 없음 메시지: {text}")
                        break
                else:
                    continue
                break
        else:
            print(f"✅ {len(products)}개 상품 발견")
            
            # 상품 정보 추출 시도
            extracted_products = []
            
            for i, product in enumerate(products[:10]):
                try:
                    # 상품명 추출
                    name = None
                    name_selectors = [
                        '[class*="desc"]', '[class*="name"]', '[class*="title"]',
                        'h3', 'h4', 'h5', 'strong', 'b', 'a'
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
                        'span', 'div', 'strong', 'b', 'em'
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
            else:
                print("❌ 상품 정보 추출 실패")
        
        # 페이지 소스 저장
        with open("dvmall_final_result.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("페이지 소스 저장: dvmall_final_result.html")
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_dvmall_final() 