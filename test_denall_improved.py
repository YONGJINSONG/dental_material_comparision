#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import time
import json
from scraper import DentalScraper

def test_denall_improved():
    """개선된 덴올 스크래퍼 테스트"""
    print("덴올 개선된 스크래퍼 테스트")
    print("=" * 50)
    
    scraper = None
    try:
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)
        scraper.setup_driver()
        
        # 테스트 키워드
        test_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in test_keywords:
            print(f"\n1. 키워드 '{keyword}' 검색 테스트")
            print("-" * 30)
            
            # 새로운 API 기반 검색 테스트
            start_time = time.time()
            results = scraper.search_denall(keyword)
            end_time = time.time()
            
            print(f"검색 시간: {end_time - start_time:.2f}초")
            print(f"검색 결과: {len(results)}개 상품")
            
            if results:
                print("\n상품 목록:")
                for i, product in enumerate(results[:5], 1):  # 최대 5개만 표시
                    print(f"{i}. {product['name']}")
                    print(f"   가격: {product['price']}")
                    print(f"   URL: {product['url']}")
                    print(f"   이미지: {product['image']}")
                    print()
            else:
                print("검색 결과가 없습니다.")
            
            # 잠시 대기
            time.sleep(2)
        
        print("\n2. 쿠키 로그인 테스트")
        print("-" * 30)
        
        # 쿠키 입력 테스트 (사용자가 입력할 수 있도록)
        jsessionid = input("덴올 JSESSIONID 쿠키 값을 입력하세요 (엔터로 건너뛰기): ").strip()
        
        if jsessionid:
            scraper.set_denall_cookie(jsessionid)
            
            # 로그인 상태 확인
            print("로그인 상태 확인 중...")
            login_status = scraper.check_login_status()
            print(f"로그인 상태: {login_status}")
            
            # 로그인 후 검색 테스트
            print("\n로그인 후 검색 테스트:")
            results = scraper.search_denall("마스크")
            print(f"로그인 후 검색 결과: {len(results)}개 상품")
            
            if results:
                print("\n상품 목록:")
                for i, product in enumerate(results[:3], 1):
                    print(f"{i}. {product['name']}")
                    print(f"   가격: {product['price']}")
                    print()
        
        print("\n3. 대체 검색 방법 테스트")
        print("-" * 30)
        
        # 대체 검색 방법 테스트
        results = scraper._search_denall_fallback("마스크")
        print(f"대체 검색 결과: {len(results)}개 상품")
        
        if results:
            print("\n상품 목록:")
            for i, product in enumerate(results[:3], 1):
                print(f"{i}. {product['name']}")
                print(f"   가격: {product['price']}")
                print(f"   URL: {product['url']}")
                print()
        
        print("\n테스트 완료!")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if scraper:
            scraper.close()

if __name__ == "__main__":
    test_denall_improved() 