#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
간단한 스크래퍼 테스트
"""

import time
from scraper import DentalScraper

def test_edent():
    """이덴트 테스트"""
    print("=== 이덴트 테스트 ===")
    scraper = DentalScraper(headless=True)
    try:
        results = scraper.search_material("이덴트", "마스크")
        print(f"이덴트 결과: {len(results)}개")
        for product in results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
    finally:
        scraper.close()

def test_medicommall():
    """메디컴몰 테스트"""
    print("\n=== 메디컴몰 테스트 ===")
    scraper = DentalScraper(headless=True)
    try:
        results = scraper.search_material("메디컴몰", "마스크")
        print(f"메디컴몰 결과: {len(results)}개")
        for product in results[:3]:
            note = product.get('note', '')
            print(f"  - {product['name']}: {product['price']:,}원 {note}")
    finally:
        scraper.close()

if __name__ == "__main__":
    test_edent()
    test_medicommall() 