#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 HTML 구조 분석
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
import time

def analyze_dvmall_structure():
    """DV몰 HTML 구조 분석"""
    print("=== DV몰 HTML 구조 분석 ===")
    
    # 검색어 설정
    material_name = "마스크"
    search_url = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
    
    print(f"검색 URL: {search_url}")
    
    # HTTP 요청
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=10)
        print(f"응답 상태 코드: {response.status_code}")
        
        if response.status_code == 200:
            # HTML 저장
            with open("dvmall_structure_analysis.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            print("HTML 파일 저장: dvmall_structure_analysis.html")
            
            # HTML 파싱
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 페이지 제목 확인
            title = soup.find('title')
            if title:
                print(f"페이지 제목: {title.get_text()}")
            
            # 다양한 선택자로 상품 찾기
            selectors = [
                '.Search-pc__item',
                '.product-item',
                '[class*="product"]',
                '[class*="item"]',
                'div[class*="product"]',
                'li[class*="product"]',
                'div[class*="item"]',
                'li[class*="item"]',
                '.item-list .item',
                '.product-list .product',
                '.search-result .item',
                '[class*="Search"]',
                '[class*="search"]'
            ]
            
            print("\n=== 상품 컨테이너 분석 ===")
            for selector in selectors:
                products = soup.select(selector)
                if products:
                    print(f"선택자 '{selector}': {len(products)}개 발견")
                    
                    # 첫 번째 상품의 구조 분석
                    if len(products) > 0:
                        first_product = products[0]
                        print(f"  첫 번째 상품 HTML 구조:")
                        print(f"  {first_product}")
                        print()
                        
                        # 상품명 요소 찾기
                        name_selectors = [
                            '[class*="desc"]',
                            '[class*="name"]',
                            'h3', 'h4', 'a',
                            '.item-name',
                            '.product-name',
                            '.name'
                        ]
                        
                        for name_selector in name_selectors:
                            name_elem = first_product.select_one(name_selector)
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    print(f"  상품명 발견 ({name_selector}): {name}")
                        
                        # 가격 요소 찾기
                        price_selectors = [
                            '[class*="price"]',
                            '[class*="cost"]',
                            '[class*="amount"]',
                            '.price',
                            '.cost',
                            '.amount',
                            'strong'
                        ]
                        
                        for price_selector in price_selectors:
                            price_elem = first_product.select_one(price_selector)
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                if price_text and any(char.isdigit() for char in price_text):
                                    print(f"  가격 발견 ({price_selector}): {price_text}")
                        
                        print()
                        break  # 첫 번째 성공한 선택자에서 분석 완료
                else:
                    print(f"선택자 '{selector}': 0개 발견")
            
            # 전체 페이지에서 상품 관련 텍스트 찾기
            print("=== 페이지 내 상품 관련 텍스트 ===")
            all_text = soup.get_text()
            lines = all_text.split('\n')
            
            product_keywords = ['마스크', 'Mask', '상품', 'Product', '가격', 'Price', '원']
            found_lines = []
            
            for line in lines:
                line = line.strip()
                if line and any(keyword in line for keyword in product_keywords):
                    if len(line) > 5 and len(line) < 200:  # 적절한 길이의 텍스트만
                        found_lines.append(line)
            
            print(f"상품 관련 텍스트 {len(found_lines)}개 발견:")
            for i, line in enumerate(found_lines[:20]):  # 처음 20개만
                print(f"  {i+1}. {line}")
            
        else:
            print(f"HTTP 요청 실패: {response.status_code}")
            
    except Exception as e:
        print(f"분석 실패: {e}")

if __name__ == "__main__":
    analyze_dvmall_structure() 