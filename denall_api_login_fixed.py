#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 API 로그인 수정 버전
"""

import requests
import json
import time
from bs4 import BeautifulSoup
import re

def test_denall_api_login_fixed():
    print("덴올 API 로그인 수정 버전 테스트")
    
    session = requests.Session()
    
    # 기본 헤더 설정
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json; charset=utf-8',
        'Origin': 'https://member.denall.com',
        'Referer': 'https://member.denall.com/idp/login?channel-id=DenALLTV&lang=ko_KR',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin'
    })
    
    try:
        # 1. 로그인 페이지 접속
        print("로그인 페이지 접속 중...")
        login_page_url = "https://member.denall.com/idp/login"
        login_params = {
            'channel-id': 'DenALLTV',
            'lang': 'ko_KR'
        }
        
        page_response = session.get(login_page_url, params=login_params, timeout=10)
        print(f"로그인 페이지 응답: {page_response.status_code}")
        
        if page_response.status_code != 200:
            print("❌ 로그인 페이지 접속 실패")
            return
        
        # 로그인 페이지 HTML 저장
        with open("denall_login_page_fixed.html", 'w', encoding='utf-8') as f:
            f.write(page_response.text)
        print("로그인 페이지 HTML 저장: denall_login_page_fixed.html")
        
        # 2. API 로그인 요청
        login_url = "https://member.denall.com/idp/api/auth/token"
        login_data = {
            "user-name": "songynjn8",
            "sequence": 0
        }
        
        # 비밀번호를 JSON 형태로 전송
        password_data = json.dumps("syj@767408")
        
        print(f"API 로그인 요청: {login_url}")
        print(f"로그인 데이터: {login_data}")
        print(f"비밀번호 데이터: {password_data}")
        
        response = session.post(login_url, params=login_data, data=password_data, timeout=10)
        print(f"API 로그인 응답: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ API 로그인 실패: {response.status_code}")
            print(f"응답 내용: {response.text}")
            return
        
        login_result = response.json()
        print(f"로그인 결과: {login_result}")
        
        if login_result.get("access_token"):
            access_token = login_result["access_token"]
            print(f"✅ 로그인 성공! 액세스 토큰: {access_token[:50]}...")
            
            # 액세스 토큰 저장
            token_data = {
                'access_token': access_token,
                'lang': 'ko_KR'
            }
            with open('denall_cookies_fixed.json', 'w', encoding='utf-8') as f:
                json.dump(token_data, f, ensure_ascii=False, indent=2)
            print("액세스 토큰 저장: denall_cookies_fixed.json")
            
            # 3. 쇼핑몰 세션 확립
            print("\n=== 쇼핑몰 세션 확립 ===")
            mall_main_url = "https://mall.denall.com/main/main.do?method=main"
            
            # 쇼핑몰 헤더로 변경
            session.headers.update({
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Content-Type': 'text/html; charset=utf-8',
                'Origin': 'https://mall.denall.com',
                'Referer': 'https://mall.denall.com/',
            })
            
            main_response = session.get(mall_main_url, timeout=10)
            print(f"쇼핑몰 메인 페이지 응답: {main_response.status_code}")
            
            if main_response.status_code == 200:
                print("✅ 쇼핑몰 메인 페이지 접근 성공")
                
                # 메인 페이지 HTML 저장
                with open("denall_mall_main_fixed.html", 'w', encoding='utf-8') as f:
                    f.write(main_response.text)
                print("쇼핑몰 메인 페이지 HTML 저장: denall_mall_main_fixed.html")
                
                # 4. 쇼핑몰 로그인 처리
                print("\n=== 쇼핑몰 로그인 처리 ===")
                login_process_url = "https://mall.denall.com/main/main.do?method=loginProcess"
                
                # 로그인 데이터
                login_data_mall = {
                    'accessToken': access_token,
                    'user_id': 'songynjn8',
                    'passwd': 'syj@767408'
                }
                
                # 로그인 헤더
                login_headers = {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'Origin': 'https://mall.denall.com',
                    'Referer': 'https://mall.denall.com/main/main.do?method=main',
                    'Authorization': f'Bearer {access_token}'
                }
                
                print(f"쇼핑몰 로그인 처리 요청: {login_process_url}")
                process_response = session.post(login_process_url, data=login_data_mall, headers=login_headers, timeout=10)
                print(f"쇼핑몰 로그인 처리 응답: {process_response.status_code}")
                
                if process_response.status_code == 200:
                    print("✅ 쇼핑몰 로그인 처리 성공")
                    
                    # 응답 내용 확인
                    response_text = process_response.text
                    print(f"응답 내용: {response_text[:200]}...")
                    
                    try:
                        response_json = json.loads(response_text)
                        print(f"JSON 응답: {response_json}")
                        
                        login_type = response_json.get('login_type')
                        if login_type and int(login_type) >= 0:
                            print("✅ 쇼핑몰 로그인 성공!")
                            
                            # 5. 검색 테스트
                            print("\n=== 검색 테스트 ===")
                            search_keywords = ["마스크", "글러브", "치과용"]
                            
                            for keyword in search_keywords:
                                print(f"\n--- {keyword} 검색 ---")
                                
                                # 검색 URL (GET 방식)
                                search_url = f"https://mall.denall.com/search/search.do?re_search_word={keyword}"
                                
                                search_response = session.get(search_url, timeout=10)
                                print(f"검색 응답: {search_response.status_code}")
                                
                                if search_response.status_code == 200:
                                    # 검색 결과 저장
                                    filename = f"denall_search_{keyword}_fixed.html"
                                    with open(filename, 'w', encoding='utf-8') as f:
                                        f.write(search_response.text)
                                    print(f"검색 결과 저장: {filename}")
                                    
                                    # 검색 결과 분석
                                    search_soup = BeautifulSoup(search_response.text, 'html.parser')
                                    
                                    # 상품 목록 찾기
                                    product_selectors = [
                                        'div.product-list', 'div.item-list', 'div.goods_list', 
                                        'div.search_result', 'div.product-item', 'div.item',
                                        'table tr', '.list_item'
                                    ]
                                    
                                    products_found = False
                                    for selector in product_selectors:
                                        products = search_soup.select(selector)
                                        if products and len(products) > 1:  # 헤더 제외
                                            print(f"상품 목록 발견 (선택자: {selector}): {len(products)}개")
                                            products_found = True
                                            
                                            # 상품 정보 추출
                                            results = []
                                            for i, product in enumerate(products[:10]):  # 최대 10개
                                                try:
                                                    # 상품명 추출
                                                    name = None
                                                    name_selectors = [
                                                        'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span',
                                                        '.title', '.name', '.product-name', '.item-name',
                                                        'td:nth-child(2)', 'td:nth-child(3)'
                                                    ]
                                                    
                                                    for name_selector in name_selectors:
                                                        name_elem = product.select_one(name_selector)
                                                        if name_elem:
                                                            name = name_elem.get_text(strip=True)
                                                            if name and len(name) > 2:
                                                                break
                                                    
                                                    # 가격 추출
                                                    price = 0
                                                    price_selectors = [
                                                        '.price', '.cost', 'strong', 'b', 'em',
                                                        'span', 'div', '[class*="price"]', '[class*="cost"]',
                                                        'td:nth-child(4)', 'td:nth-child(5)'
                                                    ]
                                                    
                                                    for price_selector in price_selectors:
                                                        price_elem = product.select_one(price_selector)
                                                        if price_elem:
                                                            price_text = price_elem.get_text(strip=True)
                                                            if price_text and any(char.isdigit() for char in price_text):
                                                                price_match = re.search(r'[\d,]+', price_text)
                                                                if price_match:
                                                                    price_str = price_match.group().replace(',', '')
                                                                    try:
                                                                        price = int(price_str)
                                                                        break
                                                                    except ValueError:
                                                                        continue
                                                    
                                                    if name:
                                                        if price > 0:
                                                            results.append({
                                                                'name': name,
                                                                'price': price
                                                            })
                                                            print(f"덴올 상품 {i+1}: {name} - {price:,}원")
                                                        else:
                                                            results.append({
                                                                'name': name,
                                                                'price': 0,
                                                                'note': '가격 정보 없음'
                                                            })
                                                            print(f"덴올 상품 {i+1}: {name} - 가격 정보 없음")
                                                
                                                except Exception as e:
                                                    print(f"상품 {i+1} 파싱 실패: {e}")
                                                    continue
                                            
                                            print(f"추출된 상품 수: {len(results)}")
                                            if results:
                                                for i, product in enumerate(results[:5], 1):
                                                    print(f"  {i}. {product['name']} - {product['price']:,}원")
                                            break
                                    
                                    if not products_found:
                                        print("상품 목록을 찾을 수 없습니다")
                                else:
                                    print(f"❌ 검색 실패: {search_response.status_code}")
                        else:
                            print(f"❌ 쇼핑몰 로그인 실패 (login_type: {login_type})")
                            
                    except json.JSONDecodeError:
                        print("응답이 JSON이 아닙니다. HTML 응답으로 처리...")
                else:
                    print(f"❌ 쇼핑몰 로그인 처리 실패: {process_response.status_code}")
            else:
                print(f"❌ 쇼핑몰 메인 페이지 접근 실패: {main_response.status_code}")
        else:
            print("❌ 로그인 실패: 액세스 토큰 없음")
            
    except Exception as e:
        print(f"❌ 전체 테스트 오류: {e}")

if __name__ == "__main__":
    test_denall_api_login_fixed() 