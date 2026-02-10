#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 로그인 문제 해결 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time
import re

def debug_medicommall_login():
    """메디컴몰 로그인 문제 해결"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== 메디컴몰 로그인 문제 해결 시작 ===")
        
        # 1. 메인 페이지로 이동
        driver.get("https://www.medicommall.co.kr")
        time.sleep(3)
        
        print("1. 메인 페이지 로드 완료")
        print(f"현재 URL: {driver.current_url}")
        
        # 2. 로그인 링크 찾기 및 클릭
        try:
            # 다양한 로그인 링크 선택자 시도
            login_selectors = [
                "a[href*='login']",
                "a:contains('로그인')",
                ".login",
                "#login",
                "a[onclick*='login']",
                "a[href*='member']",
                ".member",
                "#member"
            ]
            
            login_link = None
            for selector in login_selectors:
                try:
                    login_link = driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"로그인 링크 발견: {selector}")
                    break
                except:
                    continue
            
            if login_link:
                login_link.click()
                time.sleep(3)
                print("2. 로그인 페이지로 이동")
                print(f"로그인 후 URL: {driver.current_url}")
            else:
                print("❌ 로그인 링크를 찾을 수 없음")
                return
                
        except Exception as e:
            print(f"로그인 링크 클릭 실패: {e}")
            return
        
        # 3. 로그인 폼 입력
        try:
            # 사용자명 필드 찾기
            username_selectors = [
                "input[name='loginId']",
                "input[name='user_id']", 
                "input[name='username']",
                "input[name='id']",
                "#loginId",
                "#user_id",
                "#username",
                "#id",
                "input[type='text']"
            ]
            
            username_field = None
            for selector in username_selectors:
                try:
                    username_field = driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"사용자명 필드 발견: {selector}")
                    break
                except:
                    continue
            
            # 비밀번호 필드 찾기
            password_selectors = [
                "input[name='loginPwd']",
                "input[name='password']",
                "input[name='pw']",
                "#loginPwd",
                "#password",
                "#pw",
                "input[type='password']"
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"비밀번호 필드 발견: {selector}")
                    break
                except:
                    continue
            
            if username_field and password_field:
                # 로그인 정보 입력 (실제 계정 정보로 변경 필요)
                username_field.clear()
                username_field.send_keys("test_user")  # 실제 아이디로 변경
                password_field.clear()
                password_field.send_keys("test_password")  # 실제 비밀번호로 변경
                
                print("3. 로그인 정보 입력 완료")
                
                # 4. 로그인 버튼 클릭
                submit_selectors = [
                    "button[type='submit']",
                    "input[type='submit']",
                    ".btn_login",
                    "#btn_login",
                    "button:contains('로그인')",
                    "input[value*='로그인']",
                    "button",
                    "input[type='button']"
                ]
                
                submit_btn = None
                for selector in submit_selectors:
                    try:
                        submit_btn = driver.find_element(By.CSS_SELECTOR, selector)
                        submit_btn.click()
                        print(f"로그인 버튼 클릭: {selector}")
                        time.sleep(3)
                        break
                    except:
                        continue
                
                # 5. 알림 처리
                try:
                    alert = driver.switch_to.alert
                    alert_text = alert.text
                    alert.accept()
                    print(f"로그인 알림: {alert_text}")
                    
                    if "실패" in alert_text or "틀렸" in alert_text:
                        print("❌ 로그인 실패 - 잘못된 계정 정보")
                        return
                    else:
                        print("✅ 로그인 성공")
                        
                except:
                    print("알림이 없음 - 로그인 성공으로 간주")
                
                # 6. 로그인 성공 확인
                current_url = driver.current_url
                page_source = driver.page_source
                
                if "login" not in current_url.lower() and "member" not in current_url.lower():
                    print("✅ 로그인 성공 확인")
                    
                    # 7. 검색 실행
                    try:
                        # 검색창 찾기
                        search_selectors = [
                            "input[name='keyword']",
                            "input[name='search']",
                            "input[name='q']",
                            "input[type='search']",
                            "input[placeholder*='검색']",
                            "#keyword",
                            "#search",
                            "#q"
                        ]
                        
                        search_box = None
                        for selector in search_selectors:
                            try:
                                search_box = driver.find_element(By.CSS_SELECTOR, selector)
                                print(f"검색창 발견: {selector}")
                                break
                            except:
                                continue
                        
                        if search_box:
                            search_box.clear()
                            search_box.send_keys("마스크")
                            print("4. 검색어 입력 완료")
                            
                            # 검색 버튼 클릭
                            search_btn_selectors = [
                                "input#btnSearchTop",
                                "button[type='submit']",
                                "input[type='submit']",
                                "button:contains('검색')",
                                "input[value*='검색']",
                                ".btn_search",
                                "#btn_search"
                            ]
                            
                            search_btn = None
                            for selector in search_btn_selectors:
                                try:
                                    search_btn = driver.find_element(By.CSS_SELECTOR, selector)
                                    search_btn.click()
                                    print(f"검색 버튼 클릭: {selector}")
                                    time.sleep(5)
                                    break
                                except:
                                    continue
                            
                            # 8. 검색 결과 분석
                            print("5. 검색 결과 분석 시작")
                            soup = BeautifulSoup(driver.page_source, 'html.parser')
                            
                            # 상품 목록 찾기
                            products = soup.select('div.item-display li')
                            print(f"발견된 상품 수: {len(products)}")
                            
                            for i, product in enumerate(products[:5]):  # 처음 5개만
                                print(f"\n--- 상품 {i+1} ---")
                                
                                # 상품명
                                name_elem = product.select_one('div.txt strong')
                                if name_elem:
                                    name = name_elem.get_text(strip=True)
                                    print(f"상품명: {name}")
                                
                                # 가격 정보
                                price_elem = product.select_one('div.price span.cost strong')
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    print(f"가격 텍스트: {price_text}")
                                    
                                    if "회원가입" in price_text or "로그인" in price_text:
                                        print("⚠️ 로그인 필요 상품")
                                    else:
                                        # 숫자 추출
                                        price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
                                        if price_match:
                                            price = int(price_match.group().replace(',', ''))
                                            print(f"✅ 가격: {price:,}원")
                                        else:
                                            print("❌ 가격 추출 실패")
                                else:
                                    print("❌ 가격 요소를 찾을 수 없음")
                                    
                                    # 대안 가격 선택자 시도
                                    alt_price_selectors = [
                                        'div.price strong',
                                        'div.price',
                                        'span.cost strong',
                                        'span.cost',
                                        'div.price span',
                                        'div.price em',
                                        'div.price b'
                                    ]
                                    
                                    for selector in alt_price_selectors:
                                        alt_elem = product.select_one(selector)
                                        if alt_elem:
                                            alt_text = alt_elem.get_text(strip=True)
                                            print(f"대안 가격 텍스트 ({selector}): {alt_text}")
                                            break
                        else:
                            print("❌ 검색창을 찾을 수 없음")
                            
                    except Exception as e:
                        print(f"검색 중 오류: {e}")
                else:
                    print("❌ 로그인 실패 - 여전히 로그인 페이지에 있음")
            else:
                print("❌ 로그인 폼 필드를 찾을 수 없음")
                
        except Exception as e:
            print(f"로그인 폼 입력 중 오류: {e}")
        
    except Exception as e:
        print(f"전체 오류: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_medicommall_login() 