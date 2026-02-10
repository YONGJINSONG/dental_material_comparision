#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
각 사이트별 개별 테스트 스크립트
"""

import sys
import time
from scraper import DentalScraper

def test_individual_sites():
    """각 사이트별 개별 테스트"""
    
    print("=== 각 사이트별 개별 테스트 ===")
    
    # 테스트할 재료
    test_material = "마스크"
    
    # 사이트별 테스트
    sites = [
        ("DV몰", "dvmall"),
        ("이덴트", "edent"), 
        ("메디컴몰", "medicommall"),
        ("블루팜코리아", "bluepharm")
    ]
    
    for site_name, site_code in sites:
        print(f"\n{'-'*20} {site_name} 테스트 {'-'*20}")
        
        # 각 사이트마다 새로운 스크래퍼 인스턴스 생성
        scraper = DentalScraper(headless=False)
        
        try:
            if site_code == "dvmall":
                results = scraper._search_dvmall(test_material)
            elif site_code == "edent":
                results = scraper._search_edent(test_material)
            elif site_code == "medicommall":
                results = scraper._search_medicommall(test_material)
            elif site_code == "bluepharm":
                results = scraper._search_bluepharm(test_material)
            else:
                print(f"알 수 없는 사이트: {site_code}")
                continue
            
            print(f"{site_name} 검색 결과: {len(results)}개")
            
            # 결과 출력 (처음 5개)
            for i, result in enumerate(results[:5], 1):
                if isinstance(result, dict):
                    name = result.get('name', '이름 없음')
                    price = result.get('price', 0)
                    note = result.get('note', '')
                    print(f"  {i}. {name} - {price:,}원 {note}")
                else:
                    print(f"  {i}. 잘못된 결과: {result}")
            
            if len(results) > 5:
                print(f"  ... 외 {len(results) - 5}개 더")
                
        except Exception as e:
            print(f"{site_name} 테스트 중 오류: {e}")
            
        finally:
            scraper.close()
            time.sleep(2)  # 다음 사이트 테스트 전 대기
    
    print(f"\n{'-'*20} 테스트 완료 {'-'*20}")

if __name__ == "__main__":
    test_individual_sites() 