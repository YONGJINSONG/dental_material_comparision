#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
import logging
from scraper import DentalScraper

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('medicommall_updated_cookie_test.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

def test_medicommall_with_new_cookie():
    """새로운 GD5SESSID 쿠키로 메디컴몰 검색 테스트"""
    scraper = None
    try:
        print("=== 메디컴몰 새로운 쿠키 테스트 시작 ===")
        
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)  # 브라우저 표시
        scraper.setup_driver()
        
        # 새로운 GD5SESSID 쿠키 설정
        new_gd5sessid = "29kmdtr2laf3n0g62dfetm9gdvcinutq05ljc22lb25h928dqhgcqvpmptj3vbasc1mqrbku24cbsl0rpp0jhcdkvr5qu936m0osot2"
        
        print(f"새로운 GD5SESSID 설정: {new_gd5sessid[:20]}...")
        
        # 쿠키 설정
        cookie_success = scraper.set_medicommall_cookie(new_gd5sessid)
        
        if cookie_success:
            print("✅ 메디컴몰 쿠키 설정 성공")
        else:
            print("❌ 메디컴몰 쿠키 설정 실패")
        
        # 테스트 검색어들
        test_materials = ["마스크", "글러브", "치과용"]
        
        for material in test_materials:
            print(f"\n--- {material} 검색 테스트 ---")
            
            # 메디컴몰 검색 실행
            results = scraper.search_material("메디컴몰", material)
            
            if results:
                print(f"✅ {material} 검색 성공: {len(results)}개 결과")
                for i, result in enumerate(results[:5], 1):  # 상위 5개만 출력
                    price_str = f"{result['price']:,}원" if result['price'] > 0 else "가격 없음"
                    note_str = f" ({result.get('note', '')})" if result.get('note') else ""
                    print(f"  {i}. {result['name']} - {price_str}{note_str}")
            else:
                print(f"❌ {material} 검색 실패: 결과 없음")
            
            time.sleep(2)  # 검색 간격
        
        print("\n=== 메디컴몰 새로운 쿠키 테스트 완료 ===")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")
        logging.error(f"테스트 오류: {e}", exc_info=True)
        
    finally:
        if scraper:
            scraper.close()
            print("브라우저 종료됨")

if __name__ == "__main__":
    test_medicommall_with_new_cookie() 