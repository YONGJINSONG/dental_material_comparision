#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
간단한 파싱 테스트
"""

import logging
from scraper import DentalScraper
import time

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_medicommall_simple():
    """메디컴몰 간단 테스트"""
    print("=" * 50)
    print("메디컴몰 간단 테스트")
    print("=" * 50)
    
    try:
        scraper = DentalScraper(headless=True)
        if not scraper.driver:
            print("❌ WebDriver 초기화 실패")
            return
        
        # 메디컴몰 직접 검색 URL로 이동
        search_url = "https://www.medicommall.co.kr/goods/goods_search.php?keyword=마스크"
        scraper.driver.get(search_url)
        time.sleep(5)
        
        # 페이지 소스 저장
        scraper.save_page_source_for_debug("medicommall_test")
        
        # 상품 컨테이너 찾기
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
        
        product_selectors = [
            'div.item-display li',
            'li .space', 'div.space', 'li.space', 
            'div.item', 'li.item', 'div.product', 'li.product', 
            'div.goods', 'li.goods', 'div.list-item', 'li.list-item',
            'div[class*="item"]', 'li[class*="item"]',
            'div[class*="product"]', 'li[class*="product"]',
            'div[class*="goods"]', 'li[class*="goods"]',
            'ul li', 'ol li', 'div[class*="list"]'
        ]
        
        products = []
        for selector in product_selectors:
            products = soup.select(selector)
            if products:
                print(f"상품 컨테이너 찾음: {selector} - {len(products)}개")
                break
        
        if products:
            print(f"첫 번째 상품 HTML 구조:")
            print(str(products[0])[:500] + "...")
            
            # 상품명 추출 테스트
            name_selectors = [
                'div.txt strong', 'div.name strong', 'div.title strong',
                'strong', 'h3', 'h4', 'div.txt', 'div.name', 'div.title',
                'a[href*="goods"]', 'a[href*="product"]', 'a[href*="item"]',
                '.item-name', '.product-name', '.goods-name', '.name',
                'span[class*="name"]', 'div[class*="name"]'
            ]
            
            for i, product in enumerate(products[:3]):  # 처음 3개만 테스트
                print(f"\n상품 {i+1}:")
                for selector in name_selectors:
                    name_elem = product.select_one(selector)
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            print(f"  상품명: {name} (선택자: {selector})")
                            break
                else:
                    print(f"  상품명을 찾을 수 없음")
        else:
            print("상품을 찾을 수 없습니다.")
        
        scraper.close()
        
    except Exception as e:
        print(f"❌ 메디컴몰 테스트 실패: {e}")

def test_denall_simple():
    """덴올 간단 테스트"""
    print("\n" + "=" * 50)
    print("덴올 간단 테스트")
    print("=" * 50)
    
    try:
        scraper = DentalScraper(headless=True)
        if not scraper.driver:
            print("❌ WebDriver 초기화 실패")
            return
        
        # 덴올 쇼핑몰 검색 페이지로 이동
        search_url = "https://mall.denall.com/search?keyword=마스크"
        scraper.driver.get(search_url)
        time.sleep(5)
        
        # 페이지 소스 저장
        scraper.save_page_source_for_debug("denall_test")
        
        # 상품 컨테이너 찾기
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(scraper.driver.page_source, 'html.parser')
        
        product_selectors = [
            ".item", ".product", ".goods", ".item-list li",
            "div[class*='item']", "div[class*='product']", "div[class*='goods']"
        ]
        
        products = []
        for selector in product_selectors:
            products = soup.select(selector)
            if products:
                print(f"상품 컨테이너 찾음: {selector} - {len(products)}개")
                break
        
        if products:
            print(f"첫 번째 상품 HTML 구조:")
            print(str(products[0])[:500] + "...")
            
            # 상품명 추출 테스트
            name_selectors = [
                ".item-name", ".product-name", ".goods-name", ".name",
                "h3", "h4", "a[href*='product']", ".title",
                "strong", "span[class*='name']", "div[class*='name']",
                "a[href*='goods']", "a[href*='item']", "a[href*='detail']",
                ".item-title", ".product-title", ".goods-title"
            ]
            
            for i, product in enumerate(products[:3]):  # 처음 3개만 테스트
                print(f"\n상품 {i+1}:")
                for selector in name_selectors:
                    name_elem = product.select_one(selector)
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            print(f"  상품명: {name} (선택자: {selector})")
                            break
                else:
                    print(f"  상품명을 찾을 수 없음")
        else:
            print("상품을 찾을 수 없습니다.")
        
        scraper.close()
        
    except Exception as e:
        print(f"❌ 덴올 테스트 실패: {e}")

def main():
    """메인 함수"""
    print("간단한 파싱 테스트")
    
    # 메디컴몰 테스트
    test_medicommall_simple()
    
    # 덴올 테스트
    test_denall_simple()
    
    print("\n" + "=" * 50)
    print("테스트 완료")
    print("=" * 50)

if __name__ == "__main__":
    main() 