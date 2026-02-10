#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 직접 로그인 테스트
"""

import requests
import json
import time
from bs4 import BeautifulSoup
import re

def test_denall_direct_login():
    print("덴올 쇼핑몰 직접 로그인 테스트")
    
    session = requests.Session()
    
    # 기본 헤더 설정
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    })
    
    try:
        # 1. 쇼핑몰 메인 페이지 접속
        print("쇼핑몰 메인 페이지 접속 중...")
        main_url = "https://mall.denall.com/main/main.do?method=main"
        main_response = session.get(main_url, timeout=10)
        print(f"메인 페이지 응답: {main_response.status_code}")
        
        if main_response.status_code != 200:
            print("❌ 메인 페이지 접속 실패")
            return
        
        # 메인 페이지 HTML 저장
        with open("denall_main_page_test.html", 'w', encoding='utf-8') as f:
            f.write(main_response.text)
        print("메인 페이지 HTML 저장: denall_main_page_test.html")
        
        # 2. 로그인 폼 찾기
        soup = BeautifulSoup(main_response.text, 'html.parser')
        
        # 로그인 관련 요소들 찾기
        login_elements = soup.find_all('a', href=True)
        login_links = [elem for elem in login_elements if 'login' in elem.get('href', '').lower()]
        
        print(f"로그인 관련 링크 발견: {len(login_links)}개")
        for link in login_links[:5]:
            print(f"  - {link.get('href')} (텍스트: {link.get_text(strip=True)})")
        
        # 3. 로그인 팝업 또는 페이지 찾기
        login_popup_scripts = soup.find_all('script')
        login_related_scripts = []
        
        for script in login_popup_scripts:
            script_text = script.get_text()
            if 'login' in script_text.lower() or 'fnOsmPopUp' in script_text:
                login_related_scripts.append(script_text)
        
        print(f"로그인 관련 스크립트 발견: {len(login_related_scripts)}개")
        
        # 4. 로그인 API 엔드포인트 찾기
        # 덴올 쇼핑몰의 로그인 처리 URL 시도
        login_urls = [
            "https://mall.denall.com/main/main.do?method=loginProcess",
            "https://mall.denall.com/mem/mem.do?method=login",
            "https://mall.denall.com/osm/osm.do?method=login"
        ]
        
        for login_url in login_urls:
            print(f"\n로그인 URL 테스트: {login_url}")
            try:
                # 로그인 페이지 접속 시도
                login_page_response = session.get(login_url, timeout=10)
                print(f"  응답 코드: {login_page_response.status_code}")
                
                if login_page_response.status_code == 200:
                    print(f"  ✅ 로그인 페이지 접근 성공")
                    
                    # 로그인 페이지 HTML 저장
                    filename = f"denall_login_page_{login_url.split('/')[-2]}.html"
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(login_page_response.text)
                    print(f"  로그인 페이지 HTML 저장: {filename}")
                    
                    # 로그인 폼 분석
                    login_soup = BeautifulSoup(login_page_response.text, 'html.parser')
                    forms = login_soup.find_all('form')
                    
                    print(f"  폼 개수: {len(forms)}")
                    for i, form in enumerate(forms):
                        action = form.get('action', '')
                        method = form.get('method', 'GET')
                        print(f"    폼 {i+1}: action={action}, method={method}")
                        
                        # 입력 필드 찾기
                        inputs = form.find_all('input')
                        for inp in inputs:
                            input_type = inp.get('type', '')
                            input_name = inp.get('name', '')
                            input_id = inp.get('id', '')
                            print(f"      입력: type={input_type}, name={input_name}, id={input_id}")
                
            except Exception as e:
                print(f"  ❌ 오류: {e}")
        
        # 5. 쇼핑몰 내 로그인 처리 시도
        print("\n=== 쇼핑몰 내 로그인 처리 시도 ===")
        
        # 로그인 데이터
        login_data = {
            'user_id': 'songynjn8',
            'passwd': 'syj@767408',
            'remember': 'on'
        }
        
        # 로그인 처리 URL
        process_url = "https://mall.denall.com/main/main.do?method=loginProcess"
        
        print(f"로그인 처리 요청: {process_url}")
        print(f"로그인 데이터: {login_data}")
        
        # 로그인 헤더
        login_headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': 'https://mall.denall.com',
            'Referer': 'https://mall.denall.com/main/main.do?method=main',
        }
        
        process_response = session.post(process_url, data=login_data, headers=login_headers, timeout=10)
        print(f"로그인 처리 응답: {process_response.status_code}")
        
        if process_response.status_code == 200:
            print("✅ 로그인 처리 성공")
            
            # 로그인 후 페이지 저장
            with open("denall_after_login.html", 'w', encoding='utf-8') as f:
                f.write(process_response.text)
            print("로그인 후 페이지 HTML 저장: denall_after_login.html")
            
            # 로그인 성공 여부 확인
            after_soup = BeautifulSoup(process_response.text, 'html.parser')
            
            # 로그인 성공/실패 메시지 찾기
            success_indicators = ['로그아웃', '마이페이지', '주문내역']
            failure_indicators = ['로그인', '아이디', '비밀번호', '오류']
            
            page_text = after_soup.get_text().lower()
            
            success_count = sum(1 for indicator in success_indicators if indicator.lower() in page_text)
            failure_count = sum(1 for indicator in failure_indicators if indicator.lower() in page_text)
            
            print(f"성공 지표 발견: {success_count}개")
            print(f"실패 지표 발견: {failure_count}개")
            
            if success_count > failure_count:
                print("✅ 로그인 성공으로 판단")
                
                # 검색 테스트
                print("\n=== 검색 테스트 ===")
                search_keywords = ["마스크", "글러브"]
                
                for keyword in search_keywords:
                    print(f"\n--- {keyword} 검색 ---")
                    
                    # 검색 URL (GET 방식)
                    search_url = f"https://mall.denall.com/search/search.do?re_search_word={keyword}"
                    
                    search_response = session.get(search_url, timeout=10)
                    print(f"검색 응답: {search_response.status_code}")
                    
                    if search_response.status_code == 200:
                        # 검색 결과 저장
                        filename = f"denall_search_{keyword}_after_login.html"
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(search_response.text)
                        print(f"검색 결과 저장: {filename}")
                        
                        # 검색 결과 분석
                        search_soup = BeautifulSoup(search_response.text, 'html.parser')
                        
                        # 상품 목록 찾기
                        product_selectors = [
                            'div.product-list', 'div.item-list', 'div.goods_list', 
                            'div.search_result', 'div.product-item', 'div.item'
                        ]
                        
                        products_found = False
                        for selector in product_selectors:
                            products = search_soup.select(selector)
                            if products:
                                print(f"상품 목록 발견 (선택자: {selector}): {len(products)}개")
                                products_found = True
                                break
                        
                        if not products_found:
                            print("상품 목록을 찾을 수 없습니다")
                    else:
                        print(f"❌ 검색 실패: {search_response.status_code}")
            else:
                print("❌ 로그인 실패로 판단")
        else:
            print(f"❌ 로그인 처리 실패: {process_response.status_code}")
        
    except Exception as e:
        print(f"❌ 전체 테스트 오류: {e}")

if __name__ == "__main__":
    test_denall_direct_login() 