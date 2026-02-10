#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
이미지 미리보기 기능 테스트 스크립트
이덴트와 블루팜코리아에서 이미지 URL 추출이 제대로 작동하는지 확인
"""

import sys
import time
from scraper import DentalScraper
from bluepharm_ultra_fast import BluepharmUltraFastScraper

def test_edent_image_extraction():
    """이덴트 이미지 URL 추출 테스트"""
    print("=== 이덴트 이미지 URL 추출 테스트 ===")
    
    scraper = DentalScraper(headless=True)
    try:
        # 간단한 검색어로 테스트
        results = scraper._search_edent_fast("마스크")
        
        print(f"이덴트 검색 결과: {len(results)}개")
        
        for i, result in enumerate(results[:5]):  # 처음 5개만 확인
            print(f"\n상품 {i+1}:")
            print(f"  상품명: {result.get('name', 'N/A')}")
            print(f"  가격: {result.get('price', 'N/A')}")
            print(f"  이미지 URL: {result.get('image', 'N/A')}")
            print(f"  링크: {result.get('link', 'N/A')}")
            
            # 이미지 URL이 있는지 확인
            if result.get('image'):
                print(f"  ✅ 이미지 URL 추출 성공")
            else:
                print(f"  ❌ 이미지 URL 없음")
        
    except Exception as e:
        print(f"이덴트 테스트 실패: {e}")
    finally:
        scraper.close()

def test_bluepharm_image_extraction():
    """블루팜코리아 이미지 URL 추출 테스트"""
    print("\n=== 블루팜코리아 이미지 URL 추출 테스트 ===")
    
    scraper = BluepharmUltraFastScraper()
    try:
        # 간단한 검색어로 테스트
        results = scraper.search_material("마스크")
        
        print(f"블루팜코리아 검색 결과: {len(results)}개")
        
        for i, result in enumerate(results[:5]):  # 처음 5개만 확인
            print(f"\n상품 {i+1}:")
            print(f"  상품명: {result.get('name', 'N/A')}")
            print(f"  가격: {result.get('price', 'N/A')}")
            print(f"  이미지 URL: {result.get('image', 'N/A')}")
            print(f"  노트: {result.get('note', 'N/A')}")
            
            # 이미지 URL이 있는지 확인
            if result.get('image'):
                print(f"  ✅ 이미지 URL 추출 성공")
            else:
                print(f"  ❌ 이미지 URL 없음")
        
    except Exception as e:
        print(f"블루팜코리아 테스트 실패: {e}")
    finally:
        scraper.close()

def test_image_loading():
    """이미지 로드 테스트"""
    print("\n=== 이미지 로드 테스트 ===")
    
    # 테스트 이미지 URL들
    test_images = [
        "https://www.edent.co.kr/data/config/logo.jpg",  # 이덴트 로고
        "https://bluepharmkorea.co.kr/images/common/logo.png",  # 블루팜코리아 로고
        "https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png"  # 구글 로고
    ]
    
    try:
        import requests
        from PIL import Image, ImageTk
        from io import BytesIO
        
        for i, image_url in enumerate(test_images):
            print(f"\n이미지 {i+1}: {image_url}")
            
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Referer': 'https://www.google.com/'
                }
                
                response = requests.get(image_url, timeout=10, headers=headers)
                if response.status_code == 200:
                    # PIL로 이미지 로드
                    image = Image.open(BytesIO(response.content))
                    print(f"  ✅ 이미지 로드 성공: {image.size}")
                else:
                    print(f"  ❌ 이미지 다운로드 실패 (상태 코드: {response.status_code})")
                    
            except Exception as e:
                print(f"  ❌ 이미지 로드 실패: {e}")
    
    except ImportError as e:
        print(f"필요한 라이브러리가 없습니다: {e}")
        print("pip install requests pillow 설치가 필요합니다.")

def main():
    """메인 테스트 함수"""
    print("이미지 미리보기 기능 테스트 시작")
    print("=" * 50)
    
    # 1. 이덴트 이미지 URL 추출 테스트
    test_edent_image_extraction()
    
    # 2. 블루팜코리아 이미지 URL 추출 테스트
    test_bluepharm_image_extraction()
    
    # 3. 이미지 로드 테스트
    test_image_loading()
    
    print("\n" + "=" * 50)
    print("이미지 미리보기 기능 테스트 완료")

if __name__ == "__main__":
    main() 