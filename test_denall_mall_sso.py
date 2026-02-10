#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 SSO 로그인 테스트
"""

import requests
from bs4 import BeautifulSoup
import time
import json

class DenallMallSSOScraper:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://mall.denall.com"
        self.member_url = "https://member.denall.com"
        self.login_url = "https://member.denall.com/idp/login"
        self.api_url = "https://member.denall.com/idp/api/auth/token"
        self.sso_url = "https://mall.denall.com/members.do"
        
        # 헤더 설정
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        self.logged_in = False
        self.access_token = None
    
    def login(self, username, password):
        """덴올 API 로그인"""
        try:
            print(f"덴올 API 로그인 시도: {username}")
            
            # 로그인 페이지 접속
            login_params = {
                'channel-id': 'DenALLTV',
                'lang': 'ko_KR'
            }
            
            response = self.session.get(
                self.login_url,
                params=login_params,
                timeout=10
            )
            
            if response.status_code != 200:
                print(f"로그인 페이지 접속 실패: {response.status_code}")
                return False
            
            # API 로그인 요청
            api_params = {
                'user-name': username,
                'sequence': 0
            }
            
            # 비밀번호를 문자열로 직접 전송
            api_response = self.session.post(
                self.api_url,
                params=api_params,
                data=password,
                timeout=10
            )
            
            if api_response.status_code == 200:
                try:
                    data = api_response.json()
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
            
            else:
                print(f"❌ 로그인 실패: {api_response.status_code}")
                return False
                
        except Exception as e:
            print(f"로그인 중 오류: {e}")
            return False
    
    def sso_login_to_mall(self):
        """덴올 쇼핑몰 SSO 로그인"""
        if not self.logged_in:
            print("❌ 먼저 포털 로그인이 필요합니다")
            return False
        
        try:
            print("덴올 쇼핑몰 SSO 로그인 시도...")
            
            # SSO 로그인 URL
            sso_params = {
                'method': 'ssoLogin',
                'trans_url': '/main/main.do?method=main'
            }
            
            response = self.session.get(
                self.sso_url,
                params=sso_params,
                timeout=15
            )
            
            print(f"SSO 로그인 응답: {response.status_code}")
            print(f"SSO 로그인 URL: {response.url}")
            
            if response.status_code == 200:
                # HTML 저장
                with open('덴올_쇼핑몰_sso.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print("SSO 로그인 HTML 저장: 덴올_쇼핑몰_sso.html")
                
                # 로그인 성공 확인
                if "로그인" in response.text and "성공" in response.text:
                    print("✅ SSO 로그인 성공")
                    return True
                elif "로그인" in response.text and "실패" in response.text:
                    print("❌ SSO 로그인 실패")
                    return False
                else:
                    # 다른 방법으로 확인
                    soup = BeautifulSoup(response.content, 'html.parser')
                    if soup.find('a', href=lambda x: x and 'logout' in x):
                        print("✅ SSO 로그인 성공 (로그아웃 링크 발견)")
                        return True
                    else:
                        print("❌ SSO 로그인 실패 (로그아웃 링크 없음)")
                        return False
            
            else:
                print(f"❌ SSO 로그인 실패: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"SSO 로그인 중 오류: {e}")
            return False
    
    def search_mall(self, keyword):
        """덴올 쇼핑몰 검색"""
        if not self.logged_in:
            print("❌ 로그인이 필요합니다")
            return []
        
        try:
            print(f"덴올 쇼핑몰 검색 시작: {keyword}")
            
            # 먼저 SSO 로그인 시도
            if not self.sso_login_to_mall():
                print("❌ SSO 로그인 실패")
                return []
            
            # 검색 페이지로 직접 이동
            search_url = f"{self.base_url}/search/search.do"
            search_params = {
                're_search_word': keyword
            }
            
            response = self.session.get(
                search_url,
                params=search_params,
                timeout=15
            )
            
            print(f"검색 페이지 응답: {response.status_code}")
            print(f"검색 URL: {response.url}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # HTML 저장
                with open(f'덴올_쇼핑몰_search_{keyword}.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print(f"검색 결과 HTML 저장: 덴올_쇼핑몰_search_{keyword}.html")
                
                # 로그인 필요 메시지 확인
                if "로그인 후 이용 가능" in response.text:
                    print("❌ 여전히 로그인이 필요합니다")
                    return []
                
                # 상품 목록 찾기
                products = []
                
                # 다양한 상품 컨테이너 선택자 시도
                product_selectors = [
                    'div.product-item', 'div.item', 'li.product', 'div.goods',
                    'div.prd_item', 'div.item_box', 'div.product',
                    'table.product-list tr', 'table.item-list tr',
                    'div.list-item', 'div.search-item', 'div.result-item',
                    '[class*="product"]', '[class*="item"]', '[class*="goods"]',
                    'tr[bgcolor="#FFFFFF"]', 'tr[bgcolor="#F8F8F8"]'
                ]
                
                for selector in product_selectors:
                    items = soup.select(selector)
                    if items:
                        print(f"선택자 '{selector}'로 {len(items)}개 항목 발견")
                        products = items
                        break
                
                if not products:
                    print("상품 목록을 찾을 수 없습니다")
                    # 검색 결과 없음 메시지 확인
                    no_result_selectors = [
                        'div.no-result', 'div.empty-result', 'div.search-empty',
                        'p.no-data', 'div.result-empty', 'div.no-item'
                    ]
                    for selector in no_result_selectors:
                        no_result = soup.select_one(selector)
                        if no_result:
                            print(f"검색 결과 없음: {no_result.get_text(strip=True)}")
                            break
                    return []
                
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
                                    import re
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
                                link = self.base_url + link
                        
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
                return results
            
            else:
                print(f"검색 실패: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"검색 중 오류: {e}")
            return []

def test_denall_mall_sso():
    """덴올 쇼핑몰 SSO 로그인 테스트"""
    
    # 계정 정보
    username = "songynjn8"
    password = "syj@767408"
    
    scraper = DenallMallSSOScraper()
    
    # 로그인 테스트
    if scraper.login(username, password):
        print("\n=== 로그인 성공! 쇼핑몰 SSO 로그인 테스트 시작 ===")
        
        # SSO 로그인 테스트
        if scraper.sso_login_to_mall():
            print("\n=== SSO 로그인 성공! 검색 테스트 시작 ===")
            
            # 검색 테스트
            test_keywords = ["마스크", "글러브"]
            
            for keyword in test_keywords:
                print(f"\n--- {keyword} 검색 ---")
                products = scraper.search_mall(keyword)
                
                if products:
                    print(f"발견된 상품: {len(products)}개")
                    for i, product in enumerate(products[:5], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원")
                else:
                    print("검색 결과 없음")
                
                time.sleep(2)  # 요청 간격
        else:
            print("❌ SSO 로그인 실패")
    
    else:
        print("❌ 로그인 실패")

if __name__ == "__main__":
    test_denall_mall_sso() 