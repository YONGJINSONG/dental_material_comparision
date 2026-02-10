#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 동적 로그인 폼 테스트
"""

import requests
from bs4 import BeautifulSoup
import time
import json

class DenallFragmentLoginScraper:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://www.denall.com"
        self.member_url = "https://member.denall.com"
        self.login_url = "https://member.denall.com/idp/login"
        self.fragment_url = "https://member.denall.com/idp/login/fragment"
        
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
            'Cache-Control': 'max-age=0',
            'Referer': 'https://member.denall.com/idp/login?channel-id=DenALLTV&lang=ko_KR'
        })
        
        self.logged_in = False
    
    def get_login_fragment(self):
        """로그인 폼 프래그먼트 가져오기"""
        try:
            print("로그인 폼 프래그먼트 가져오기...")
            
            # 먼저 로그인 페이지 접속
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
            
            # 로그인 폼 프래그먼트 가져오기
            fragment_response = self.session.get(
                f"{self.fragment_url}/login",
                timeout=10
            )
            
            print(f"프래그먼트 응답: {fragment_response.status_code}")
            
            if fragment_response.status_code == 200:
                # HTML 저장
                with open('덴올_login_fragment.html', 'w', encoding='utf-8') as f:
                    f.write(fragment_response.text)
                print("로그인 폼 프래그먼트 HTML 저장: 덴올_login_fragment.html")
                
                # 로그인 폼 분석
                soup = BeautifulSoup(fragment_response.content, 'html.parser')
                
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
                        id_attr = inp.get('id', '')
                        print(f"  입력 필드: {name} ({type_attr}) - {placeholder} [id={id_attr}]")
                
                return True
            
            return False
            
        except Exception as e:
            print(f"로그인 폼 프래그먼트 가져오기 오류: {e}")
            return False
    
    def login(self, username, password):
        """덴올 로그인"""
        try:
            print(f"덴올 로그인 시도: {username}")
            
            # 로그인 폼 프래그먼트 가져오기
            if not self.get_login_fragment():
                print("❌ 로그인 폼 프래그먼트 가져오기 실패")
                return False
            
            # 로그인 폼 프래그먼트 HTML 읽기
            with open('덴올_login_fragment.html', 'r', encoding='utf-8') as f:
                fragment_html = f.read()
            
            soup = BeautifulSoup(fragment_html, 'html.parser')
            
            # 로그인 폼 찾기
            login_form = soup.find('form')
            if not login_form:
                print("❌ 로그인 폼을 찾을 수 없습니다")
                return False
            
            # 폼 액션 URL
            form_action = login_form.get('action', '')
            if not form_action:
                form_action = "/idp/login"
            
            # CSRF 토큰 찾기
            csrf_token = ""
            csrf_input = soup.find('input', {'name': '_csrf'}) or soup.find('input', {'name': 'csrf'})
            if csrf_input:
                csrf_token = csrf_input.get('value', '')
                print(f"CSRF 토큰 발견: {csrf_token}")
            
            # 로그인 폼 데이터
            login_data = {
                'username': username,
                'password': password,
                'channel-id': 'DenALLTV',
                'lang': 'ko_KR'
            }
            
            if csrf_token:
                login_data['_csrf'] = csrf_token
            
            # 실제 입력 필드명 찾기
            inputs = login_form.find_all('input')
            for inp in inputs:
                name = inp.get('name', '')
                type_attr = inp.get('type', '')
                if type_attr == 'text' and not name in login_data:
                    login_data[name] = username
                elif type_attr == 'password' and not name in login_data:
                    login_data[name] = password
            
            print(f"로그인 데이터: {login_data}")
            
            # 로그인 요청
            login_url = f"{self.member_url}{form_action}"
            response = self.session.post(
                login_url,
                data=login_data,
                timeout=10,
                allow_redirects=True
            )
            
            print(f"로그인 응답: {response.status_code}")
            print(f"로그인 후 URL: {response.url}")
            
            # 응답 내용 저장
            with open('덴올_login_response.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("로그인 응답 HTML 저장: 덴올_login_response.html")
            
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
                elif "error" in response.text.lower() or "fail" in response.text.lower():
                    print("❌ 로그인 실패 (에러 메시지)")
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

def test_denall_fragment_login():
    """덴올 프래그먼트 로그인 테스트"""
    
    # 계정 정보
    username = "songynjn8"
    password = "syj@767408"
    
    scraper = DenallFragmentLoginScraper()
    
    # 로그인 폼 프래그먼트 확인
    if scraper.get_login_fragment():
        print("\n=== 로그인 폼 프래그먼트 확인 완료 ===")
        
        # 로그인 테스트
        if scraper.login(username, password):
            print("\n=== 로그인 성공! ===")
        else:
            print("\n❌ 로그인 실패")
    
    else:
        print("❌ 로그인 폼 프래그먼트 가져오기 실패")

if __name__ == "__main__":
    test_denall_fragment_login() 