#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 가격 파싱 문제 디버깅 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time
import re

def debug_medicommall_price():
    """메디컴몰 가격 파싱 문제 디버깅"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== 메디컴몰 가격 파싱 디버깅 시작 ===")
        
        # 메인 페이지로 이동
        driver.get("https://www.medicommall.co.kr")
        time.sleep(3)
        
        print("1. 메인 페이지 로드 완료")
        
        # 로그인
        try:
            login_link = driver.find_element(By.CSS_SELECTOR, "a[href*='login']")
            login_link.click()
            time.sleep(2)
            
            username_field = driver.find_element(By.CSS_SELECTOR, "input[name='loginId']")
            password_field = driver.find_element(By.CSS_SELECTOR, "input[name='loginPwd']")
            
            username_field.clear()
            username_field.send_keys("songynjn")
            password_field.clear()
            password_field.send_keys("syj@767408")
            
            login_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_btn.click()
            time.sleep(3)
            
            # 알림 처리
            try:
                alert = driver.switch_to.alert
                alert_text = alert.text
                alert.accept()
                print(f"로그인 알림: {alert_text}")
                return
            except:
                print("2. 로그인 성공")
                
        except Exception as e:
            print(f"로그인 실패: {e}")
            return
        
        # 검색 실행
        search_box = driver.find_element(By.CSS_SELECTOR, "input[name='keyword']")
        search_box.clear()
        search_box.send_keys("마스크")
        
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
            
            # 가격 정보 상세 분석
            price_container = product.select_one('div.price')
            if price_container:
                print(f"가격 컨테이너 HTML: {price_container}")
                
                # 모든 가격 관련 요소 찾기
                price_elements = price_container.select('*')
                for j, elem in enumerate(price_elements):
                    text = elem.get_text(strip=True)
                    if text and ('원' in text or '가격' in text or '구매' in text):
                        print(f"  가격 요소 {j+1}: {text}")
                        
                        # 숫자 추출 테스트
                        price_match = re.search(r'[\d,]+', text.replace('원', '').replace(',', ''))
                        if price_match:
                            extracted_price = int(price_match.group().replace(',', ''))
                            print(f"    추출된 가격: {extracted_price:,}원")
                        else:
                            print(f"    가격 추출 실패")
            else:
                print("가격 컨테이너: 찾을 수 없음")
        
        # 전체 HTML 구조 확인
        print("\n=== 전체 상품 목록 HTML 구조 ===")
        item_display = soup.select_one('div.item-display')
        if item_display:
            print(item_display.prettify()[:3000])  # 처음 3000자만 출력
        
    except Exception as e:
        print(f"오류 발생: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_medicommall_price() 