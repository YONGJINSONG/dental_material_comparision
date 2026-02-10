#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
개선된 스크래퍼 테스트 스크립트
"""

import sys
import time
from scraper import DentalScraper

def test_improved_scrapers():
    """개선된 스크래퍼 테스트"""
    
    print("=== 개선된 스크래퍼 테스트 시작 ===")
    
    # 스크래퍼 초기화
    scraper = DentalScraper(headless=False)  # 헤드리스 모드 끄기
    
    try:
        # 테스트할 재료
        test_material = "마스크"
        
        print(f"\n1. DV몰 검색 테스트: {test_material}")
        print("-" * 50)
        
        # DV몰 검색 테스트
        dvmall_results = scraper._search_dvmall(test_material)
        print(f"DV몰 검색 결과: {len(dvmall_results)}개")
        for i, result in enumerate(dvmall_results[:5], 1):
            print(f"  {i}. {result['name']} - {result['price']:,}원 ({result['site']})")
        
        print(f"\n2. 덴올 검색 테스트: {test_material}")
        print("-" * 50)
        
        # 덴올 검색 테스트 (로그인 필요)
        denall_results = scraper._search_denall(test_material)
        print(f"덴올 검색 결과: {len(denall_results)}개")
        for i, result in enumerate(denall_results[:5], 1):
            print(f"  {i}. {result['name']} - {result['price']:,}원 ({result['site']})")
        
        print(f"\n3. 메디컴몰 검색 테스트: {test_material}")
        print("-" * 50)
        
        # 메디컴몰 검색 테스트
        medicommall_results = scraper._search_medicommall(test_material)
        print(f"메디컴몰 검색 결과: {len(medicommall_results)}개")
        for i, result in enumerate(medicommall_results[:5], 1):
            print(f"  {i}. {result['name']} - {result['price']:,}원 ({result['site']})")
            if 'note' in result:
                print(f"     참고: {result['note']}")
        
        print(f"\n4. 전체 사이트 병렬 검색 테스트: {test_material}")
        print("-" * 50)
        
        # 전체 사이트 병렬 검색 테스트
        all_results = scraper.search_all_sites_parallel(test_material)
        print(f"전체 검색 결과: {len(all_results)}개")
        
        # 사이트별 결과 요약
        site_summary = {}
        for result in all_results:
            if isinstance(result, dict) and 'site' in result:
                site = result['site']
                if site not in site_summary:
                    site_summary[site] = {'count': 0, 'with_price': 0}
                site_summary[site]['count'] += 1
                if result.get('price', 0) > 0:
                    site_summary[site]['with_price'] += 1
        
        for site, summary in site_summary.items():
            print(f"  {site}: {summary['count']}개 (가격 있음: {summary['with_price']}개)")
        
        # 상세 결과 출력
        print(f"\n상세 결과 (처음 10개):")
        for i, result in enumerate(all_results[:10], 1):
            if isinstance(result, dict):
                name = result.get('name', '이름 없음')
                price = result.get('price', 0)
                site = result.get('site', '사이트 없음')
                note = result.get('note', '')
                print(f"  {i}. {name} - {price:,}원 ({site}) {note}")
            else:
                print(f"  {i}. 잘못된 결과 형식: {result}")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        
    finally:
        # 브라우저 종료
        scraper.close()
        print("\n=== 테스트 완료 ===")

if __name__ == "__main__":
    test_improved_scrapers() 