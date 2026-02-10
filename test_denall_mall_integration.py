#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 검색 기능 통합 테스트
"""

from scraper import DentalScraper
import time

def test_denall_mall_integration():
    """덴올 쇼핑몰 검색 기능 통합 테스트"""
    
    print("=== 덴올 쇼핑몰 검색 기능 통합 테스트 ===")
    
    # 스크래퍼 초기화
    scraper = DentalScraper(headless=True)
    
    try:
        # 덴올 쇼핑몰 검색 테스트
        print("\n--- 덴올 쇼핑몰 검색 테스트 ---")
        results = scraper.search_material("덴올 쇼핑몰", "마스크")
        
        print(f"검색 결과: {len(results)}개")
        for i, result in enumerate(results, 1):
            print(f"  {i}. {result['name']} - {result['price']:,}원")
            if 'note' in result:
                print(f"     참고: {result['note']}")
        
        # 병렬 검색 테스트
        print("\n--- 병렬 검색 테스트 (덴올 쇼핑몰 포함) ---")
        all_results = scraper.search_all_sites_parallel("마스크", max_workers=3)
        
        for site, site_results in all_results.items():
            print(f"\n{site}: {len(site_results)}개 결과")
            for i, result in enumerate(site_results[:3], 1):  # 최대 3개만 출력
                print(f"  {i}. {result['name']} - {result['price']:,}원")
                if 'note' in result:
                    print(f"     참고: {result['note']}")
        
        print("\n✅ 덴올 쇼핑몰 검색 기능 통합 테스트 완료")
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    test_denall_mall_integration() 