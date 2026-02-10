#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 이미지 미리보기 기능 테스트 스크립트
"""

import sys
import time
from scraper import DentalScraper
from scraper_parallel import ParallelDentalScraper

def test_dvmall_image_extraction():
    """DV몰 이미지 URL 추출 테스트"""
    print("=== DV몰 이미지 URL 추출 테스트 ===")
    
    # 메인 스크래퍼 테스트
    print("\n1. 메인 스크래퍼 테스트:")
    scraper = DentalScraper(headless=True)
    try:
        results = scraper._search_dvmall_fast("마스크")
        
        print(f"DV몰 검색 결과: {len(results)}개")
        
        for i, result in enumerate(results[:5]):  # 처음 5개만 확인
            print(f"\n상품 {i+1}:")
            print(f"  상품명: {result.get('name', 'N/A')}")
            print(f"  가격: {result.get('price', 'N/A')}")
            print(f"  이미지 URL: {result.get('image', 'N/A')}")
            print(f"  링크: {result.get('link', 'N/A')}")
            
            if result.get('image'):
                print(f"  ✅ 이미지 URL 추출 성공")
            else:
                print(f"  ❌ 이미지 URL 추출 실패")
        
        scraper.close()
        
    except Exception as e:
        print(f"메인 스크래퍼 테스트 실패: {e}")
        scraper.close()
    
    # 병렬 스크래퍼 테스트
    print("\n2. 병렬 스크래퍼 테스트:")
    parallel_scraper = ParallelDentalScraper(max_workers=1, headless=True)
    try:
        sites = [{'name': 'DV몰', 'url': 'https://www.dvmall.co.kr'}]
        results = parallel_scraper.search_materials_parallel(sites, "마스크")
        
        print(f"DV몰 병렬 검색 결과: {len(results)}개")
        
        for i, result in enumerate(results[:5]):  # 처음 5개만 확인
            print(f"\n상품 {i+1}:")
            print(f"  상품명: {result.get('name', 'N/A')}")
            print(f"  가격: {result.get('price', 'N/A')}")
            print(f"  이미지 URL: {result.get('image', 'N/A')}")
            print(f"  링크: {result.get('link', 'N/A')}")
            
            if result.get('image'):
                print(f"  ✅ 이미지 URL 추출 성공")
            else:
                print(f"  ❌ 이미지 URL 추출 실패")
        
        parallel_scraper.close_all_drivers()
        
    except Exception as e:
        print(f"병렬 스크래퍼 테스트 실패: {e}")
        parallel_scraper.close_all_drivers()

def test_image_load():
    """이미지 로드 테스트"""
    print("\n=== 이미지 로드 테스트 ===")
    
    # 테스트할 이미지 URL들
    test_images = [
        "https://www.dvmall.co.kr/Assets/img/logo.png",
        "https://www.dvmall.co.kr/Assets/img/ico/search-red.png",
        "https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png"
    ]
    
    for i, image_url in enumerate(test_images, 1):
        print(f"\n이미지 {i}: {image_url}")
        try:
            import requests
            from PIL import Image
            from io import BytesIO
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(image_url, timeout=10, headers=headers)
            if response.status_code == 200:
                image = Image.open(BytesIO(response.content))
                print(f"  ✅ 이미지 로드 성공: {image.size}")
            else:
                print(f"  ❌ 이미지 다운로드 실패 (상태 코드: {response.status_code})")
        except Exception as e:
            print(f"  ❌ 이미지 로드 실패: {e}")

if __name__ == "__main__":
    print("DV몰 이미지 미리보기 기능 테스트 시작")
    print("=" * 50)
    
    test_dvmall_image_extraction()
    test_image_load()
    
    print("\n" + "=" * 50)
    print("DV몰 이미지 미리보기 기능 테스트 완료") 