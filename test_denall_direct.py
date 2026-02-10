#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 직접 접속 테스트
"""

import requests
from bs4 import BeautifulSoup
import time
import socket

def test_denall_connection():
    """덴올 연결 테스트"""
    
    print("=== 덴올 연결 테스트 ===")
    
    # DNS 해결 테스트
    try:
        ip = socket.gethostbyname('www.denall.co.kr')
        print(f"DNS 해결 성공: {ip}")
    except Exception as e:
        print(f"DNS 해결 실패: {e}")
        return False
    
    # HTTP 연결 테스트
    try:
        response = requests.get('https://www.denall.co.kr', timeout=10)
        print(f"HTTP 연결 성공: {response.status_code}")
        return True
    except Exception as e:
        print(f"HTTP 연결 실패: {e}")
        return False

def test_denall_alternative_urls():
    """대체 URL 테스트"""
    
    urls = [
        'https://denall.co.kr',
        'http://www.denall.co.kr',
        'http://denall.co.kr',
        'https://denall.com',
        'https://www.denall.com'
    ]
    
    print("\n=== 대체 URL 테스트 ===")
    
    for url in urls:
        try:
            print(f"테스트 중: {url}")
            response = requests.get(url, timeout=5, allow_redirects=True)
            print(f"  성공: {response.status_code} -> {response.url}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                title = soup.find('title')
                if title:
                    print(f"  제목: {title.get_text()}")
                
                # 로그인 폼 찾기
                login_form = soup.find('form', {'action': lambda x: x and 'login' in x.lower()})
                if login_form:
                    print(f"  로그인 폼 발견: {login_form.get('action')}")
                
                return url
                
        except Exception as e:
            print(f"  실패: {e}")
    
    return None

def test_denall_with_session():
    """세션을 사용한 덴올 테스트"""
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    })
    
    # 작동하는 URL 찾기
    working_url = test_denall_alternative_urls()
    if not working_url:
        print("❌ 작동하는 URL을 찾을 수 없습니다")
        return
    
    print(f"\n=== 세션 테스트: {working_url} ===")
    
    try:
        # 메인 페이지 접속
        response = session.get(working_url, timeout=10)
        print(f"메인 페이지: {response.status_code}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 페이지 정보 출력
            title = soup.find('title')
            if title:
                print(f"페이지 제목: {title.get_text()}")
            
            # 로그인 관련 요소 찾기
            login_elements = soup.find_all(['form', 'input'], {'name': lambda x: x and 'login' in x.lower()})
            print(f"로그인 관련 요소: {len(login_elements)}개")
            
            # 로그인 폼 찾기
            login_forms = soup.find_all('form')
            for form in login_forms:
                action = form.get('action', '')
                if 'login' in action.lower():
                    print(f"로그인 폼 발견: {action}")
                    
                    # 폼 필드 확인
                    inputs = form.find_all('input')
                    for inp in inputs:
                        name = inp.get('name', '')
                        type_attr = inp.get('type', '')
                        print(f"  입력 필드: {name} ({type_attr})")
            
            # HTML 저장
            with open('덴올_main_page.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("메인 페이지 HTML 저장: 덴올_main_page.html")
            
    except Exception as e:
        print(f"세션 테스트 오류: {e}")

if __name__ == "__main__":
    # 연결 테스트
    if test_denall_connection():
        test_denall_with_session()
    else:
        test_denall_alternative_urls()
        test_denall_with_session() 