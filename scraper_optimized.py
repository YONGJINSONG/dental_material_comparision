#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
최적화된 치과재료 가격 비교 스크래퍼
비동기 처리, 멀티스레딩, 세션 관리, 캐싱 등을 적용하여 성능 향상
"""

import asyncio
import aiohttp
import requests
import requests_cache
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import time
import re
import logging
import os
import random
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import json

# 캐시 설정 (1시간 유지)
requests_cache.install_cache('dental_scraper_cache', expire_after=3600)

class OptimizedDentalScraper:
    def __init__(self, headless=True, max_workers=10, use_cache=True):
        self.logger = self._setup_logging()
        self.headless = headless
        self.max_workers = max_workers
        self.use_cache = use_cache
        self.driver = None
        self.session = None
        self.semaphore = asyncio.Semaphore(5)  # 동시 요청 제한
        
        # 사이트별 설정
        self.site_configs = {
            '이덴트': {
                'base_url': 'https://www.edent.co.kr',
                'search_url': 'https://www.edent.co.kr/search/search.php',
                'delay': 1,
                'max_workers': 3,
                'requires_login': True,
                'price_selectors': [
                    'td[align="right"] b', 'td[align="right"] span.impact b',
                    'td[align="right"]', 'span.impact b'
                ],
                'product_selectors': [
                    'tr[bgcolor="#FFFFFF"]', 'tr[bgcolor="#ffffff"]'
                ],
                'name_selectors': [
                    'td a[href*="/shop/item.php"]', 'td a'
                ]
            },
            '메디컴몰': {
                'base_url': 'https://www.medicommall.co.kr',
                'search_url': 'https://www.medicommall.co.kr/goods/goods_search.php',
                'delay': 2,
                'max_workers': 2,
                'requires_login': True,
                'price_selectors': [
                    'div.price span.cost strong', 'div.price strong',
                    'span.cost strong', 'div.price span.cost'
                ],
                'product_selectors': [
                    'li .space', 'div.space'
                ],
                'name_selectors': [
                    'div.txt strong', 'div.txt a strong'
                ]
            },
            'DV몰': {
                'base_url': 'https://www.dvmall.co.kr',
                'search_url': 'https://www.dvmall.co.kr/search/search.php',
                'delay': 1.5,
                'max_workers': 3,
                'requires_login': False,
                'price_selectors': [
                    'span.price', 'div.price', 'strong.price'
                ],
                'product_selectors': [
                    'div.product-item', 'div.item'
                ],
                'name_selectors': [
                    'h3.product-name', 'div.name'
                ]
            },
            '덴올': {
                'base_url': 'https://www.denall.co.kr',
                'search_url': 'https://www.denall.co.kr/search/search.php',
                'delay': 1.5,
                'max_workers': 3,
                'requires_login': False,
                'price_selectors': [
                    'span.price', 'div.price', 'strong.price'
                ],
                'product_selectors': [
                    'div.product-item', 'div.item'
                ],
                'name_selectors': [
                    'h3.product-name', 'div.name'
                ]
            },
            '블루팜코리아': {
                'base_url': 'https://bluepharmkorea.co.kr',
                'search_url': 'https://bluepharmkorea.co.kr/?pn=product.search.list',
                'delay': 2,
                'max_workers': 2,
                'requires_login': True,
                'price_selectors': [
                    'span.price', 'div.price', 'strong.price'
                ],
                'product_selectors': [
                    'div.product-item', 'div.item'
                ],
                'name_selectors': [
                    'h3.product-name', 'div.name'
                ]
            }
        }
        
        try:
            self.setup_driver()
            self.setup_session()
        except Exception as e:
            self.logger.error(f"초기화 중 예외 발생: {e}")
    
    def _setup_logging(self):
        """로깅 설정"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('optimized_scraper.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def setup_driver(self):
        """Edge WebDriver 설정 (최적화)"""
        edge_options = Options()
        if self.headless:
            edge_options.add_argument("--headless")
        
        # 성능 최적화 옵션
        edge_options.add_argument("--no-sandbox")
        edge_options.add_argument("--disable-dev-shm-usage")
        edge_options.add_argument("--disable-gpu")
        edge_options.add_argument("--disable-web-security")
        edge_options.add_argument("--disable-features=VizDisplayCompositor")
        edge_options.add_argument("--disable-features=EdgeLLM")
        edge_options.add_argument("--disable-logging")
        edge_options.add_argument("--log-level=3")
        edge_options.add_argument("--silent")
        edge_options.add_argument("--disable-images")  # 이미지 로딩 비활성화로 속도 향상
        edge_options.add_argument("--disable-plugins")
        edge_options.add_argument("--disable-extensions")
        edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        edge_options.add_experimental_option('useAutomationExtension', False)
        
        # User-Agent 설정
        edge_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0")
        
        try:
            self.driver = webdriver.Edge(options=edge_options)
            self.driver.implicitly_wait(5)  # 대기 시간 단축
            self.driver.set_page_load_timeout(20)  # 페이지 로드 타임아웃 단축
            self.logger.info("Edge WebDriver 초기화 성공")
        except Exception as e:
            self.logger.error(f"Edge WebDriver 초기화 실패: {e}")
            self.driver = None
    
    def setup_session(self):
        """aiohttp 세션 설정"""
        timeout = aiohttp.ClientTimeout(total=30, connect=10)
        connector = aiohttp.TCPConnector(limit=100, limit_per_host=20)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'ko-KR,ko;q=0.8,en-US;q=0.5,en;q=0.3',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
        )
    
    async def fetch_page_async(self, url: str) -> Optional[str]:
        """비동기로 페이지 가져오기"""
        async with self.semaphore:
            try:
                async with self.session.get(url) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        self.logger.warning(f"HTTP {response.status} for {url}")
                        return None
            except Exception as e:
                self.logger.error(f"비동기 요청 실패 ({url}): {e}")
                return None
    
    def fetch_page_sync(self, url: str) -> Optional[str]:
        """동기로 페이지 가져오기 (requests 사용)"""
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                return response.text
            else:
                self.logger.warning(f"HTTP {response.status_code} for {url}")
                return None
        except Exception as e:
            self.logger.error(f"동기 요청 실패 ({url}): {e}")
            return None
    
    async def search_material_async(self, site_name: str, material_name: str) -> List[Dict]:
        """비동기 재료 검색"""
        config = self.site_configs.get(site_name)
        if not config:
            self.logger.error(f"지원하지 않는 사이트: {site_name}")
            return []
        
        try:
            # 검색 URL 구성
            search_url = f"{config['search_url']}?keyword={material_name}"
            
            # 페이지 가져오기
            html = await self.fetch_page_async(search_url)
            if not html:
                return []
            
            # 파싱
            soup = BeautifulSoup(html, 'lxml')  # lxml 사용으로 파싱 속도 향상
            return self._parse_products(soup, site_name, config)
            
        except Exception as e:
            self.logger.error(f"비동기 검색 실패 ({site_name}): {e}")
            return []
    
    def search_material_sync(self, site_name: str, material_name: str) -> List[Dict]:
        """동기 재료 검색 (Selenium 사용)"""
        if not self.driver:
            self.logger.error("WebDriver가 초기화되지 않음")
            return []
        
        config = self.site_configs.get(site_name)
        if not config:
            self.logger.error(f"지원하지 않는 사이트: {site_name}")
            return []
        
        try:
            self.logger.info(f"{site_name} 검색 시작: {material_name}")
            
            # 검색 URL로 직접 이동
            search_url = f"{config['search_url']}?keyword={material_name}"
            self.driver.get(search_url)
            
            # 페이지 로딩 대기
            time.sleep(config['delay'])
            
            # 페이지 소스 파싱
            soup = BeautifulSoup(self.driver.page_source, 'lxml')
            results = self._parse_products(soup, site_name, config)
            
            self.logger.info(f"{site_name} 검색 완료: {len(results)}개 결과")
            return results
            
        except Exception as e:
            self.logger.error(f"동기 검색 실패 ({site_name}): {e}")
            return []
    
    def _parse_products(self, soup: BeautifulSoup, site_name: str, config: Dict) -> List[Dict]:
        """상품 파싱 (사이트별 최적화)"""
        results = []
        
        try:
            # 사이트별 상품 컨테이너 찾기
            products = []
            for selector in config['product_selectors']:
                products = soup.select(selector)
                if products:
                    self.logger.info(f"{site_name} 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break
            
            if not products:
                self.logger.warning(f"{site_name} 상품을 찾을 수 없음")
                return results
            
            # 상품 수 제한 (성능 최적화)
            max_products = min(len(products), 10)  # 최대 10개로 제한
            products_to_process = products[:max_products]
            
            # 배치 처리로 성능 향상
            batch_size = 5
            processed_count = 0
            
            for i in range(0, len(products_to_process), batch_size):
                batch = products_to_process[i:i+batch_size]
                
                for j, product in enumerate(batch):
                    try:
                        # 상품명 추출
                        name = self._extract_product_name(product, config['name_selectors'])
                        
                        # 가격 추출 (사이트별 최적화)
                        price = self._extract_product_price(product, site_name, config['price_selectors'])
                        
                        if name and price > 0:
                            results.append({
                                'name': name,
                                'price': price,
                                'site': site_name
                            })
                            processed_count += 1
                        
                    except Exception as e:
                        continue  # 개별 상품 오류는 무시하고 계속 진행
                
                # 배치별 진행상황 로그 (성능 최적화)
                if (i + batch_size) % 10 == 0 or (i + batch_size) >= len(products_to_process):
                    self.logger.info(f"{site_name} 상품 파싱 진행률: {min(i + batch_size, len(products_to_process))}/{len(products_to_process)}")
            
            # 최종 결과 요약 로그
            self.logger.info(f"{site_name} 총 {len(products)}개 상품 중 {processed_count}개 파싱 성공")
            
        except Exception as e:
            self.logger.error(f"{site_name} 상품 파싱 실패: {e}")
        
        return results
    
    def _extract_product_name(self, product, name_selectors: List[str]) -> Optional[str]:
        """상품명 추출"""
        for selector in name_selectors:
            try:
                elem = product.select_one(selector)
                if elem:
                    name = elem.get_text(strip=True)
                    if name and len(name) > 2:
                        return name
            except:
                continue
        return None
    
    def _extract_product_price(self, product, site_name: str, price_selectors: List[str]) -> int:
        """상품 가격 추출 (사이트별 최적화)"""
        for selector in price_selectors:
            try:
                elem = product.select_one(selector)
                if elem:
                    price_text = elem.get_text(strip=True)
                    if price_text:
                        # 사이트별 특별 처리
                        if site_name == "메디컴몰":
                            # "회원가입 후 구매가능" 처리
                            if "회원가입" in price_text:
                                continue
                        elif site_name == "이덴트":
                            # "1@3,200원" 형태 처리
                            if "@" in price_text:
                                price_text = price_text.split("@")[1]
                        
                        price = self._extract_price_from_text(price_text)
                        if price > 0:
                            return price
            except:
                continue
        return 0
    
    def _extract_price_from_text(self, price_text: str) -> int:
        """텍스트에서 가격 추출"""
        try:
            # 숫자와 쉼표만 추출
            price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
            if price_match:
                return int(price_match.group().replace(',', ''))
        except:
            pass
        return 0
    
    async def search_all_sites_async(self, material_name: str) -> Dict[str, List[Dict]]:
        """모든 사이트에서 비동기 검색"""
        tasks = []
        for site_name in self.site_configs.keys():
            task = self.search_material_async(site_name, material_name)
            tasks.append((site_name, task))
        
        results = {}
        for site_name, task in tasks:
            try:
                site_results = await task
                results[site_name] = site_results
            except Exception as e:
                self.logger.error(f"{site_name} 비동기 검색 실패: {e}")
                results[site_name] = []
        
        return results
    
    def search_all_sites_sync(self, material_name: str) -> Dict[str, List[Dict]]:
        """모든 사이트에서 동기 검색 (멀티스레딩)"""
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_site = {
                executor.submit(self.search_material_sync, site_name, material_name): site_name
                for site_name in self.site_configs.keys()
            }
            
            for future in as_completed(future_to_site):
                site_name = future_to_site[future]
                try:
                    site_results = future.result()
                    results[site_name] = site_results
                except Exception as e:
                    self.logger.error(f"{site_name} 동기 검색 실패: {e}")
                    results[site_name] = []
        
        return results
    
    def save_to_database(self, results: Dict[str, List[Dict]], material_name: str):
        """결과를 데이터베이스에 저장"""
        try:
            conn = sqlite3.connect('dental_materials.db')
            cursor = conn.cursor()
            
            # 테이블 생성
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS materials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    material_name TEXT,
                    site_name TEXT,
                    product_name TEXT,
                    price INTEGER,
                    search_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 데이터 삽입
            for site_name, products in results.items():
                for product in products:
                    cursor.execute('''
                        INSERT INTO materials (material_name, site_name, product_name, price)
                        VALUES (?, ?, ?, ?)
                    ''', (material_name, site_name, product['name'], product['price']))
            
            conn.commit()
            conn.close()
            self.logger.info(f"데이터베이스 저장 완료: {material_name}")
            
        except Exception as e:
            self.logger.error(f"데이터베이스 저장 실패: {e}")
    
    def get_price_comparison(self, material_name: str) -> Dict[str, List[Dict]]:
        """가격 비교 결과 반환"""
        try:
            conn = sqlite3.connect('dental_materials.db')
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT site_name, product_name, price, search_date
                FROM materials 
                WHERE material_name = ?
                ORDER BY price ASC
            ''', (material_name,))
            
            results = {}
            for row in cursor.fetchall():
                site_name, product_name, price, search_date = row
                if site_name not in results:
                    results[site_name] = []
                results[site_name].append({
                    'name': product_name,
                    'price': price,
                    'date': search_date
                })
            
            conn.close()
            return results
            
        except Exception as e:
            self.logger.error(f"가격 비교 조회 실패: {e}")
            return {}
    
    async def close(self):
        """리소스 정리"""
        if self.session:
            await self.session.close()
        if self.driver:
            self.driver.quit()

# 사용 예시
async def main():
    scraper = OptimizedDentalScraper(headless=True, max_workers=10)
    
    try:
        # 비동기 검색
        material_name = "마스크"
        print(f"=== {material_name} 검색 시작 ===")
        
        # 비동기 검색 (aiohttp 사용)
        async_results = await scraper.search_all_sites_async(material_name)
        
        # 동기 검색 (Selenium + 멀티스레딩)
        sync_results = scraper.search_all_sites_sync(material_name)
        
        # 결과 저장
        scraper.save_to_database(sync_results, material_name)
        
        # 결과 출력
        for site_name, products in sync_results.items():
            print(f"\n{site_name}: {len(products)}개 상품")
            for product in products[:5]:  # 상위 5개만 출력
                print(f"  - {product['name']}: {product['price']:,}원")
        
    finally:
        await scraper.close()

if __name__ == "__main__":
    asyncio.run(main()) 