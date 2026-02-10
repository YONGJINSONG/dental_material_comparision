#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
from scraper import DentalScraper
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_denall_mall_search():
    """덴올 쇼핑몰 검색 테스트"""
    print("=== 덴올 쇼핑몰 검색 테스트 ===")
    
    scraper = None
    try:
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)  # 브라우저 표시
        
        # 덴올 쿠키 설정 (필요한 경우)
        # scraper.set_denall_cookie("your_jsessionid_here")
        
        # 검색어 목록
        search_keywords = ["니트릴장갑", "라텍스장갑", "치과용장갑"]
        
        for keyword in search_keywords:
            print(f"\n--- {keyword} 검색 테스트 ---")
            
            # 덴올 쇼핑몰 검색
            results = scraper._search_denall_fast(keyword)
            
            if results:
                print(f"✅ {keyword} 검색 성공: {len(results)}개 결과")
                for i, result in enumerate(results[:5], 1):  # 상위 5개만 출력
                    print(f"  {i}. {result['name']} - {result['price']}원 ({result['note']})")
            else:
                print(f"❌ {keyword} 검색 실패")
            
            time.sleep(2)  # 검색 간격
        
        print("\n=== 덴올 쇼핑몰 검색 테스트 완료 ===")
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        
    finally:
        if scraper:
            scraper.close()

if __name__ == "__main__":
    test_denall_mall_search() 