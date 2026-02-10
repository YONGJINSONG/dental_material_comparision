#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 구조 탐색
"""

import requests
from bs4 import BeautifulSoup
import time
import json

class DenallMallExplorer:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://mall.denall.com"
        self.member_url = "https://member.denall.com"
        self.login_url = "https://member.denall.com/idp/login"
        self.api_url = "https://member.denall.com/idp/api/auth/token"
        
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
    
    def explore_mall_structure(self):
        """덴올 쇼핑몰 구조 탐색"""
        try:
            print("덴올 쇼핑몰 구조 탐색 시작...")
            
            # 메인 페이지 접속
            response = self.session.get(self.base_url, timeout=10)
            print(f"메인 페이지 응답: {response.status_code}")
            
            if response.status_code == 200:
                # HTML 저장
                with open('덴올_쇼핑몰_메인.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print("메인 페이지 HTML 저장: 덴올_쇼핑몰_메인.html")
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 로그인 관련 링크 찾기
                login_links = soup.find_all('a', href=lambda x: x and ('login' in x.lower() or 'member' in x.lower()))
                print(f"로그인 관련 링크 수: {len(login_links)}")
                for link in login_links[:5]:
                    print(f"  - {link.get('href')} : {link.get_text(strip=True)}")
                
                # 검색 관련 링크 찾기
                search_links = soup.find_all('a', href=lambda x: x and 'search' in x.lower())
                print(f"검색 관련 링크 수: {len(search_links)}")
                for link in search_links[:5]:
                    print(f"  - {link.get('href')} : {link.get_text(strip=True)}")
                
                # 폼 찾기
                forms = soup.find_all('form')
                print(f"폼 수: {len(forms)}")
                for form in forms:
                    action = form.get('action', '')
                    method = form.get('method', 'GET')
                    print(f"  - {method} {action}")
                    
                    # 입력 필드 확인
                    inputs = form.find_all('input')
                    for inp in inputs:
                        name = inp.get('name', '')
                        type_attr = inp.get('type', '')
                        if name:
                            print(f"    - {type_attr}: {name}")
            
            # 다양한 URL 패턴 시도
            test_urls = [
                f"{self.base_url}/login",
                f"{self.base_url}/member",
                f"{self.base_url}/user",
                f"{self.base_url}/auth",
                f"{self.base_url}/search",
                f"{self.base_url}/goods",
                f"{self.base_url}/product"
            ]
            
            for url in test_urls:
                try:
                    response = self.session.get(url, timeout=5)
                    print(f"{url} : {response.status_code}")
                    if response.status_code == 200:
                        print(f"  - 접근 가능: {url}")
                except:
                    print(f"{url} : 접근 불가")
            
        except Exception as e:
            print(f"구조 탐색 중 오류: {e}")
    
    def try_direct_search(self, keyword):
        """직접 검색 시도"""
        try:
            print(f"직접 검색 시도: {keyword}")
            
            # 다양한 검색 URL 패턴 시도
            search_patterns = [
                f"{self.base_url}/search?keyword={keyword}",
                f"{self.base_url}/search?q={keyword}",
                f"{self.base_url}/search?search={keyword}",
                f"{self.base_url}/goods/search?keyword={keyword}",
                f"{self.base_url}/product/search?keyword={keyword}",
                f"{self.base_url}/search/search.do?re_search_word={keyword}",
                f"{self.base_url}/search/search.do?keyword={keyword}",
                f"{self.base_url}/search/search.do?search={keyword}"
            ]
            
            for url in search_patterns:
                try:
                    print(f"시도: {url}")
                    response = self.session.get(url, timeout=10)
                    print(f"  응답: {response.status_code}")
                    
                    if response.status_code == 200:
                        # HTML 저장
                        filename = f'덴올_쇼핑몰_직접검색_{keyword}_{search_patterns.index(url)}.html'
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(response.text)
                        print(f"  HTML 저장: {filename}")
                        
                        # 로그인 필요 확인
                        if "로그인" in response.text and "이용 가능" in response.text:
                            print("  - 로그인 필요")
                        else:
                            print("  - 로그인 불필요 또는 성공")
                            
                            # 상품 목록 확인
                            soup = BeautifulSoup(response.content, 'html.parser')
                            products = soup.find_all(['div', 'tr', 'li'], class_=lambda x: x and any(word in x.lower() for word in ['product', 'item', 'goods']))
                            print(f"  - 상품 요소 수: {len(products)}")
                            
                            if products:
                                print("  - 상품 발견!")
                                return url
                    
                    time.sleep(1)  # 요청 간격
                    
                except Exception as e:
                    print(f"  오류: {e}")
                    continue
            
            return None
            
        except Exception as e:
            print(f"직접 검색 중 오류: {e}")
            return None

def test_denall_mall_explore():
    """덴올 쇼핑몰 구조 탐색 테스트"""
    
    # 계정 정보
    username = "songynjn8"
    password = "syj@767408"
    
    explorer = DenallMallExplorer()
    
    # 로그인 테스트
    if explorer.login(username, password):
        print("\n=== 로그인 성공! 쇼핑몰 구조 탐색 시작 ===")
        
        # 구조 탐색
        explorer.explore_mall_structure()
        
        # 직접 검색 시도
        print("\n=== 직접 검색 시도 ===")
        working_url = explorer.try_direct_search("마스크")
        
        if working_url:
            print(f"\n✅ 작동하는 검색 URL 발견: {working_url}")
        else:
            print("\n❌ 작동하는 검색 URL을 찾을 수 없습니다")
    
    else:
        print("❌ 로그인 실패")

if __name__ == "__main__":
    test_denall_mall_explore() 