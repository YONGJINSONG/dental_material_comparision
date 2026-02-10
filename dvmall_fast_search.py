#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 빠른 검색 스크래퍼
"""

import time
import re
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging

class DVMallFastScraper:
    """DV몰 빠른 검색 스크래퍼"""
    
    def __init__(self, headless=True):
        self.logger = logging.getLogger(__name__)
        self.driver = None
        self.setup_driver(headless)
    
    def setup_driver(self, headless=True):
        """WebDriver 설정"""
        try:
            options = Options()
            if headless:
                options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
            options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
            
            self.driver = webdriver.Edge(options=options)
            self.logger.info("DV몰 WebDriver 초기화 성공")
        except Exception as e:
            self.logger.error(f"DV몰 WebDriver 초기화 실패: {e}")
            self.driver = None
    
    def search_material(self, material_name):
        """재료 검색"""
        results = []
        try:
            self.logger.info(f"DV몰 빠른 검색 시작: {material_name}")
            
            # 페이지 로드 타임아웃 설정
            self.driver.set_page_load_timeout(30)
            
            # 직접 검색 URL 사용 (가장 빠름)
            from urllib.parse import quote
            search_url = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
            self.driver.get(search_url)
            time.sleep(3)  # 대기 시간 증가 (페이지 로드 대기)
            
            # 검색 결과 파싱
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 디버그용 HTML 저장
            with open("dvmall_fast_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("DV몰 빠른 검색 결과 HTML 저장: dvmall_fast_debug.html")
            
            # DV몰의 실제 구조에 맞춘 상품명과 가격 선택자 (정확한 클래스명 사용)
            name_elements = soup.select('.Search-pc__desc--3AaN5')
            price_elements = soup.select('.Search-pc__last--2CCxG strong')
            
            if name_elements:
                self.logger.info(f"DV몰 요소 찾음: 상품명 {len(name_elements)}개, 가격 {len(price_elements)}개")
                # 디버그: 실제 이미지 개수도 확인
                all_images = soup.select('img[src*="m_product_img/"]')
                self.logger.info(f"DV몰 이미지 개수: {len(all_images)}개")
            else:
                self.logger.warning("DV몰 상품명 요소를 찾을 수 없습니다")
                return results
            
            # 상품명과 가격을 매칭 (모든 상품 처리)
            max_items = max(len(name_elements), len(price_elements))
            for i in range(max_items):
                try:
                    # 인덱스 범위 체크
                    if i < len(name_elements):
                        name = name_elements[i].get_text(strip=True)
                    else:
                        name = ""
                    
                    if i < len(price_elements):
                        price_text = price_elements[i].get_text(strip=True)
                    else:
                        price_text = ""
                    
                    if name and len(name) > 2:
                        # 간단한 가격 추출
                        price = 0
                        if price_text:
                            numbers = re.findall(r'\d+', price_text.replace(',', ''))
                            if numbers:
                                price = int(numbers[0])
                        
                        # 상품 상세 페이지 링크와 이미지 URL 추출
                        link = ""
                        image = ""
                        if i < len(name_elements):
                            # 이미지에서 상품코드 추출
                            img_elem = None
                            parent = name_elements[i].parent
                            for _ in range(3):  # 최대 3단계 부모까지 탐색
                                if parent:
                                    img_elem = parent.select_one('img[src*="m_product_img/"]')
                                    if img_elem:
                                        break
                                    parent = parent.parent if hasattr(parent, 'parent') else None
                            if img_elem and 'src' in img_elem.attrs:
                                # 이미지 URL 추출
                                image = img_elem['src']
                                if image and not image.startswith('http'):
                                    image = f"https://www.dvmall.co.kr{image}"
                                
                                # 상품코드 추출하여 링크 생성
                                m = re.search(r'm_product_img/(\d+)_', img_elem['src'])
                                if m:
                                    product_code = m.group(1)
                                    link = f"https://www.dvmall.co.kr/product-detail?num={product_code}&suggest=0&relation=0"
                        
                        # 가격이 0이어도 상품명이 있으면 결과에 추가
                        results.append({
                            'name': name,
                            'price': price,
                            'site': 'DV몰',
                            'link': link,
                            'image': image
                        })
                        
                except Exception as e:
                    continue  # 개별 상품 오류는 무시하고 계속 진행
            
            self.logger.info(f"DV몰 빠른 검색 완료: {len(results)}개 결과")
            return results
            
        except Exception as e:
            self.logger.error(f"DV몰 검색 실패: {e}")
            return results
    
    def close(self):
        """WebDriver 종료"""
        if self.driver:
            self.driver.quit()
            self.logger.info("DV몰 WebDriver 종료")

if __name__ == "__main__":
    # 테스트
    logging.basicConfig(level=logging.INFO)
    scraper = DVMallFastScraper(headless=True)
    try:
        results = scraper.search_material("마스크")
        print(f"검색 결과: {len(results)}개")
        for i, result in enumerate(results[:5]):
            print(f"상품 {i+1}: {result['name']} - {result['price']}원")
    finally:
        scraper.close() 