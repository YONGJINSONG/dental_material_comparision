#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 API 로그인 테스트 (수정된 버전)
"""

import requests
from bs4 import BeautifulSoup
import time
import json

class DenallApiLoginScraperFixed:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://www.denall.com"
        self.member_url = "https://member.denall.com"
        self.login_url = "https://member.denall.com/idp/login"
        self.api_url = "https://member.denall.com/idp/api/auth/token"
        
        # 헤더 설정
        self.session.headers.update({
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
        
        self.logged_in = False
        self.access_token = None
    
    def get_login_page(self):
        """로그인 페이지 접속하여 세션 초기화"""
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
            return response.status_code == 200
            
        except Exception as e:
            print(f"로그인 페이지 접속 오류: {e}")
            return False
    
    def login(self, username, password):
        """덴올 API 로그인"""
        try:
            print(f"덴올 API 로그인 시도: {username}")
            
            # 먼저 로그인 페이지 접속
            if not self.get_login_page():
                print("❌ 로그인 페이지 접속 실패")
                return False
            
            # API 로그인 요청
            api_params = {
                'user-name': username,
                'sequence': 0
            }
            
            # 비밀번호를 문자열로 직접 전송 (JSON으로 감싸지 않음)
            response = self.session.post(
                self.api_url,
                params=api_params,
                data=password,  # JSON으로 감싸지 않고 직접 전송
                timeout=10
            )
            
            print(f"API 로그인 응답: {response.status_code}")
            print(f"응답 헤더: {dict(response.headers)}")
            
            # 응답 내용 저장
            with open('덴올_api_response_fixed.json', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("API 응답 JSON 저장: 덴올_api_response_fixed.json")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"응답 데이터: {data}")
                    
                    if 'access_token' in data:
                        self.access_token = data['access_token']
                        print(f"✅ 로그인 성공! 액세스 토큰: {self.access_token[:20]}...")
                        self.logged_in = True
                        return True
                    else:
                        print("❌ 액세스 토큰이 없습니다")
                        return False
                        
                except json.JSONDecodeError:
                    print("❌ JSON 파싱 실패")
                    return False
            
            elif response.status_code == 401:
                try:
                    error_data = response.json()
                    print(f"❌ 로그인 실패: {error_data}")
                    
                    # 특정 오류 처리
                    if error_data.get('error') == 'un_integrated':
                        print("❌ 통합되지 않은 계정입니다")
                    elif error_data.get('error') == 'unauthorized':
                        error_desc = error_data.get('error_description', '')
                        if 'Try next staff search sequence' in error_desc:
                            print("❌ 직원 검색 시퀀스 오류")
                        elif 'User account is suspended' in error_desc:
                            print("❌ 계정이 정지되었습니다")
                        else:
                            print(f"❌ 인증 실패: {error_desc}")
                    else:
                        print("❌ 알 수 없는 인증 오류")
                    
                    return False
                    
                except json.JSONDecodeError:
                    print("❌ 오류 응답 파싱 실패")
                    return False
            
            else:
                print(f"❌ 예상치 못한 응답 코드: {response.status_code}")
                print(f"응답 내용: {response.text}")
                return False
            
        except Exception as e:
            print(f"로그인 중 오류: {e}")
            return False
    
    def test_search_with_token(self, keyword):
        """액세스 토큰으로 검색 테스트"""
        if not self.logged_in or not self.access_token:
            print("❌ 로그인이 필요합니다")
            return []
        
        try:
            print(f"검색 시작: {keyword}")
            
            # 덴올 쇼핑몰 검색 URL 시도
            search_urls = [
                f"{self.base_url}/search",
                "https://mall.denall.com/search",
                "https://shop.denall.com/search"
            ]
            
            # 액세스 토큰을 헤더에 추가
            headers = self.session.headers.copy()
            headers['Authorization'] = f'Bearer {self.access_token}'
            
            for search_url in search_urls:
                try:
                    print(f"검색 URL 시도: {search_url}")
                    
                    search_params = {
                        'q': keyword,
                        'type': 'product'
                    }
                    
                    # 검색 요청
                    response = self.session.get(
                        search_url,
                        params=search_params,
                        headers=headers,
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
                            '.product-item',
                            '.item',
                            '.product',
                            'a[href*="product"]',
                            '.search-result',
                            '.goods_item',
                            '.item_list li'
                        ]
                        
                        for selector in selectors:
                            items = soup.select(selector)
                            if items:
                                print(f"선택자 '{selector}'로 {len(items)}개 항목 발견")
                                break
                        
                        if not items:
                            print("상품 목록을 찾을 수 없습니다")
                            continue
                        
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
                        continue
                        
                except Exception as e:
                    print(f"검색 URL {search_url} 오류: {e}")
                    continue
            
            print("모든 검색 URL 시도 실패")
            return []
                
        except Exception as e:
            print(f"검색 중 오류: {e}")
            return []

def test_denall_api_login_fixed():
    """덴올 API 로그인 테스트 (수정된 버전)"""
    
    # 계정 정보
    username = "songynjn8"
    password = "syj@767408"
    
    scraper = DenallApiLoginScraperFixed()
    
    # 로그인 테스트
    if scraper.login(username, password):
        print("\n=== 로그인 성공! 검색 테스트 시작 ===")
        
        # 검색 테스트
        test_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in test_keywords:
            print(f"\n--- {keyword} 검색 ---")
            products = scraper.test_search_with_token(keyword)
            
            if products:
                print(f"발견된 상품: {len(products)}개")
                for i, product in enumerate(products[:5], 1):
                    print(f"  {i}. {product['name']} - {product['price']}")
            else:
                print("검색 결과 없음")
            
            time.sleep(2)  # 요청 간격
    
    else:
        print("❌ 로그인 실패")

if __name__ == "__main__":
    test_denall_api_login_fixed() 