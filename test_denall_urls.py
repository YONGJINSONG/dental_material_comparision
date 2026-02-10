#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 URL 테스트
"""

import logging
from scraper import DentalScraper
import time

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_denall_urls():
    """덴올 쇼핑몰 URL 테스트"""
    print("=" * 50)
    print("덴올 쇼핑몰 URL 테스트")
    print("=" * 50)
    
    try:
        scraper = DentalScraper(headless=True)
        if not scraper.driver:
            print("❌ WebDriver 초기화 실패")
            return
        
        # 다양한 URL 테스트
        test_urls = [
            "https://mall.denall.com",
            "https://mall.denall.com/",
            "https://mall.denall.com/search",
            "https://mall.denall.com/search/",
            "https://mall.denall.com/goods",
            "https://mall.denall.com/goods/",
            "https://mall.denall.com/product",
            "https://mall.denall.com/product/",
            "https://mall.denall.com/shop",
            "https://mall.denall.com/shop/"
        ]
        
        for i, url in enumerate(test_urls, 1):
            print(f"\n{i}. 테스트 URL: {url}")
            try:
                scraper.driver.get(url)
                time.sleep(3)
                
                current_url = scraper.driver.current_url
                title = scraper.driver.title
                
                print(f"   현재 URL: {current_url}")
                print(f"   제목: {title}")
                
                # 페이지 소스 길이 확인
                page_source = scraper.driver.page_source
                print(f"   페이지 크기: {len(page_source)} 문자")
                
                # 상품 관련 키워드 확인
                keywords = ['상품', 'product', 'goods', 'item', '마스크', 'mask']
                found_keywords = []
                for keyword in keywords:
                    if keyword in page_source:
                        found_keywords.append(keyword)
                
                if found_keywords:
                    print(f"   발견된 키워드: {', '.join(found_keywords)}")
                
                # 페이지 소스 저장
                scraper.save_page_source_for_debug(f"denall_url_test_{i}")
                
            except Exception as e:
                print(f"   오류: {e}")
        
        scraper.close()
        
    except Exception as e:
        print(f"❌ 덴올 URL 테스트 실패: {e}")

def main():
    """메인 함수"""
    print("덴올 쇼핑몰 URL 테스트")
    test_denall_urls()
    print("\n" + "=" * 50)
    print("테스트 완료")
    print("=" * 50)

if __name__ == "__main__":
    main() 