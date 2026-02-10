#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
from scraper import DentalScraper
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def explore_denall_login():
    """덴올 로그인 페이지 탐색"""
    print("=== 덴올 로그인 페이지 탐색 ===")
    
    scraper = None
    try:
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)
        
        # 덴올 메인 페이지로 이동
        print("덴올 메인 페이지 접속...")
        scraper.driver.get("https://www.denall.com")
        time.sleep(3)
        
        # 로그인 링크 찾기
        login_selectors = [
            "a[href*='login']",
            "a[href*='signin']", 
            "a[href*='member']",
            ".login",
            ".signin",
            "#login",
            "#signin"
        ]
        
        login_link = None
        for selector in login_selectors:
            try:
                login_link = scraper.driver.find_element("css selector", selector)
                print(f"로그인 링크 발견: {selector}")
                break
            except:
                continue
        
        if login_link:
            print(f"로그인 링크 텍스트: {login_link.text}")
            print(f"로그인 링크 href: {login_link.get_attribute('href')}")
            
            # 로그인 링크 클릭
            login_link.click()
            time.sleep(3)
            
            # 로그인 페이지 HTML 저장
            with open("denall_actual_login_page.html", "w", encoding="utf-8") as f:
                f.write(scraper.driver.page_source)
            print("실제 로그인 페이지 HTML 저장: denall_actual_login_page.html")
            
            # 현재 URL 확인
            print(f"현재 URL: {scraper.driver.current_url}")
            
            # 로그인 폼 요소 찾기
            form_selectors = [
                "form",
                "input[type='text']",
                "input[type='password']",
                "input[name*='id']",
                "input[name*='pw']",
                "input[name*='password']"
            ]
            
            print("\n--- 로그인 폼 요소 탐색 ---")
            for selector in form_selectors:
                try:
                    elements = scraper.driver.find_elements("css selector", selector)
                    if elements:
                        print(f"{selector}: {len(elements)}개 발견")
                        for i, elem in enumerate(elements[:3]):  # 상위 3개만
                            print(f"  {i+1}. name: {elem.get_attribute('name')}, type: {elem.get_attribute('type')}, id: {elem.get_attribute('id')}")
                except Exception as e:
                    print(f"{selector}: 오류 - {e}")
            
        else:
            print("❌ 로그인 링크를 찾을 수 없습니다")
            
            # 메인 페이지에서 로그인 관련 요소 찾기
            print("\n--- 메인 페이지 로그인 요소 탐색 ---")
            main_page_selectors = [
                "input[type='text']",
                "input[type='password']", 
                "form",
                ".login",
                ".signin"
            ]
            
            for selector in main_page_selectors:
                try:
                    elements = scraper.driver.find_elements("css selector", selector)
                    if elements:
                        print(f"{selector}: {len(elements)}개 발견")
                except:
                    pass
        
    except Exception as e:
        print(f"❌ 탐색 실패: {e}")
        
    finally:
        if scraper:
            scraper.close()

if __name__ == "__main__":
    explore_denall_login() 