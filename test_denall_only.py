#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올만 테스트
"""

from scraper_working_fix import WorkingDentalScraper

def test_denall_only():
    """덴올만 테스트"""
    print("=== 덴올만 테스트 ===")
    
    scraper = WorkingDentalScraper(headless=False)
    
    try:
        material_name = "마스크"
        
        print(f"덴올 검색: {material_name}")
        denall_results = scraper.search_material("덴올", material_name)
        print(f"덴올 결과: {len(denall_results)}개")
        
        for i, product in enumerate(denall_results, 1):
            print(f"  {i}. {product['name']}: {product['price']:,}원 {product.get('note', '')}")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    test_denall_only() 