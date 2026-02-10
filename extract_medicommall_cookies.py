#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 쿠키 추출 스크립트
브라우저에서 로그인 후 쿠키를 추출하는 방법 안내
"""

import json
import os

def show_cookie_extraction_guide():
    """쿠키 추출 가이드"""
    print("=== 메디컴몰 쿠키 추출 가이드 ===")
    print()
    print("1. 브라우저에서 메디컴몰(https://www.medicommall.co.kr)에 접속")
    print("2. 로그인 버튼 클릭")
    print("3. 아이디/비밀번호 입력 후 로그인")
    print("4. 로그인 성공 후 F12 키를 눌러 개발자 도구 열기")
    print("5. Application(또는 Storage) 탭 클릭")
    print("6. 왼쪽에서 Cookies > https://www.medicommall.co.kr 선택")
    print("7. GD5SESSID 쿠키 값을 복사")
    print("8. 아래 입력란에 붙여넣기")
    print()

def extract_cookies():
    """쿠키 추출"""
    print("현재 저장된 쿠키:")
    try:
        if os.path.exists('cookie_settings.json'):
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                if 'medicommall_gd5sessid' in cookies:
                    print(f"GD5SESSID: {cookies['medicommall_gd5sessid'][:20]}...")
                else:
                    print("GD5SESSID 없음")
        else:
            print("cookie_settings.json 파일 없음")
    except Exception as e:
        print(f"쿠키 읽기 오류: {e}")
    
    print()
    print("새로운 GD5SESSID 쿠키 값을 입력하세요:")
    print("(브라우저에서 복사한 전체 쿠키 값)")
    
    new_cookie = input("GD5SESSID: ").strip()
    
    if new_cookie:
        # 기존 쿠키 로드
        try:
            if os.path.exists('cookie_settings.json'):
                with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                    cookies = json.load(f)
            else:
                cookies = {}
        except:
            cookies = {}
        
        # 새 쿠키 업데이트
        cookies['medicommall_gd5sessid'] = new_cookie
        
        # 저장
        with open('cookie_settings.json', 'w', encoding='utf-8') as f:
            json.dump(cookies, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 쿠키 저장 완료: {new_cookie[:20]}...")
        return True
    else:
        print("❌ 쿠키 값이 입력되지 않았습니다.")
        return False

def test_new_cookie():
    """새 쿠키 테스트"""
    print("\n=== 새 쿠키 테스트 ===")
    
    try:
        import requests
        from bs4 import BeautifulSoup
        
        # 쿠키 로드
        with open('cookie_settings.json', 'r', encoding='utf-8') as f:
            cookies = json.load(f)
        
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        })
        
        if cookies.get('medicommall_gd5sessid'):
            session.cookies.set('GD5SESSID', cookies['medicommall_gd5sessid'], domain='.medicommall.co.kr')
        
        # 메인 페이지 접근
        response = session.get("https://www.medicommall.co.kr/", timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 로그인 상태 확인
            logout_btn = soup.find('a', href=lambda x: x and 'logout' in x)
            login_btn = soup.find('a', href=lambda x: x and 'login' in x)
            
            if logout_btn:
                print("✅ 로그인 성공!")
                return True
            elif login_btn:
                print("❌ 여전히 로그인되지 않음")
                return False
            else:
                print("⚠️ 로그인 상태 불명확")
                return None
        else:
            print(f"❌ 페이지 접근 실패: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 테스트 중 오류: {e}")
        return False

def main():
    show_cookie_extraction_guide()
    
    choice = input("쿠키를 추출하시겠습니까? (y/n): ").strip().lower()
    
    if choice == 'y':
        if extract_cookies():
            print("\n쿠키 추출이 완료되었습니다.")
            test_choice = input("새 쿠키를 테스트하시겠습니까? (y/n): ").strip().lower()
            if test_choice == 'y':
                test_new_cookie()
    else:
        print("쿠키 추출을 취소했습니다.")

if __name__ == "__main__":
    main() 