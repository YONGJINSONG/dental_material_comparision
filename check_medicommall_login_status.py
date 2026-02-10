#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 로그인 상태 및 가격 표시 확인 스크립트
"""

import requests
from bs4 import BeautifulSoup
import json
import os
import time
from urllib.parse import quote

class MedicommallLoginChecker:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 쿠키 로드
        self.cookies = self._load_cookies()
        if self.cookies.get('medicommall_gd5sessid'):
            self.session.cookies.set('GD5SESSID', self.cookies['medicommall_gd5sessid'], domain='.medicommall.co.kr')
            print(f"메디컴몰 쿠키 로드됨: {self.cookies['medicommall_gd5sessid'][:20]}...")
    
    def _load_cookies(self):
        """쿠키 설정 로드"""
        try:
            if os.path.exists('cookie_settings.json'):
                with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"쿠키 로드 실패: {e}")
        return {}
    
    def check_login_status(self):
        """로그인 상태 확인"""
        print("=== 메디컴몰 로그인 상태 확인 ===")
        
        try:
            # 1. 메인 페이지 접근
            print("1. 메인 페이지 접근 중...")
            main_response = self.session.get("https://www.medicommall.co.kr/", timeout=10)
            print(f"   상태 코드: {main_response.status_code}")
            
            if main_response.status_code == 200:
                soup = BeautifulSoup(main_response.text, 'html.parser')
                
                # 로그인 상태 확인
                login_elements = soup.select('.login, .logout, .member, .user, [class*="login"], [class*="logout"], [class*="member"], [class*="user"]')
                print(f"   로그인 관련 요소 수: {len(login_elements)}")
                
                # 로그인/로그아웃 버튼 확인
                login_btn = soup.find('a', href=lambda x: x and 'login' in x)
                logout_btn = soup.find('a', href=lambda x: x and 'logout' in x)
                
                if logout_btn:
                    print("   ✅ 로그인된 상태 (로그아웃 버튼 발견)")
                    return True
                elif login_btn:
                    print("   ❌ 로그인되지 않은 상태 (로그인 버튼 발견)")
                    return False
                else:
                    print("   ⚠️ 로그인 상태 불명확")
                    return None
            
        except Exception as e:
            print(f"   오류: {e}")
            return None
    
    def check_price_display(self, material_name="마스크"):
        """가격 표시 확인"""
        print(f"\n=== '{material_name}' 검색 결과 가격 확인 ===")
        
        try:
            # 검색 URL
            search_url = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={quote(material_name)}"
            print(f"검색 URL: {search_url}")
            
            response = self.session.get(search_url, timeout=10)
            print(f"상태 코드: {response.status_code}")
            
            if response.status_code == 200:
                # HTML 저장 (디버깅용)
                with open(f'medicommall_price_check_{int(time.time())}.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print("HTML 파일 저장됨")
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 상품 목록 찾기
                products = soup.select('li[style*="width:25%"]')
                print(f"상품 수: {len(products)}")
                
                if products:
                    print("\n=== 상품별 가격 정보 ===")
                    for i, product in enumerate(products[:5]):  # 상위 5개만 확인
                        print(f"\n--- 상품 {i+1} ---")
                        
                        # 상품명
                        name_elem = product.select_one('.txt strong')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            print(f"상품명: {name}")
                        
                        # 가격 정보
                        price_elem = product.select_one('.price .cost')
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            print(f"가격 텍스트: '{price_text}'")
                            
                            # 가격이 숫자인지 확인
                            import re
                            price_match = re.search(r'[\d,]+', price_text)
                            if price_match:
                                print(f"숫자 추출: {price_match.group()}")
                            else:
                                print("숫자 없음")
                        else:
                            print("가격 요소 없음")
                        
                        # 전체 가격 div 확인
                        price_div = product.select_one('.price')
                        if price_div:
                            print(f"전체 가격 div 내용: '{price_div.get_text(strip=True)}'")
                
                # 추가 가격 정보 찾기
                print("\n=== 추가 가격 정보 검색 ===")
                all_price_elements = soup.select('[class*="price"], [class*="cost"], [class*="amount"]')
                print(f"가격 관련 요소 수: {len(all_price_elements)}")
                
                for i, elem in enumerate(all_price_elements[:10]):  # 상위 10개만
                    text = elem.get_text(strip=True)
                    if text and len(text) > 0:
                        print(f"가격 요소 {i+1}: '{text}'")
            
        except Exception as e:
            print(f"가격 확인 중 오류: {e}")
    
    def check_member_info(self):
        """회원 정보 확인"""
        print("\n=== 회원 정보 확인 ===")
        
        try:
            # 마이페이지 접근
            mypage_url = "https://www.medicommall.co.kr/mypage/"
            response = self.session.get(mypage_url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 회원 정보 찾기
                member_info = soup.select('.member-info, .user-info, [class*="member"], [class*="user"]')
                print(f"회원 정보 요소 수: {len(member_info)}")
                
                if member_info:
                    for elem in member_info[:3]:
                        print(f"회원 정보: {elem.get_text(strip=True)[:100]}...")
                else:
                    print("회원 정보 요소를 찾을 수 없음")
                    
                    # 로그인 페이지로 리다이렉트되는지 확인
                    if "login" in response.url.lower():
                        print("⚠️ 로그인 페이지로 리다이렉트됨 (로그인 필요)")
                    else:
                        print("마이페이지 접근 가능")
            
        except Exception as e:
            print(f"회원 정보 확인 중 오류: {e}")

def main():
    checker = MedicommallLoginChecker()
    
    # 1. 로그인 상태 확인
    login_status = checker.check_login_status()
    
    # 2. 가격 표시 확인
    checker.check_price_display("마스크")
    
    # 3. 회원 정보 확인
    checker.check_member_info()
    
    print("\n=== 권장 사항 ===")
    if login_status is False:
        print("1. 메디컴몰에 로그인하세요")
        print("2. 로그인 후 쿠키를 새로 추출하세요")
        print("3. 구매 권한이 있는 계정인지 확인하세요")
    elif login_status is True:
        print("1. 로그인은 되어 있지만 가격이 보이지 않음")
        print("2. 계정의 구매 권한을 확인하세요")
        print("3. 회원 등급이나 승인 상태를 확인하세요")
    else:
        print("1. 로그인 상태를 수동으로 확인하세요")
        print("2. 브라우저에서 직접 접속하여 확인하세요")

if __name__ == "__main__":
    main() 