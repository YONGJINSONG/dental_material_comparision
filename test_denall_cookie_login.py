#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import time
import json
from scraper import DentalScraper

def test_denall_cookie_login():
    """덴올 쿠키 로그인 테스트"""
    print("덴올 쿠키 로그인 테스트")
    print("=" * 50)
    
    scraper = None
    try:
        # 스크래퍼 초기화 (브라우저 표시)
        scraper = DentalScraper(headless=False)
        scraper.setup_driver()
        
        print("1. 덴올 쇼핑몰 접속 테스트")
        print("-" * 30)
        
        # 덴올 쇼핑몰 메인 페이지 접속
        scraper.driver.get("https://mall.denall.com")
        time.sleep(3)
        
        current_url = scraper.driver.current_url
        page_title = scraper.driver.title
        print(f"현재 URL: {current_url}")
        print(f"페이지 제목: {page_title}")
        
        # 현재 쿠키 확인
        cookies = scraper.driver.get_cookies()
        print(f"현재 쿠키 개수: {len(cookies)}")
        
        jsessionid_cookie = None
        for cookie in cookies:
            if cookie['name'] == 'JSESSIONID':
                jsessionid_cookie = cookie['value']
                print(f"JSESSIONID 쿠키 발견: {jsessionid_cookie[:20]}...")
                break
        
        if not jsessionid_cookie:
            print("JSESSIONID 쿠키가 없습니다.")
        
        print("\n2. 로그인 페이지 확인")
        print("-" * 30)
        
        # 로그인 링크 찾기
        try:
            login_links = scraper.driver.find_elements("xpath", "//a[contains(text(), '로그인') or contains(@href, 'login')]")
            if login_links:
                print(f"로그인 링크 발견: {len(login_links)}개")
                for i, link in enumerate(login_links[:3]):
                    print(f"  {i+1}. {link.text} - {link.get_attribute('href')}")
            else:
                print("로그인 링크를 찾을 수 없습니다.")
        except Exception as e:
            print(f"로그인 링크 검색 오류: {e}")
        
        print("\n3. 수동 로그인 안내")
        print("-" * 30)
        print("브라우저에서 수동으로 로그인을 진행하세요:")
        print("1. 덴올 쇼핑몰에서 로그인 버튼 클릭")
        print("2. 아이디/비밀번호 입력 후 로그인")
        print("3. 로그인 완료 후 엔터를 눌러 계속하세요...")
        
        input("로그인 완료 후 엔터를 누르세요...")
        
        # 로그인 후 쿠키 확인
        print("\n4. 로그인 후 쿠키 확인")
        print("-" * 30)
        
        cookies_after_login = scraper.driver.get_cookies()
        print(f"로그인 후 쿠키 개수: {len(cookies_after_login)}")
        
        jsessionid_after_login = None
        for cookie in cookies_after_login:
            if cookie['name'] == 'JSESSIONID':
                jsessionid_after_login = cookie['value']
                print(f"로그인 후 JSESSIONID: {jsessionid_after_login}")
                break
        
        if jsessionid_after_login:
            print("\n5. 쿠키 적용 테스트")
            print("-" * 30)
            
            # 쿠키를 스크래퍼에 적용
            scraper.set_denall_cookie(jsessionid_after_login)
            print("JSESSIONID 쿠키가 스크래퍼에 적용되었습니다.")
            
            # 로그인 상태 확인
            print("로그인 상태 확인 중...")
            login_status = scraper.check_login_status()
            print(f"로그인 상태: {login_status}")
            
            # 쿠키 적용 후 검색 테스트
            print("\n6. 쿠키 적용 후 검색 테스트")
            print("-" * 30)
            
            test_keywords = ["마스크", "글러브"]
            
            for keyword in test_keywords:
                print(f"\n키워드 '{keyword}' 검색:")
                start_time = time.time()
                results = scraper.search_denall(keyword)
                end_time = time.time()
                
                print(f"검색 시간: {end_time - start_time:.2f}초")
                print(f"검색 결과: {len(results)}개 상품")
                
                if results:
                    print("상품 목록:")
                    for i, product in enumerate(results[:3], 1):
                        print(f"  {i}. {product['name']}")
                        print(f"     가격: {product['price']}")
                        print(f"     URL: {product['url']}")
                        print()
                else:
                    print("검색 결과가 없습니다.")
                
                time.sleep(1)
        
        else:
            print("로그인 후 JSESSIONID 쿠키를 찾을 수 없습니다.")
            print("수동으로 쿠키 값을 입력해주세요.")
            
            manual_jsessionid = input("JSESSIONID 쿠키 값을 입력하세요: ").strip()
            if manual_jsessionid:
                scraper.set_denall_cookie(manual_jsessionid)
                print("수동 입력된 쿠키가 적용되었습니다.")
                
                # 검색 테스트
                results = scraper.search_denall("마스크")
                print(f"수동 쿠키 적용 후 검색 결과: {len(results)}개 상품")
        
        print("\n7. 쿠키 저장 테스트")
        print("-" * 30)
        
        # 쿠키를 파일에 저장
        if jsessionid_after_login:
            cookie_data = {
                'jsessionid': jsessionid_after_login,
                'timestamp': time.time(),
                'domain': 'mall.denall.com'
            }
            
            with open('denall_cookie.json', 'w', encoding='utf-8') as f:
                json.dump(cookie_data, f, ensure_ascii=False, indent=2)
            
            print("쿠키가 'denall_cookie.json' 파일에 저장되었습니다.")
            
            # 저장된 쿠키 로드 테스트
            with open('denall_cookie.json', 'r', encoding='utf-8') as f:
                loaded_cookie = json.load(f)
            
            print(f"저장된 쿠키 로드: {loaded_cookie['jsessionid'][:20]}...")
        
        print("\n테스트 완료!")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if scraper:
            scraper.close()

if __name__ == "__main__":
    test_denall_cookie_login() 