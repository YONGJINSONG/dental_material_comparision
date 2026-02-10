#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
최적화된 스크래퍼 테스트 스크립트
"""

import asyncio
import time
from scraper_optimized import OptimizedDentalScraper
from scraper import DentalScraper

def test_optimized_scraper():
    """최적화된 스크래퍼 테스트"""
    print("=== 최적화된 스크래퍼 테스트 ===")
    
    # 비동기 스크래퍼 테스트
    async def test_async():
        scraper = OptimizedDentalScraper(headless=True, max_workers=10)
        try:
            material_name = "마스크"
            print(f"\n1. 비동기 검색 테스트: {material_name}")
            
            start_time = time.time()
            results = await scraper.search_all_sites_async(material_name)
            end_time = time.time()
            
            print(f"비동기 검색 완료: {end_time - start_time:.2f}초")
            
            for site_name, products in results.items():
                print(f"\n{site_name}: {len(products)}개 상품")
                for product in products[:3]:  # 상위 3개만 출력
                    print(f"  - {product['name']}: {product['price']:,}원")
            
        finally:
            await scraper.close()
    
    # 동기 스크래퍼 테스트
    def test_sync():
        scraper = OptimizedDentalScraper(headless=True, max_workers=10)
        try:
            material_name = "마스크"
            print(f"\n2. 동기 검색 테스트: {material_name}")
            
            start_time = time.time()
            results = scraper.search_all_sites_sync(material_name)
            end_time = time.time()
            
            print(f"동기 검색 완료: {end_time - start_time:.2f}초")
            
            for site_name, products in results.items():
                print(f"\n{site_name}: {len(products)}개 상품")
                for product in products[:3]:  # 상위 3개만 출력
                    print(f"  - {product['name']}: {product['price']:,}원")
            
        finally:
            scraper.close()
    
    # 기존 스크래퍼와 성능 비교
    def test_original_scraper():
        scraper = DentalScraper(headless=True)
        try:
            material_name = "마스크"
            print(f"\n3. 기존 스크래퍼 테스트: {material_name}")
            
            start_time = time.time()
            results = scraper.search_all_sites_parallel(material_name, max_workers=5)
            end_time = time.time()
            
            print(f"기존 스크래퍼 완료: {end_time - start_time:.2f}초")
            
            for site_name, products in results.items():
                print(f"\n{site_name}: {len(products)}개 상품")
                for product in products[:3]:  # 상위 3개만 출력
                    print(f"  - {product['name']}: {product['price']:,}원")
            
        finally:
            scraper.close()
    
    # 테스트 실행
    try:
        # 비동기 테스트
        asyncio.run(test_async())
        
        # 동기 테스트
        test_sync()
        
        # 기존 스크래퍼 테스트
        test_original_scraper()
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")

def test_individual_sites():
    """개별 사이트 테스트"""
    print("\n=== 개별 사이트 테스트 ===")
    
    scraper = DentalScraper(headless=True)
    try:
        material_name = "마스크"
        
        # 이덴트 테스트
        print(f"\n1. 이덴트 테스트: {material_name}")
        start_time = time.time()
        edent_results = scraper.search_material("이덴트", material_name)
        end_time = time.time()
        print(f"이덴트 검색 완료: {end_time - start_time:.2f}초 - {len(edent_results)}개 결과")
        for product in edent_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
        # 메디컴몰 테스트
        print(f"\n2. 메디컴몰 테스트: {material_name}")
        start_time = time.time()
        medicommall_results = scraper.search_material("메디컴몰", material_name)
        end_time = time.time()
        print(f"메디컴몰 검색 완료: {end_time - start_time:.2f}초 - {len(medicommall_results)}개 결과")
        for product in medicommall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
        # DV몰 테스트
        print(f"\n3. DV몰 테스트: {material_name}")
        start_time = time.time()
        dvmall_results = scraper.search_material("DV몰", material_name)
        end_time = time.time()
        print(f"DV몰 검색 완료: {end_time - start_time:.2f}초 - {len(dvmall_results)}개 결과")
        for product in dvmall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    # 개별 사이트 테스트 먼저 실행
    test_individual_sites()
    
    # 최적화된 스크래퍼 테스트
    test_optimized_scraper() 