#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
import time
from scraper import DentalScraper

def test_webdriver_initialization():
    """WebDriver 초기화 테스트"""
    print("=== WebDriver 초기화 테스트 ===")
    
    # 로깅 레벨 설정
    logging.basicConfig(level=logging.WARNING)
    
    try:
        scraper = DentalScraper(headless=True)
        if scraper.driver:
            print("✅ WebDriver 초기화 성공")
            scraper.close()
            return True
        else:
            print("❌ WebDriver 초기화 실패")
            return False
    except Exception as e:
        print(f"❌ WebDriver 초기화 오류: {e}")
        return False

def test_bluepharm_access():
    """블루팜코리아 접근 테스트"""
    print("\n=== 블루팜코리아 접근 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=True)
        if not scraper.driver:
            print("❌ WebDriver 초기화 실패")
            return False
        
        # 블루팜코리아 메인 페이지 접근
        print("블루팜코리아 메인 페이지 접근 시도...")
        scraper.driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(5)
        
        current_url = scraper.driver.current_url
        page_title = scraper.driver.title
        
        print(f"현재 URL: {current_url}")
        print(f"페이지 제목: {page_title}")
        
        if "bluepharm" in current_url.lower():
            print("✅ 블루팜코리아 접근 성공")
            scraper.close()
            return True
        else:
            print("❌ 블루팜코리아 접근 실패")
            scraper.close()
            return False
            
    except Exception as e:
        print(f"❌ 블루팜코리아 접근 오류: {e}")
        if 'scraper' in locals():
            scraper.close()
        return False

def test_medicommall_search():
    """메디컴몰 검색 테스트"""
    print("\n=== 메디컴몰 검색 테스트 ===")
    
    try:
        scraper = DentalScraper(headless=True)
        if not scraper.driver:
            print("❌ WebDriver 초기화 실패")
            return False
        
        # 메디컴몰 검색 테스트
        results = scraper._search_medicommall_fast("마스크")
        
        print(f"검색 결과 수: {len(results)}")
        for i, result in enumerate(results[:3]):  # 처음 3개만 출력
            print(f"결과 {i+1}: {result}")
        
        # 사이트명 확인
        site_names = [result.get('site', '알 수 없음') for result in results]
        if all(site == '메디컴몰' for site in site_names):
            print("✅ 메디컴몰 사이트명 정상")
        else:
            print(f"❌ 메디컴몰 사이트명 오류: {site_names}")
        
        scraper.close()
        return True
        
    except Exception as e:
        print(f"❌ 메디컴몰 검색 오류: {e}")
        if 'scraper' in locals():
            scraper.close()
        return False

def main():
    """메인 테스트 함수"""
    print("치과재료 스크래퍼 수정사항 테스트")
    print("=" * 50)
    
    # 테스트 실행
    tests = [
        test_webdriver_initialization,
        test_bluepharm_access,
        test_medicommall_search
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"테스트 실행 오류: {e}")
            results.append(False)
    
    # 결과 요약
    print("\n" + "=" * 50)
    print("테스트 결과 요약:")
    print(f"WebDriver 초기화: {'✅ 성공' if results[0] else '❌ 실패'}")
    print(f"블루팜코리아 접근: {'✅ 성공' if results[1] else '❌ 실패'}")
    print(f"메디컴몰 검색: {'✅ 성공' if results[2] else '❌ 실패'}")
    
    success_count = sum(results)
    total_count = len(results)
    print(f"\n전체 성공률: {success_count}/{total_count} ({success_count/total_count*100:.1f}%)")

if __name__ == "__main__":
    main() 