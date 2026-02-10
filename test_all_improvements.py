#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
모든 개선사항 통합 테스트
"""

import time
import sys
import os

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraper_improved_interaction import ImprovedInteractionScraper
from edent_structure_analysis import EdentStructureAnalyzer
from medicommall_real_price import MedicommallRealPriceScraper

def test_all_improvements():
    """모든 개선사항 통합 테스트"""
    print("=== 모든 개선사항 통합 테스트 ===")
    print("1. 덴올과 DV몰 상호작용 개선")
    print("2. 이덴트 사이트 구조 재분석")
    print("3. 메디컴몰 실제 가격 표시")
    print()
    
    material_name = "마스크"
    all_results = []
    
    # 1. 덴올과 DV몰 테스트
    print("=== 1. 덴올과 DV몰 상호작용 개선 테스트 ===")
    interaction_scraper = ImprovedInteractionScraper(headless=False)
    try:
        # 덴올 테스트
        print(f"\n덴올 검색: {material_name}")
        denall_results = interaction_scraper.search_denall_improved(material_name)
        print(f"덴올 결과: {len(denall_results)}개")
        for product in denall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        all_results.extend(denall_results)
        
        time.sleep(3)
        
        # DV몰 테스트
        print(f"\nDV몰 검색: {material_name}")
        dvmall_results = interaction_scraper.search_dvmall_improved(material_name)
        print(f"DV몰 결과: {len(dvmall_results)}개")
        for product in dvmall_results[:3]:
            print(f"  - {product['name']}: {product['price']:,}원")
        all_results.extend(dvmall_results)
        
    finally:
        interaction_scraper.close()
    
    time.sleep(5)
    
    # 2. 이덴트 테스트
    print("\n=== 2. 이덴트 사이트 구조 재분석 테스트 ===")
    edent_analyzer = EdentStructureAnalyzer(headless=False)
    try:
        print(f"이덴트 검색: {material_name}")
        edent_results = edent_analyzer.analyze_edent_structure(material_name)
        print(f"이덴트 결과: {len(edent_results)}개")
        for i, product in enumerate(edent_results[:5]):
            print(f"  {i+1}. {product['name']} - {product['price']:,}원 ({product['method']})")
        all_results.extend(edent_results)
        
    finally:
        edent_analyzer.close()
    
    time.sleep(5)
    
    # 3. 메디컴몰 테스트
    print("\n=== 3. 메디컴몰 실제 가격 표시 테스트 ===")
    medicommall_scraper = MedicommallRealPriceScraper(headless=False)
    try:
        print(f"메디컴몰 검색: {material_name}")
        medicommall_results = medicommall_scraper.search_medicommall_real_price(material_name)
        print(f"메디컴몰 결과: {len(medicommall_results)}개")
        for i, product in enumerate(medicommall_results[:5]):
            if product['price'] > 0:
                print(f"  {i+1}. {product['name']} - {product['price']:,}원")
            else:
                print(f"  {i+1}. {product['name']} - {product.get('note', '가격 없음')}")
        all_results.extend(medicommall_results)
        
    finally:
        medicommall_scraper.close()
    
    # 4. 전체 결과 요약
    print("\n=== 전체 결과 요약 ===")
    print(f"총 검색 결과: {len(all_results)}개")
    
    # 사이트별 결과 요약
    site_results = {}
    for result in all_results:
        site = result['site']
        if site not in site_results:
            site_results[site] = {'total': 0, 'with_price': 0, 'no_price': 0}
        
        site_results[site]['total'] += 1
        if result['price'] > 0:
            site_results[site]['with_price'] += 1
        else:
            site_results[site]['no_price'] += 1
    
    for site, stats in site_results.items():
        print(f"{site}: 총 {stats['total']}개 (가격 있음: {stats['with_price']}개, 가격 없음: {stats['no_price']}개)")
    
    # 가격이 있는 상품만 필터링
    priced_results = [r for r in all_results if r['price'] > 0]
    print(f"\n가격이 있는 상품: {len(priced_results)}개")
    
    # 가격순 정렬
    priced_results.sort(key=lambda x: x['price'])
    print("\n=== 가격순 정렬 (상위 10개) ===")
    for i, product in enumerate(priced_results[:10]):
        print(f"{i+1}. {product['name']} - {product['price']:,}원 ({product['site']})")
    
    return all_results

def test_individual_sites():
    """개별 사이트 테스트"""
    print("=== 개별 사이트 테스트 ===")
    
    material_name = input("검색할 재료명을 입력하세요 (기본값: 마스크): ").strip() or "마스크"
    
    while True:
        print("\n테스트할 사이트를 선택하세요:")
        print("1. 덴올")
        print("2. DV몰")
        print("3. 이덴트")
        print("4. 메디컴몰")
        print("5. 모든 사이트")
        print("0. 종료")
        
        choice = input("선택 (0-5): ").strip()
        
        if choice == "0":
            break
        elif choice == "1":
            test_denall_only(material_name)
        elif choice == "2":
            test_dvmall_only(material_name)
        elif choice == "3":
            test_edent_only(material_name)
        elif choice == "4":
            test_medicommall_only(material_name)
        elif choice == "5":
            test_all_improvements()
        else:
            print("잘못된 선택입니다.")

def test_denall_only(material_name):
    """덴올만 테스트"""
    print(f"\n=== 덴올 테스트: {material_name} ===")
    scraper = ImprovedInteractionScraper(headless=False)
    try:
        results = scraper.search_denall_improved(material_name)
        print(f"덴올 결과: {len(results)}개")
        for product in results:
            print(f"  - {product['name']}: {product['price']:,}원")
    finally:
        scraper.close()

def test_dvmall_only(material_name):
    """DV몰만 테스트"""
    print(f"\n=== DV몰 테스트: {material_name} ===")
    scraper = ImprovedInteractionScraper(headless=False)
    try:
        results = scraper.search_dvmall_improved(material_name)
        print(f"DV몰 결과: {len(results)}개")
        for product in results:
            print(f"  - {product['name']}: {product['price']:,}원")
    finally:
        scraper.close()

def test_edent_only(material_name):
    """이덴트만 테스트"""
    print(f"\n=== 이덴트 테스트: {material_name} ===")
    analyzer = EdentStructureAnalyzer(headless=False)
    try:
        results = analyzer.analyze_edent_structure(material_name)
        print(f"이덴트 결과: {len(results)}개")
        for i, product in enumerate(results):
            print(f"  {i+1}. {product['name']} - {product['price']:,}원 ({product['method']})")
    finally:
        analyzer.close()

def test_medicommall_only(material_name):
    """메디컴몰만 테스트"""
    print(f"\n=== 메디컴몰 테스트: {material_name} ===")
    scraper = MedicommallRealPriceScraper(headless=False)
    try:
        results = scraper.search_medicommall_real_price(material_name)
        print(f"메디컴몰 결과: {len(results)}개")
        for i, product in enumerate(results):
            if product['price'] > 0:
                print(f"  {i+1}. {product['name']} - {product['price']:,}원")
            else:
                print(f"  {i+1}. {product['name']} - {product.get('note', '가격 없음')}")
    finally:
        scraper.close()

if __name__ == "__main__":
    print("치과 재료 가격 비교 - 개선된 스크래퍼 테스트")
    print("=" * 50)
    
    while True:
        print("\n테스트 모드를 선택하세요:")
        print("1. 모든 개선사항 통합 테스트")
        print("2. 개별 사이트 테스트")
        print("0. 종료")
        
        mode = input("선택 (0-2): ").strip()
        
        if mode == "0":
            print("테스트를 종료합니다.")
            break
        elif mode == "1":
            test_all_improvements()
        elif mode == "2":
            test_individual_sites()
        else:
            print("잘못된 선택입니다.") 