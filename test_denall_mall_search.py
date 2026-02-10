#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 검색 테스트
"""

import requests
import json
import time
from bs4 import BeautifulSoup
import re

def test_denall_mall_search():
    print("덴올 API 로그인 시도: songynjn8")
    
    # 1. API 로그인 - 올바른 엔드포인트 사용
    login_url = "https://member.denall.com/idp/api/auth/token"
    login_data = {
        "user-name": "songynjn8",
        "sequence": 0
    }
    
    session = requests.Session()
    
    # 헤더 설정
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
        print(f"로그인 페이지응답: {page_response.status_code}")
        
        if page_response.status_code != 200:
            print("❌ 로그인 페이지 접속 실패")
            return
        
        # 2. API 로그인 요청
        password_data = json.dumps("syj@767408")
        response = session.post(login_url, params=login_data, data=password_data, timeout=10)
        response.raise_for_status()
        
        login_result = response.json()
        if login_result.get("access_token"):
            print(f"✅ 로그인 성공! 액세스 토큰: {login_result['access_token'][:50]}...")
        else:
            print("❌ 로그인 실패")
            return
    except Exception as e:
        print(f"❌ 로그인 오류: {e}")
        return
    
    print("\n=== 로그인 성공! 쇼핑몰 검색 테스트 시작 ===")
    
    # 2. 쇼핑몰 메인 페이지 방문 (세션 확립)
    mall_main_url = "https://mall.denall.com/main/main.do?method=main"
    try:
        print("쇼핑몰 메인 페이지 방문 중...")
        main_response = session.get(mall_main_url)
        print(f"쇼핑몰 메인 페이지 응답: {main_response.status_code}")
        
        if main_response.status_code == 200:
            print("✅ 쇼핑몰 메인 페이지 접근 성공")
            # 잠시 대기
            time.sleep(2)
        else:
            print(f"❌ 쇼핑몰 메인 페이지 접근 실패: {main_response.status_code}")
            return
    except Exception as e:
        print(f"❌ 쇼핑몰 메인 페이지 오류: {e}")
        return
    
    # 3. 검색 테스트
    search_keywords = ["마스크", "글러브", "치과용"]
    
    for keyword in search_keywords:
        print(f"\n--- {keyword} 검색 ---")
        print(f"덴올 쇼핑몰 검색 시작: {keyword}")
        
        # 검색 URL
        search_url = f"https://mall.denall.com/search/search.do?re_search_word={keyword}"
        try:
            search_response = session.get(search_url)
            print(f"검색 페이지 응답: {search_response.status_code}")
            print(f"검색 URL: {search_url}")
            
            if search_response.status_code == 200:
                # 검색 결과 HTML 저장
                filename = f"덴올_쇼핑몰_search_{keyword}.html"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(search_response.text)
                print(f"검색 결과 HTML 저장: {filename}")
                
                # 검색 결과 파싱
                soup = BeautifulSoup(search_response.text, 'html.parser')
                
                # 상품 목록 찾기 (여러 가능한 선택자 시도)
                product_selectors = [
                    'div.product-list', 'div.item-list', 'div.goods_list', 'div.search_result',
                    'div.product-item', 'div.item', 'table tr', '.list_item'
                ]
                
                products_found = False
                for selector in product_selectors:
                    products = soup.select(selector)
                    if products:
                        print(f"상품 목록 발견 (선택자: {selector}): {len(products)}개")
                        products_found = True
                        break
                
                if not products_found:
                    print("상품 목록을 찾을 수 없습니다")
                    print("검색 결과 없음")
                else:
                    print("✅ 검색 결과 발견!")
                    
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
                            
                            for selector in name_selectors:
                                name_elem = product.select_one(selector)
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
                            
                            for selector in price_selectors:
                                price_elem = product.select_one(selector)
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    if price_text and any(char.isdigit() for char in price_text):
                                        # 가격에서 숫자만 추출
                                        price_match = re.search(r'[\d,]+', price_text)
                                        if price_match:
                                            price_str = price_match.group().replace(',', '')
                                            try:
                                                price = int(price_str)
                                                break
                                            except ValueError:
                                                continue
                            
                            # 링크 추출
                            link = ""
                            link_elem = product.select_one('a')
                            if link_elem and 'href' in link_elem.attrs:
                                link = link_elem['href']
                                if link and not link.startswith('http'):
                                    link = "https://mall.denall.com" + link
                            
                            if name:
                                if price > 0:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'link': link
                                    })
                                    print(f"덴올 쇼핑몰 상품 {i+1}: {name} - {price:,}원")
                                else:
                                    results.append({
                                        'name': name,
                                        'price': 0,
                                        'link': link,
                                        'note': '가격 정보 없음'
                                    })
                                    print(f"덴올 쇼핑몰 상품 {i+1}: {name} - 가격 정보 없음")
                        
                        except Exception as e:
                            print(f"덴올 쇼핑몰 상품 {i+1} 파싱 실패: {e}")
                            continue
                    
                    print(f"추출된 상품 수: {len(results)}")
                    if results:
                        for i, product in enumerate(results[:5], 1):
                            print(f"  {i}. {product['name']} - {product['price']:,}원")
                    else:
                        print("검색 결과 없음")
                
            else:
                print(f"❌ 검색 실패: {search_response.status_code}")
                
        except Exception as e:
            print(f"❌ 검색 오류: {e}")

if __name__ == "__main__":
    test_denall_mall_search() 