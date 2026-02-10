#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 로그인 없이 검색 테스트
"""

import requests
import json
import time
from bs4 import BeautifulSoup
import re

def test_denall_search_without_login():
    print("덴올 쇼핑몰 로그인 없이 검색 테스트")
    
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
        with open("denall_main_no_login.html", 'w', encoding='utf-8') as f:
            f.write(main_response.text)
        print("메인 페이지 HTML 저장: denall_main_no_login.html")
        
        # 2. 검색 테스트 (GET 방식)
        print("\n=== GET 방식 검색 테스트 ===")
        search_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in search_keywords:
            print(f"\n--- {keyword} 검색 (GET) ---")
            
            # 검색 URL (GET 방식)
            search_url = f"https://mall.denall.com/search/search.do?re_search_word={keyword}"
            
            search_response = session.get(search_url, timeout=10)
            print(f"검색 응답: {search_response.status_code}")
            
            if search_response.status_code == 200:
                # 검색 결과 저장
                filename = f"denall_search_{keyword}_get_no_login.html"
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
        
        # 3. 검색 테스트 (POST 방식)
        print("\n=== POST 방식 검색 테스트 ===")
        
        for keyword in search_keywords:
            print(f"\n--- {keyword} 검색 (POST) ---")
            
            # 검색 URL (POST 방식)
            search_url = "https://mall.denall.com/search/search.do?method=searchTotResult"
            
            # 검색 데이터
            search_data = {
                'search_word': keyword,
                'searchRootCategory': 'ALL',
                'list_div': '32',
                'denallMemChk': '',
                'formCk': '',
                'autoSearchTerm': ''
            }
            
            # 검색 헤더
            search_headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Origin': 'https://mall.denall.com',
                'Referer': 'https://mall.denall.com/main/main.do?method=main',
            }
            
            search_response = session.post(search_url, data=search_data, headers=search_headers, timeout=10)
            print(f"검색 응답: {search_response.status_code}")
            
            if search_response.status_code == 200:
                # 검색 결과 저장
                filename = f"denall_search_{keyword}_post_no_login.html"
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
        
    except Exception as e:
        print(f"❌ 전체 테스트 오류: {e}")

if __name__ == "__main__":
    test_denall_search_without_login() 