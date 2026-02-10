#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
업데이트된 scraper.py 테스트
"""

from scraper import DentalScraper
import time

def test_updated_scraper():
    """업데이트된 scraper 테스트"""
    
    # 스크래퍼 초기화
    scraper = DentalScraper(headless=True)
    
    try:
        print("=== 업데이트된 스크래퍼 테스트 시작 ===")
        
        # 덴올 로그인 테스트
        print("\n--- 덴올 로그인 테스트 ---")
        denall_login_success = scraper._login_denall("songynjn8", "syj@767408")
        
        if denall_login_success:
            print("✅ 덴올 로그인 성공!")
            
            # 덴올 검색 테스트
            print("\n--- 덴올 검색 테스트 ---")
            test_keywords = ["마스크", "글러브"]
            
            for keyword in test_keywords:
                print(f"\n검색어: {keyword}")
                results = scraper._search_denall(keyword)
                
                if results:
                    print(f"발견된 상품: {len(results)}개")
                    for i, product in enumerate(results[:3], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원")
                else:
                    print("검색 결과 없음")
                
                time.sleep(2)
        else:
            print("❌ 덴올 로그인 실패")
        
        # 다른 사이트들도 간단히 테스트
        print("\n--- 다른 사이트 테스트 ---")
        
        # 메디컴몰 테스트
        print("\n메디컴몰 검색 테스트:")
        medicommall_results = scraper._search_medicommall("마스크")
        print(f"메디컴몰 결과: {len(medicommall_results)}개")
        
        # 이덴트 테스트
        print("\n이덴트 검색 테스트:")
        edent_results = scraper._search_edent("마스크")
        print(f"이덴트 결과: {len(edent_results)}개")
        
        # DV몰 테스트
        print("\nDV몰 검색 테스트:")
        dvmall_results = scraper._search_dvmall("마스크")
        print(f"DV몰 결과: {len(dvmall_results)}개")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
    
    finally:
        # 스크래퍼 종료
        scraper.close()
        print("\n=== 테스트 완료 ===")

if __name__ == "__main__":
    test_updated_scraper() 