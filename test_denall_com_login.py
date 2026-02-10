#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올.com 로그인 테스트
"""

import requests
from bs4 import BeautifulSoup
import time
import json

class DenallComScraper:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://www.denall.com"
        self.member_url = "https://member.denall.com"
        self.login_url = "https://member.denall.com/idp/login"
        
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
            'Sec-Fetch-Site': 'cross-site',
            'Cache-Control': 'max-age=0'
        })
        
        self.logged_in = False
    
    def get_login_page(self):
        """로그인 페이지 가져오기"""
        try:
            print("로그인 페이지 접속 중...")
            
            # 로그인 페이지 파라미터
            login_params = {
                'channel-id': 'DenALLTV',
                'lang': 'ko_KR'
            }
            
            response = self.session.get(
                self.login_url,
                params=login_params,
                timeout=10
            )
            
            print(f"로그인 페이지 응답: {response.status_code}")
            print(f"로그인 페이지 URL: {response.url}")
            
            if response.status_code == 200:
                # HTML 저장
                with open('덴올_login_page.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print("로그인 페이지 HTML 저장: 덴올_login_page.html")
                
                # 로그인 폼 분석
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 폼 찾기
                forms = soup.find_all('form')
                print(f"발견된 폼 수: {len(forms)}")
                
                for i, form in enumerate(forms):
                    action = form.get('action', '')
                    method = form.get('method', 'GET')
                    print(f"폼 {i+1}: action={action}, method={method}")
                    
                    # 입력 필드 찾기
                    inputs = form.find_all('input')
                    for inp in inputs:
                        name = inp.get('name', '')
                        type_attr = inp.get('type', '')
                        placeholder = inp.get('placeholder', '')
                        print(f"  입력 필드: {name} ({type_attr}) - {placeholder}")
                
                return True
            
            return False
            
        except Exception as e:
            print(f"로그인 페이지 접속 오류: {e}")
            return False
    
    def login(self, username, password):
        """덴올 로그인"""
        try:
            print(f"덴올 로그인 시도: {username}")
            
            # 먼저 메인 페이지 접속
            response = self.session.get(self.base_url, timeout=10)
            print(f"메인 페이지 접속: {response.status_code}")
            
            # 로그인 페이지 가져오기
            if not self.get_login_page():
                print("❌ 로그인 페이지 접속 실패")
                return False
            
            # 로그인 폼 데이터 (실제 폼 구조에 따라 수정 필요)
            login_data = {
                'username': username,
                'password': password,
                'channel-id': 'DenALLTV',
                'lang': 'ko_KR'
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
                # 응답 내용 확인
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
            
            # 검색 URL (실제 검색 URL로 수정 필요)
            search_url = f"{self.base_url}/search"
            search_params = {
                'q': keyword,
                'type': 'product'
            }
            
            # 검색 요청
            response = self.session.get(
                search_url,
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
                
                # 상품 목록 찾기 (실제 구조에 따라 수정 필요)
                products = []
                
                # 다양한 상품 컨테이너 선택자 시도
                selectors = [
                    '.product-item',
                    '.item',
                    '.product',
                    'a[href*="product"]',
                    '.search-result'
                ]
                
                for selector in selectors:
                    items = soup.select(selector)
                    if items:
                        print(f"선택자 '{selector}'로 {len(items)}개 항목 발견")
                        break
                
                if not items:
                    print("상품 목록을 찾을 수 없습니다")
                    return []
                
                # 상품 정보 추출
                for item in items[:10]:  # 처음 10개만
                    try:
                        # 상품명
                        name_elem = item.select_one('h3') or item.select_one('.title') or item.select_one('a')
                        name = name_elem.get_text(strip=True) if name_elem else "상품명 없음"
                        
                        # 가격
                        price_elem = item.select_one('.price') or item.select_one('.cost') or item.select_one('b')
                        price = price_elem.get_text(strip=True) if price_elem else "가격 정보 없음"
                        
                        # 링크
                        link_elem = item.select_one('a')
                        link = link_elem['href'] if link_elem and 'href' in link_elem.attrs else ""
                        if link and not link.startswith('http'):
                            link = self.base_url + link
                        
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

def test_denall_com_login():
    """덴올.com 로그인 테스트"""
    
    # 계정 정보
    username = "songynjn8"
    password = "syj@767408"
    
    scraper = DenallComScraper()
    
    # 로그인 페이지 확인
    if scraper.get_login_page():
        print("\n=== 로그인 페이지 확인 완료 ===")
        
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
            print("❌ 로그인 실패")
    
    else:
        print("❌ 로그인 페이지 접속 실패")

if __name__ == "__main__":
    test_denall_com_login() 