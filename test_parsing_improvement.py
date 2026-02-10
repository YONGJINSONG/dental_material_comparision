#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰과 덴올 파싱 개선 테스트
"""

import logging
from scraper import DentalScraper

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_medicommall_parsing():
    """메디컴몰 파싱 테스트"""
    print("=" * 50)
    print("메디컴몰 파싱 테스트 시작")
    print("=" * 50)
    
    try:
        scraper = DentalScraper(headless=False)
        if not scraper.driver:
            print("❌ WebDriver 초기화 실패")
            return
        
        # 메디컴몰 검색 테스트
        results = scraper._search_medicommall("마스크")
        
        print(f"\n메디컴몰 검색 결과: {len(results)}개")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['name']} - {result.get('price', 0):,}원")
            if 'note' in result:
                print(f"   노트: {result['note']}")
        
        scraper.close()
        
    except Exception as e:
        print(f"❌ 메디컴몰 테스트 실패: {e}")

def test_denall_parsing():
    """덴올 파싱 테스트"""
    print("\n" + "=" * 50)
    print("덴올 파싱 테스트 시작")
    print("=" * 50)
    
    try:
        scraper = DentalScraper(headless=False)
        if not scraper.driver:
            print("❌ WebDriver 초기화 실패")
            return
        
        # 덴올 검색 테스트
        results = scraper._search_denall("마스크")
        
        print(f"\n덴올 검색 결과: {len(results)}개")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['name']} - {result.get('price', 0):,}원")
            if 'note' in result:
                print(f"   노트: {result['note']}")
        
        scraper.close()
        
    except Exception as e:
        print(f"❌ 덴올 테스트 실패: {e}")

def main():
    """메인 함수"""
    print("메디컴몰과 덴올 파싱 개선 테스트")
    print("각 사이트의 검색 결과 파싱을 테스트합니다.")
    
    # 메디컴몰 테스트
    test_medicommall_parsing()
    
    # 덴올 테스트
    test_denall_parsing()
    
    print("\n" + "=" * 50)
    print("테스트 완료")
    print("=" * 50)

if __name__ == "__main__":
    main() 