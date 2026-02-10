#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 응답 디버그 스크립트
"""

import requests
import json
from urllib.parse import quote

def debug_bluepharm_response():
    """블루팜코리아 응답 디버그"""
    
    # 쿠키 로드
    try:
        with open('cookie_settings.json', 'r', encoding='utf-8') as f:
            cookies = json.load(f)
        print("쿠키 로드됨:", cookies)
    except:
        cookies = {}
        print("쿠키 로드 실패")
    
    # 세션 생성
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    })
    
    # 쿠키 설정
    if cookies.get('bluepharm_phpsessid'):
        session.cookies.set('PHPSESSID', cookies['bluepharm_phpsessid'], domain='bluepharmkorea.co.kr')
        print("PHPSESSID 쿠키 설정됨")
    
    # 메인 페이지 접근
    print("\n=== 메인 페이지 접근 ===")
    try:
        main_response = session.get("https://bluepharmkorea.co.kr/", timeout=10)
        print(f"메인 페이지 상태: {main_response.status_code}")
        print(f"메인 페이지 쿠키: {dict(session.cookies)}")
        
        # 메인 페이지 내용 확인
        if "로그인" in main_response.text:
            print("메인 페이지에 '로그인' 텍스트 발견")
        if "로그아웃" in main_response.text:
            print("메인 페이지에 '로그아웃' 텍스트 발견")
            
    except Exception as e:
        print(f"메인 페이지 접근 실패: {e}")
    
    # 검색 페이지 접근
    print("\n=== 검색 페이지 접근 ===")
    search_url = f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={quote('마스크')}"
    
    try:
        search_response = session.get(search_url, timeout=10)
        print(f"검색 페이지 상태: {search_response.status_code}")
        print(f"검색 페이지 쿠키: {dict(session.cookies)}")
        
        # 검색 결과 내용 확인
        search_text = search_response.text.lower()
        
        print(f"\n=== 검색 결과 분석 ===")
        print(f"페이지 길이: {len(search_response.text)}")
        
        if "로그인이 필요한 서비스" in search_text:
            print("'로그인이 필요한 서비스' 발견")
        if "로그인" in search_text and "필요" in search_text:
            print("'로그인' + '필요' 조합 발견")
        if "상품" in search_text:
            print("'상품' 텍스트 발견")
        if "item" in search_text:
            print("'item' 텍스트 발견")
        if "product" in search_text:
            print("'product' 텍스트 발견")
        
        # HTML 저장
        with open("bluepharm_debug_response.html", "w", encoding="utf-8") as f:
            f.write(search_response.text)
        print("검색 결과 HTML 저장: bluepharm_debug_response.html")
        
    except Exception as e:
        print(f"검색 페이지 접근 실패: {e}")

if __name__ == "__main__":
    debug_bluepharm_response() 