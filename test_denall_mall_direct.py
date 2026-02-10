#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 직접 로그인 시도
"""

import requests
from bs4 import BeautifulSoup
import time
import json

class DenallMallDirectLogin:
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
    
    def try_mall_login(self, username, password):
        """덴올 쇼핑몰 직접 로그인 시도"""
        try:
            print("덴올 쇼핑몰 직접 로그인 시도...")
            
            # 쇼핑몰 로그인 페이지 접속
            login_url = f"{self.base_url}/member/member.do"
            login_params = {
                'method': 'login'
            }
            
            response = self.session.get(login_url, params=login_params, timeout=10)
            print(f"쇼핑몰 로그인 페이지 응답: {response.status_code}")
            
            if response.status_code == 200:
                # HTML 저장
                with open('덴올_쇼핑몰_로그인페이지.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print("쇼핑몰 로그인 페이지 HTML 저장")
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 로그인 폼 찾기
                login_form = soup.find('form')
                if login_form:
                    action = login_form.get('action', '')
                    method = login_form.get('method', 'POST')
                    print(f"로그인 폼: {method} {action}")
                    
                    # 입력 필드 확인
                    inputs = login_form.find_all('input')
                    form_data = {}
                    for inp in inputs:
                        name = inp.get('name', '')
                        value = inp.get('value', '')
                        if name:
                            form_data[name] = value
                            print(f"  - {name}: {value}")
                    
                    # 로그인 데이터 설정
                    form_data['user_id'] = username
                    form_data['user_pw'] = password
                    
                    # 로그인 요청
                    if action:
                        if not action.startswith('http'):
                            action = self.base_url + action
                    else:
                        action = login_url
                    
                    print(f"로그인 요청 URL: {action}")
                    print(f"로그인 데이터: {form_data}")
                    
                    login_response = self.session.post(
                        action,
                        data=form_data,
                        timeout=15
                    )
                    
                    print(f"로그인 응답: {login_response.status_code}")
                    
                    if login_response.status_code == 200:
                        # HTML 저장
                        with open('덴올_쇼핑몰_로그인결과.html', 'w', encoding='utf-8') as f:
                            f.write(login_response.text)
                        print("로그인 결과 HTML 저장")
                        
                        # 로그인 성공 확인
                        if "로그인" in login_response.text and "성공" in login_response.text:
                            print("✅ 쇼핑몰 로그인 성공")
                            return True
                        elif "로그인" in login_response.text and "실패" in login_response.text:
                            print("❌ 쇼핑몰 로그인 실패")
                            return False
                        else:
                            # 다른 방법으로 확인
                            soup = BeautifulSoup(login_response.content, 'html.parser')
                            if soup.find('a', href=lambda x: x and 'logout' in x):
                                print("✅ 쇼핑몰 로그인 성공 (로그아웃 링크 발견)")
                                return True
                            else:
                                print("❌ 쇼핑몰 로그인 실패 (로그아웃 링크 없음)")
                                return False
                    
                    else:
                        print(f"❌ 로그인 요청 실패: {login_response.status_code}")
                        return False
                
                else:
                    print("❌ 로그인 폼을 찾을 수 없습니다")
                    return False
            
            else:
                print(f"❌ 로그인 페이지 접근 실패: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"쇼핑몰 로그인 중 오류: {e}")
            return False
    
    def search_after_login(self, keyword):
        """로그인 후 검색 시도"""
        try:
            print(f"로그인 후 검색 시도: {keyword}")
            
            # 검색 URL
            search_url = f"{self.base_url}/search/search.do"
            search_params = {
                're_search_word': keyword
            }
            
            response = self.session.get(
                search_url,
                params=search_params,
                timeout=15
            )
            
            print(f"검색 응답: {response.status_code}")
            
            if response.status_code == 200:
                # HTML 저장
                with open(f'덴올_쇼핑몰_로그인후검색_{keyword}.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print(f"로그인 후 검색 HTML 저장")
                
                # 로그인 필요 확인
                if "로그인" in response.text and "이용 가능" in response.text:
                    print("❌ 여전히 로그인이 필요합니다")
                    return False
                
                # 상품 목록 확인
                soup = BeautifulSoup(response.content, 'html.parser')
                products = soup.find_all(['div', 'tr', 'li'], class_=lambda x: x and any(word in x.lower() for word in ['product', 'item', 'goods']))
                print(f"상품 요소 수: {len(products)}")
                
                if products:
                    print("✅ 상품 발견!")
                    return True
                else:
                    print("❌ 상품을 찾을 수 없습니다")
                    return False
            
            else:
                print(f"❌ 검색 실패: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"검색 중 오류: {e}")
            return False

def test_denall_mall_direct():
    """덴올 쇼핑몰 직접 로그인 테스트"""
    
    # 계정 정보
    username = "songynjn8"
    password = "syj@767408"
    
    scraper = DenallMallDirectLogin()
    
    # 포털 로그인 테스트
    if scraper.login(username, password):
        print("\n=== 포털 로그인 성공! 쇼핑몰 로그인 시도 ===")
        
        # 쇼핑몰 로그인 시도
        if scraper.try_mall_login(username, password):
            print("\n=== 쇼핑몰 로그인 성공! 검색 테스트 ===")
            
            # 검색 테스트
            if scraper.search_after_login("마스크"):
                print("✅ 검색 성공!")
            else:
                print("❌ 검색 실패")
        else:
            print("❌ 쇼핑몰 로그인 실패")
    
    else:
        print("❌ 포털 로그인 실패")

if __name__ == "__main__":
    test_denall_mall_direct() 