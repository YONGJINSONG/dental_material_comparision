#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
병렬 스크래퍼 문제 분석
"""

import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import re

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def analyze_site_search(site_name, url, search_keyword="마스크"):
    """개별 사이트 검색 분석"""
    logger.info(f"=== {site_name} 검색 분석 시작 ===")
    
    # WebDriver 설정
    edge_options = Options()
    edge_options.add_argument("--headless")
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    
    try:
        # 사이트 접속
        logger.info(f"{site_name} 접속: {url}")
        driver.get(url)
        time.sleep(3)
        
        # 페이지 소스 분석
        page_source = driver.page_source
        logger.info(f"페이지 소스 길이: {len(page_source)}")
        
        # 검색창 찾기 시도
        search_selectors = [
            "input[name='search_word']", "input[name='search']", "input[name='keyword']",
            "input[name='q']", "input[name='searchword']", "input[name='searchWord']",
            "input[name='top_stx']", "input[name='searchWord']",
            "input[placeholder*='검색']", "input[placeholder*='Search']",
            "input[type='text'][name*='search']", "input[type='text'][name*='keyword']",
            "input[type='text'][name*='q']", "input[type='text'][name*='word']",
            "#search", "#keyword", "#q", "#searchword", "#search_word"
        ]
        
        found_search_box = False
        for selector in search_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    logger.info(f"검색창 발견: {selector} - {len(elements)}개")
                    for i, element in enumerate(elements):
                        if element.is_displayed() and element.is_enabled():
                            logger.info(f"  활성 검색창 {i+1}: {element.get_attribute('outerHTML')[:100]}...")
                            found_search_box = True
                            break
                    if found_search_box:
                        break
            except Exception as e:
                continue
        
        if not found_search_box:
            logger.warning(f"{site_name}: 검색창을 찾을 수 없음")
            # 페이지 소스에서 검색 관련 요소 찾기
            soup = BeautifulSoup(page_source, 'html.parser')
            search_inputs = soup.find_all('input', {'type': 'text'})
            logger.info(f"텍스트 입력 필드 {len(search_inputs)}개 발견:")
            for i, input_elem in enumerate(search_inputs[:5]):  # 처음 5개만
                logger.info(f"  {i+1}. {input_elem}")
        
        # 검색 시도
        if found_search_box:
            logger.info(f"{site_name} 검색 시도: {search_keyword}")
            # 검색 실행 로직은 여기에 추가
            
        # 상품 컨테이너 분석
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # 다양한 상품 컨테이너 선택자 시도
        container_selectors = [
            'div.product-item', 'div.item', 'li.product', 'div.goods',
            'div.prd_item', 'div.item_box', 'div.product', '[class*="item"]',
            '[class*="product"]', '[class*="goods"]'
        ]
        
        for selector in container_selectors:
            try:
                if '.' in selector:
                    class_name = selector.split('.')[1]
                    products = soup.find_all('div', class_=class_name)
                else:
                    products = soup.select(selector)
                
                if products:
                    logger.info(f"상품 컨테이너 발견: {selector} - {len(products)}개")
                    break
            except:
                continue
        
        # 페이지 제목과 URL 확인
        logger.info(f"페이지 제목: {driver.title}")
        logger.info(f"현재 URL: {driver.current_url}")
        
    except Exception as e:
        logger.error(f"{site_name} 분석 실패: {e}")
    
    finally:
        driver.quit()
        logger.info(f"=== {site_name} 분석 완료 ===")

def main():
    """메인 분석 함수"""
    sites = [
        ('이덴트', 'https://www.edent.co.kr'),
        ('DV몰', 'https://www.dvmall.co.kr'),
        ('덴올', 'https://www.denall.com'),
        ('메디컴몰', 'https://www.medicommall.co.kr'),
        ('블루팜코리아', 'https://bluepharmkorea.co.kr')
    ]
    
    for site_name, url in sites:
        analyze_site_search(site_name, url)
        time.sleep(2)  # 사이트 간 간격

if __name__ == "__main__":
    main() 