#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 이미지 추출 디버그 스크립트
"""

from scraper import DentalScraper
from bs4 import BeautifulSoup

def debug_dvmall_images():
    """DV몰 이미지 추출 디버그"""
    print("=== DV몰 이미지 추출 디버그 ===")
    
    scraper = DentalScraper(headless=True)
    try:
        # 검색 실행
        results = scraper._search_dvmall_fast("마스크")
        
        print(f"검색 결과: {len(results)}개")
        
        # HTML 파일에서 이미지 정보 확인
        with open("dvmall_search_debug.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 이미지 개수 확인
        all_images = soup.select('img[src*="m_product_img/"]')
        print(f"전체 상품 이미지 개수: {len(all_images)}")
        
        # 상품명 개수 확인
        name_elements = soup.select('.Search-pc__desc--3AaN5')
        print(f"상품명 요소 개수: {len(name_elements)}")
        
        # 메인 스크래퍼의 이미지 URL 추출 로직 시뮬레이션
        print("\n메인 스크래퍼 이미지 URL 추출 로직 시뮬레이션:")
        for i in range(min(5, len(name_elements))):
            print(f"\n상품 {i+1}:")
            
            # 상품명
            name = name_elements[i].get_text(strip=True)
            print(f"  상품명: {name}")
            
            # 이미지 URL 추출 (메인 스크래퍼 로직)
            image = ""
            if i < len(all_images):
                img_elem = all_images[i]
                if img_elem and 'src' in img_elem.attrs:
                    image = img_elem['src']
                    if image and not image.startswith('http'):
                        image = f"https://www.dvmall.co.kr{image}"
            
            print(f"  이미지 URL: {image}")
            
            if image:
                print(f"  ✅ 이미지 URL 추출 성공")
            else:
                print(f"  ❌ 이미지 URL 추출 실패")
        
        # 처음 5개 이미지 URL 출력
        print("\n처음 5개 이미지 URL:")
        for i, img in enumerate(all_images[:5]):
            print(f"  {i+1}: {img.get('src', 'N/A')}")
        
        # 결과에서 이미지 URL 확인
        print("\n검색 결과에서 이미지 URL:")
        for i, result in enumerate(results[:5]):
            print(f"  {i+1}: {result.get('image', 'N/A')}")
        
        scraper.close()
        
    except Exception as e:
        print(f"디버그 실패: {e}")
        scraper.close()

if __name__ == "__main__":
    debug_dvmall_images() 