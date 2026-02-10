#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 검색이 수정된 스크래퍼
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time
import logging
import urllib.parse

class DentalScraper:
    def __init__(self, headless=True):
        self.logger = self._setup_logging()
        self.headless = headless
        self.driver = None
        self.setup_driver()
        
    def _setup_logging(self):
        """로깅 설정"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('dental_scraper.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def setup_driver(self):
        """WebDriver 설정"""
        try:
            edge_options = Options()
            if self.headless:
                edge_options.add_argument("--headless")
            edge_options.add_argument("--no-sandbox")
            edge_options.add_argument("--disable-dev-shm-usage")
            edge_options.add_argument("--disable-gpu")
            edge_options.add_argument("--window-size=1920,1080")
            
            self.driver = webdriver.Edge(options=edge_options)
            self.driver.implicitly_wait(10)
            self.logger.info("WebDriver 초기화 성공")
            
        except Exception as e:
            self.logger.error(f"WebDriver 초기화 실패: {e}")
            self.driver = None
    
    def search_material(self, site_name, material_name):
        """재료 검색"""
        if not self.driver:
            self.logger.error("WebDriver가 초기화되지 않아 검색 불가")
            return []
        
        try:
            self.logger.info(f"검색 시작: {site_name}에서 '{material_name}' 검색")
            
            if site_name == "DV몰":
                return self._search_dvmall(material_name)
            else:
                self.logger.warning(f"지원하지 않는 사이트: {site_name}")
                return []
                
        except Exception as e:
            self.logger.error(f"검색 실패 ({site_name}): {e}")
            return []
    
    def _search_dvmall(self, material_name):
        """DV몰 재료 검색 (수정된 버전)"""
        results = []
        try:
            self.logger.info(f"DV몰 검색 시작: {material_name}")
            
            # 직접 검색 URL 사용 (성공한 방법)
            encoded_keyword = urllib.parse.quote(material_name)
            search_url = f"https://www.dvmall.co.kr/search-result?query={encoded_keyword}&page=1&searchType=0"
            self.driver.get(search_url)
            time.sleep(5)
            
            self.logger.info(f"검색 URL 접근: {search_url}")
            
            # 검색 결과 확인
            current_url = self.driver.current_url
            self.logger.info(f"현재 URL: {current_url}")
            
            # 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            self.logger.info(f"페이지 소스 길이: {len(self.driver.page_source)}")
            
            # 상품 목록 찾기 (성공한 선택자)
            products = soup.select('[class*="product"]')
            
            if not products:
                self.logger.warning("상품을 찾을 수 없음")
                return results
            
            self.logger.info(f"상품 컨테이너 발견: {len(products)}개")
            
            # 상품 정보 추출
            for i, product in enumerate(products[:20]):  # 최대 20개
                try:
                    # 상품명 추출
                    name = None
                    name_selectors = [
                        '[class*="desc"]', '[class*="name"]', '[class*="title"]',
                        'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span'
                    ]
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                break
                    
                    # 가격 추출
                    price = 0
                    price_selectors = [
                        '[class*="price"]', '[class*="cost"]', '[class*="amount"]',
                        'span', 'div', 'strong', 'b', 'em', 'td'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self._extract_price(price_text)
                                if price > 0:
                                    break
                    
                    if name and price > 0:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': 'DV몰'
                        })
                        self.logger.info(f"DV몰 상품 {i+1}: {name} - {price:,}원")
                    elif name:
                        results.append({
                            'name': name,
                            'price': 0,
                            'site': 'DV몰',
                            'note': '가격 정보 없음'
                        })
                        self.logger.info(f"DV몰 상품 {i+1}: {name} - 가격 정보 없음")
                    
                except Exception as e:
                    self.logger.error(f"DV몰 상품 {i+1} 파싱 실패: {e}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"DV몰 검색 실패: {e}")
            
        self.logger.info(f"DV몰 검색 완료: {len(results)}개 결과")
        return results
    
    def _extract_price(self, price_text):
        """가격 텍스트에서 숫자 추출"""
        try:
            import re
            # 숫자와 쉼표만 추출
            price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
            if price_match:
                return int(price_match.group().replace(',', ''))
        except:
            pass
        return 0
    
    def close(self):
        """WebDriver 종료"""
        if self.driver:
            self.driver.quit()
            self.logger.info("WebDriver 종료")

def test_dvmall_fixed():
    """DV몰 수정된 스크래퍼 테스트"""
    scraper = DentalScraper(headless=False)
    
    try:
        # 테스트 검색어들
        test_materials = ["마스크", "임플란트", "글러브", "치과용 마스크"]
        
        for material in test_materials:
            print(f"\n=== {material} 검색 테스트 ===")
            results = scraper.search_material("DV몰", material)
            
            if results:
                print(f"✅ {len(results)}개 결과 발견")
                for i, result in enumerate(results[:5]):  # 처음 5개만
                    print(f"  {i+1}. {result['name']} - {result['price']:,}원")
            else:
                print("❌ 결과 없음")
            
            time.sleep(2)  # 요청 간격
        
    finally:
        scraper.close()

if __name__ == "__main__":
    test_dvmall_fixed() 