#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
from scraper import DentalScraper

def test_optimized_speed():
    print("=== 최적화된 치과재료 검색 속도 테스트 ===")
    
    # 검색할 재료들
    materials = ["마스크", "글러브"]
    
    for material in materials:
        print(f"\n--- {material} 검색 시작 ---")
        start_time = time.time()
        
        scraper = DentalScraper(headless=True)
        try:
            # 고속 병렬 검색 사용
            results = scraper.search_all_sites_parallel(material, max_workers=3)
            
            end_time = time.time()
            total_time = end_time - start_time
            
            print(f"검색 완료: {total_time:.2f}초 소요")
            print(f"결과 요약:")
            
            for site, site_results in results.items():
                print(f"  {site}: {len(site_results)}개 상품")
                if site_results:
                    # 상위 3개 상품 출력
                    for i, item in enumerate(site_results[:3]):
                        print(f"    {i+1}. {item['name'][:50]}... - {item['price']:,}원")
                    if len(site_results) > 3:
                        print(f"    ... 외 {len(site_results)-3}개")
                print()
                
        except Exception as e:
            print(f"검색 중 오류 발생: {e}")
        finally:
            scraper.close()
    
    print("=== 테스트 완료 ===")

if __name__ == "__main__":
    test_optimized_speed() 