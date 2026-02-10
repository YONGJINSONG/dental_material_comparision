#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 상품 검색 개선사항 테스트 스크립트
- 상품 수 제한 해제
- 더 많은 선택자 지원
- 모든 상품 파싱
"""

import logging
import time
from scraper import DentalScraper

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_dvmall_improvements.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def test_dvmall_improvements():
    """DV몰 개선사항 테스트"""
    print("\n" + "="*50)
    print("DV몰 상품 검색 개선사항 테스트")
    print("="*50)
    
    scraper = DentalScraper(headless=False)  # 브라우저 표시로 테스트
    
    try:
        # 테스트할 검색어들
        test_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in test_keywords:
            print(f"\n--- {keyword} 검색 테스트 ---")
            
            # DV몰 고속 검색 테스트
            start_time = time.time()
            results = scraper._search_dvmall_fast(keyword)
            end_time = time.time()
            
            print(f"검색 완료 시간: {end_time - start_time:.2f}초")
            print(f"검색 결과 수: {len(results)}개")
            
            # 결과 분류
            with_price = [r for r in results if r['price'] > 0]
            without_price = [r for r in results if r['price'] == 0]
            
            print(f"가격 있는 상품: {len(with_price)}개")
            print(f"가격 없는 상품: {len(without_price)}개")
            
            # 상위 10개 결과 표시
            print("\n상위 10개 결과:")
            for i, result in enumerate(results[:10], 1):
                if result['price'] > 0:
                    print(f"{i}. {result['name']} - {result['price']:,}원")
                else:
                    print(f"{i}. {result['name']} - 가격 정보 없음 ({result.get('note', '')})")
            
            # 잠시 대기
            input(f"\n{keyword} 검색 완료. 다음 검색어로 계속하려면 Enter를 누르세요...")
            
    except Exception as e:
        print(f"DV몰 테스트 실패: {e}")
    finally:
        scraper.close()

def test_dvmall_comparison():
    """DV몰 개선 전후 비교 테스트"""
    print("\n" + "="*50)
    print("DV몰 개선 전후 비교 테스트")
    print("="*50)
    
    scraper = DentalScraper(headless=False)
    
    try:
        keyword = "마스크"
        print(f"\n검색어: {keyword}")
        
        # 고속 검색 (개선된 버전)
        print("\n1. 고속 검색 (개선된 버전)")
        start_time = time.time()
        fast_results = scraper._search_dvmall_fast(keyword)
        fast_time = time.time() - start_time
        
        print(f"고속 검색 결과: {len(fast_results)}개 (소요시간: {fast_time:.2f}초)")
        
        # 잠시 대기
        input("\n고속 검색 완료. 메인 검색으로 계속하려면 Enter를 누르세요...")
        
        # 메인 검색 (기존 버전)
        print("\n2. 메인 검색 (기존 버전)")
        start_time = time.time()
        main_results = scraper._search_dvmall(keyword)
        main_time = time.time() - start_time
        
        print(f"메인 검색 결과: {len(main_results)}개 (소요시간: {main_time:.2f}초)")
        
        # 비교 결과
        print(f"\n=== 비교 결과 ===")
        print(f"고속 검색: {len(fast_results)}개 상품, {fast_time:.2f}초")
        print(f"메인 검색: {len(main_results)}개 상품, {main_time:.2f}초")
        
        if len(fast_results) > len(main_results):
            print(f"✅ 고속 검색이 {len(fast_results) - len(main_results)}개 더 많은 상품을 찾았습니다!")
        elif len(fast_results) < len(main_results):
            print(f"❌ 메인 검색이 {len(main_results) - len(fast_results)}개 더 많은 상품을 찾았습니다.")
        else:
            print("✅ 두 검색 방법이 동일한 수의 상품을 찾았습니다.")
            
    except Exception as e:
        print(f"비교 테스트 실패: {e}")
    finally:
        scraper.close()

def main():
    """메인 테스트 함수"""
    print("DV몰 상품 검색 개선사항 테스트")
    print("1. 상품 수 제한 해제")
    print("2. 더 많은 선택자 지원")
    print("3. 모든 상품 파싱")
    
    choice = input("\n테스트 선택 (1: 개선사항 테스트, 2: 비교 테스트, 3: 둘 다): ")
    
    if choice in ['1', '3']:
        test_dvmall_improvements()
    
    if choice in ['2', '3']:
        test_dvmall_comparison()
    
    print("\n" + "="*50)
    print("모든 테스트 완료!")
    print("="*50)

if __name__ == "__main__":
    main() 