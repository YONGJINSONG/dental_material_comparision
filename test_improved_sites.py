#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
개선된 사이트들 테스트 스크립트
"""

import sys
import time
from scraper import DentalScraper

def test_improved_sites():
    """개선된 사이트들 테스트"""
    
    print("=== 개선된 사이트들 테스트 시작 ===")
    
    # 테스트할 재료
    test_material = "마스크"
    
    # 사이트별 테스트
    sites = [
        ("덴올", "denall"),
        ("메디컴몰", "medicommall"),
        ("블루팜코리아", "bluepharm")
    ]
    
    for site_name, site_code in sites:
        print(f"\n{'-'*20} {site_name} 테스트 {'-'*20}")
        
        # 각 사이트마다 새로운 스크래퍼 인스턴스 생성
        scraper = DentalScraper(headless=False)
        
        try:
            if site_code == "denall":
                results = scraper._search_denall(test_material)
            elif site_code == "medicommall":
                results = scraper._search_medicommall(test_material)
            elif site_code == "bluepharm":
                results = scraper._search_bluepharm(test_material)
            else:
                print(f"알 수 없는 사이트: {site_code}")
                continue
            
            print(f"{site_name} 검색 결과: {len(results)}개")
            
            # 결과 출력
            for i, result in enumerate(results, 1):
                if isinstance(result, dict):
                    name = result.get('name', '이름 없음')
                    price = result.get('price', 0)
                    note = result.get('note', '')
                    print(f"  {i}. {name} - {price:,}원 {note}")
                else:
                    print(f"  {i}. 잘못된 결과: {result}")
                
        except Exception as e:
            print(f"{site_name} 테스트 중 오류: {e}")
            
        finally:
            scraper.close()
            time.sleep(2)  # 다음 사이트 테스트 전 대기
    
    print(f"\n{'-'*20} 테스트 완료 {'-'*20}")

if __name__ == "__main__":
    test_improved_sites() 