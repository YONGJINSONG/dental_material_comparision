#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUI DV몰 검색 최종 테스트 스크립트
"""

from dvmall_fast_search import DVMallFastScraper
import time

def test_gui_dvmall_final():
    """GUI에서 사용하는 새로운 DV몰 스크래퍼 테스트"""
    print("=== GUI DV몰 검색 최종 테스트 ===")
    
    # GUI에서 사용하는 새로운 스크래퍼 생성
    scraper = DVMallFastScraper(headless=True)
    
    try:
        # GUI에서 사용하는 search_material 메서드 호출
        print("DV몰 검색 시작...")
        start_time = time.time()
        results = scraper.search_material('마스크')
        end_time = time.time()
        
        print(f"검색 시간: {end_time - start_time:.2f}초")
        print(f"검색 결과: {len(results)}개")
        
        for i, result in enumerate(results[:10]):
            print(f"\n상품 {i+1}:")
            print(f"  상품명: {result.get('name', 'N/A')}")
            print(f"  가격: {result.get('price', 'N/A')}원")
            print(f"  링크: {result.get('link', 'N/A')}")
            print(f"  이미지: {result.get('image', 'N/A')}")
            print(f"  사이트: {result.get('site', 'N/A')}")
        
        if len(results) >= 50:
            print(f"\n✅ 성공! DV몰에서 {len(results)}개의 상품을 찾았습니다.")
            print("GUI에서 DV몰 검색이 정상적으로 작동할 것입니다.")
        else:
            print(f"\n⚠️ 경고: DV몰에서 {len(results)}개의 상품만 찾았습니다.")
            print("예상보다 적은 결과가 나왔습니다.")
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
    finally:
        scraper.close()

if __name__ == "__main__":
    test_gui_dvmall_final() 