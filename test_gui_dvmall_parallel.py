#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUI 병렬 검색에서 DV몰 테스트 스크립트
"""

from scraper import DentalScraper
import time

def test_gui_dvmall_parallel():
    """GUI 병렬 검색에서 DV몰 테스트"""
    print("=== GUI 병렬 검색 DV몰 테스트 ===")
    
    # GUI에서 사용하는 방식과 동일하게 스크래퍼 생성
    scraper = DentalScraper(headless=True)
    
    try:
        # GUI에서 사용하는 _search_dvmall_fast 메서드 직접 호출
        print("DV몰 _search_dvmall_fast 검색 시작...")
        start_time = time.time()
        results = scraper._search_dvmall_fast('마스크')
        end_time = time.time()
        
        print(f"검색 시간: {end_time - start_time:.2f}초")
        print(f"검색 결과: {len(results)}개")
        
        for i, result in enumerate(results[:5]):
            print(f"\n상품 {i+1}:")
            print(f"  상품명: {result.get('name', 'N/A')}")
            print(f"  가격: {result.get('price', 'N/A')}")
            print(f"  이미지 URL: {result.get('image', 'N/A')}")
            print(f"  링크: {result.get('link', 'N/A')}")
            print(f"  사이트: {result.get('site', 'N/A')}")
        
        scraper.close()
        
    except Exception as e:
        print(f"검색 실패: {e}")
        scraper.close()

if __name__ == "__main__":
    test_gui_dvmall_parallel() 