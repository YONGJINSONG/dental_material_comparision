#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰만 테스트
"""

from scraper_working_fix import WorkingDentalScraper

def test_medicommall_only():
    """메디컴몰만 테스트"""
    print("=== 메디컴몰만 테스트 ===")
    
    scraper = WorkingDentalScraper(headless=False)
    
    try:
        material_name = "마스크"
        
        print(f"메디컴몰 검색: {material_name}")
        medicommall_results = scraper.search_material("메디컴몰", material_name)
        print(f"메디컴몰 결과: {len(medicommall_results)}개")
        
        for i, product in enumerate(medicommall_results, 1):
            print(f"  {i}. {product['name']}: {product['price']:,}원 {product.get('note', '')}")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    test_medicommall_only() 