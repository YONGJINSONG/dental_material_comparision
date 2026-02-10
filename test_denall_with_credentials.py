#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 계정으로 로그인 테스트
"""

import requests
from bs4 import BeautifulSoup
import time
import json

class DenallScraperWithLogin:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://www.denall.co.kr"
        self.login_url = "https://www.denall.co.kr/bbs/login_check.php"
        self.search_url = "https://www.denall.co.kr/shop/search.php"
        
        # 헤더 설정
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        })
        
        self.logged_in = False
    
    def login(self, username, password):
        """덴올 로그인"""
        try:
            print(f"덴올 로그인 시도: {username}")
            
            # 먼저 메인 페이지 접속하여 세션 초기화
            response = self.session.get(self.base_url, timeout=10)
            print(f"메인 페이지 접속: {response.status_code}")
            
            # 로그인 폼 데이터
            login_data = {
                'mb_id': username,
                'mb_password': password,
                'auto_login': '1'
            }
            
            # 로그인 요청
            response = self.session.post(
                self.login_url,
                data=login_data,
                timeout=10,
                allow_redirects=True
            )
            
            print(f"로그인 응답: {response.status_code}")
            print(f"로그인 후 URL: {response.url}")
            
            # 로그인 성공 여부 확인
            if response.status_code == 200:
                # 로그인 성공 페이지 확인
                if "로그인" in response.text and "성공" in response.text:
                    print("✅ 로그인 성공")
                    self.logged_in = True
                    return True
                elif "로그인" in response.text and "실패" in response.text:
                    print("❌ 로그인 실패")
                    return False
                else:
                    # 다른 방법으로 로그인 상태 확인
                    response = self.session.get(self.base_url, timeout=10)
                    if "로그아웃" in response.text or username in response.text:
                        print("✅ 로그인 성공 (상태 확인)")
                        self.logged_in = True
                        return True
                    else:
                        print("❌ 로그인 실패 (상태 확인)")
                        return False
            
            return False
            
        except Exception as e:
            print(f"로그인 중 오류: {e}")
            return False
    
    def search_materials(self, keyword):
        """재료 검색"""
        if not self.logged_in:
            print("❌ 로그인이 필요합니다")
            return []
        
        try:
            print(f"검색 시작: {keyword}")
            
            # 검색 파라미터
            search_params = {
                'stx': keyword,
                'sca': '',
                'sfl': 'wr_subject||wr_content',
                'stx': keyword
            }
            
            # 검색 요청
            response = self.session.get(
                self.search_url,
                params=search_params,
                timeout=15
            )
            
            print(f"검색 응답: {response.status_code}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 디버그: HTML 저장
                with open(f'덴올_search_results_{keyword}.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print(f"검색 결과 HTML 저장: 덴올_search_results_{keyword}.html")
                
                # 상품 목록 찾기
                products = []
                
                # 다양한 상품 컨테이너 선택자 시도
                selectors = [
                    '.item_list li',
                    '.product_list li',
                    '.item',
                    '.product',
                    'tr[onclick*="item.php"]',
                    'a[href*="item.php"]'
                ]
                
                for selector in selectors:
                    items = soup.select(selector)
                    if items:
                        print(f"선택자 '{selector}'로 {len(items)}개 항목 발견")
                        break
                
                if not items:
                    print("상품 목록을 찾을 수 없습니다")
                    # 전체 텍스트에서 상품 정보 추출 시도
                    text = soup.get_text()
                    if keyword in text:
                        print(f"키워드 '{keyword}'가 페이지에 포함되어 있습니다")
                    return []
                
                # 상품 정보 추출
                for item in items[:10]:  # 처음 10개만
                    try:
                        # 상품명
                        name_elem = item.select_one('a[href*="item.php"]') or item.select_one('.item_name') or item.select_one('strong')
                        name = name_elem.get_text(strip=True) if name_elem else "상품명 없음"
                        
                        # 가격
                        price_elem = item.select_one('.price') or item.select_one('.cost') or item.select_one('b')
                        price = price_elem.get_text(strip=True) if price_elem else "가격 정보 없음"
                        
                        # 링크
                        link_elem = item.select_one('a[href*="item.php"]')
                        link = self.base_url + link_elem['href'] if link_elem and 'href' in link_elem.attrs else ""
                        
                        if name and name != "상품명 없음":
                            products.append({
                                'name': name,
                                'price': price,
                                'link': link
                            })
                    
                    except Exception as e:
                        print(f"상품 정보 추출 오류: {e}")
                        continue
                
                print(f"추출된 상품 수: {len(products)}")
                return products
            
            else:
                print(f"검색 실패: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"검색 중 오류: {e}")
            return []

def test_denall_with_credentials():
    """덴올 계정으로 로그인 및 검색 테스트"""
    
    # 계정 정보
    username = "songynjn8"
    password = "syj@767408"
    
    scraper = DenallScraperWithLogin()
    
    # 로그인 테스트
    if scraper.login(username, password):
        print("\n=== 로그인 성공! 검색 테스트 시작 ===")
        
        # 검색 테스트
        test_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in test_keywords:
            print(f"\n--- {keyword} 검색 ---")
            products = scraper.search_materials(keyword)
            
            if products:
                print(f"발견된 상품: {len(products)}개")
                for i, product in enumerate(products[:5], 1):
                    print(f"  {i}. {product['name']} - {product['price']}")
            else:
                print("검색 결과 없음")
            
            time.sleep(2)  # 요청 간격
    
    else:
        print("❌ 로그인 실패로 검색을 진행할 수 없습니다")

if __name__ == "__main__":
    test_denall_with_credentials() 