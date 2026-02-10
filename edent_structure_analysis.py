#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
이덴트 사이트 구조 재분석 및 개선된 파싱
"""

import time
import re
import logging
from urllib.parse import quote
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

class EdentStructureAnalyzer:
    def __init__(self, headless=True):
        self.logger = self._setup_logger()
        self.driver = None
        self.headless = headless
        
    def _setup_logger(self):
        logger = logging.getLogger('edent_analyzer')
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger
    
    def _init_driver(self):
        """Edge WebDriver 초기화"""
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
            
            self.logger.info("Edge WebDriver 초기화 성공")
            return True
        except Exception as e:
            self.logger.error(f"Edge WebDriver 초기화 실패: {e}")
            return False
    
    def close(self):
        """WebDriver 종료"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
    
    def _extract_price(self, text):
        """가격 추출 (이덴트 특화)"""
        if not text:
            return 0
        try:
            # "1@3,200원" 형태 처리
            if "@" in text:
                parts = text.split("@")
                if len(parts) > 1:
                    text = parts[1]
            
            # 숫자와 쉼표만 추출
            price_match = re.search(r'[\d,]+', text.replace('원', '').replace(',', ''))
            if price_match:
                return int(price_match.group().replace(',', ''))
        except:
            pass
        return 0
    
    def analyze_edent_structure(self, material_name="마스크"):
        """이덴트 사이트 구조 분석"""
        try:
            self.logger.info(f"이덴트 구조 분석 시작: {material_name}")
            
            if not self.driver:
                if not self._init_driver():
                    return []
            
            # 1. 이덴트 메인 페이지 접근
            self.driver.get("https://www.edent.co.kr")
            time.sleep(3)
            
            # 2. 검색창 찾기
            search_box = None
            search_selectors = [
                "input[name='top_stx']",  # 이덴트 실제 구조
                "input[name='keyword']", "input[name='search']",
                "input[name='q']", "input[placeholder*='검색']",
                "input[type='text']", "#search", "#keyword"
            ]
            
            for selector in search_selectors:
                try:
                    search_box = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    if search_box.is_displayed() and search_box.is_enabled():
                        self.logger.info(f"이덴트 검색창 발견: {selector}")
                        break
                except:
                    continue
            
            if not search_box:
                self.logger.error("이덴트: 검색창을 찾을 수 없음")
                return []
            
            # 3. 검색 실행
            search_box.clear()
            search_box.send_keys(material_name)
            time.sleep(1)
            
            # 검색 버튼 클릭
            search_btn = None
            search_btn_selectors = [
                "img[src='/images/btn_sch_down.gif']",  # 이덴트 실제 구조
                "button[type='submit']", "input[type='submit']",
                "button:contains('검색')", "input[value*='검색']",
                ".btn_search", "#btn_search"
            ]
            
            for selector in search_btn_selectors:
                try:
                    search_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if search_btn.is_displayed():
                        search_btn.click()
                        self.logger.info(f"이덴트 검색 버튼 클릭: {selector}")
                        time.sleep(5)
                        break
                except:
                    continue
            
            if not search_btn:
                # Enter 키로 검색
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                self.logger.info("이덴트 Enter 키로 검색 실행")
                time.sleep(5)
            
            # 4. 페이지 소스 저장 (디버그용)
            with open("edent_structure_analysis.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("이덴트 HTML 저장: edent_structure_analysis.html")
            
            # 5. 구조 분석 및 파싱
            results = self._analyze_edent_results()
            
            return results
            
        except Exception as e:
            self.logger.error(f"이덴트 구조 분석 실패: {e}")
            return []
    
    def _analyze_edent_results(self):
        """이덴트 검색 결과 구조 분석 및 파싱"""
        results = []
        try:
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # 1. 테이블 구조 분석
            tables = soup.find_all('table')
            self.logger.info(f"이덴트 테이블 발견: {len(tables)}개")
            
            for i, table in enumerate(tables):
                self.logger.info(f"테이블 {i+1} 구조 분석:")
                
                # 테이블 행 분석
                rows = table.find_all('tr')
                self.logger.info(f"  - 행 수: {len(rows)}")
                
                for j, row in enumerate(rows[:3]):  # 처음 3행만 분석
                    cells = row.find_all(['td', 'th'])
                    self.logger.info(f"  - 행 {j+1} 셀 수: {len(cells)}")
                    
                    for k, cell in enumerate(cells):
                        text = cell.get_text(strip=True)
                        if text:
                            self.logger.info(f"    - 셀 {k+1}: {text[:50]}...")
            
            # 2. 상품 링크 찾기
            product_links = soup.select('a[href*="/shop/item.php"]')
            self.logger.info(f"이덴트 상품 링크 발견: {len(product_links)}개")
            
            # 3. 가격 정보 찾기 (모든 <b> 태그)
            price_elements = soup.select('b')
            price_texts = []
            for elem in price_elements:
                text = elem.get_text(strip=True)
                if text and ('원' in text or '@' in text):
                    price_texts.append(text)
            
            self.logger.info(f"이덴트 가격 요소 발견: {len(price_texts)}개")
            for i, price_text in enumerate(price_texts[:5]):
                self.logger.info(f"  - 가격 {i+1}: {price_text}")
            
            # 4. 개선된 파싱 로직
            results = self._parse_edent_improved(soup, product_links, price_texts)
            
        except Exception as e:
            self.logger.error(f"이덴트 결과 분석 실패: {e}")
        
        return results
    
    def _parse_edent_improved(self, soup, product_links, price_texts):
        """이덴트 개선된 파싱"""
        results = []
        try:
            # 방법 1: 상품 링크 기반 파싱
            for i, link in enumerate(product_links[:20]):
                try:
                    # 상품명 추출
                    name = link.get_text(strip=True)
                    if not name or len(name) < 2:
                        continue
                    
                    # 가격 정보 매칭 (순서대로)
                    price = 0
                    if i < len(price_texts):
                        price_text = price_texts[i]
                        price = self._extract_price(price_text)
                    
                    if name:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': '이덴트',
                            'method': 'link_based'
                        })
                        self.logger.info(f"이덴트 상품 {i+1} (링크): {name} - {price:,}원")
                        
                except Exception as e:
                    self.logger.error(f"이덴트 상품 {i+1} 파싱 실패: {e}")
                    continue
            
            # 방법 2: 테이블 구조 기반 파싱
            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    try:
                        cells = row.find_all(['td', 'th'])
                        if len(cells) >= 2:
                            # 첫 번째 셀에서 상품명 찾기
                            name = None
                            for cell in cells:
                                text = cell.get_text(strip=True)
                                if text and len(text) > 5 and not any(char.isdigit() for char in text[:3]):
                                    # "1@가격" 형태가 아닌 경우만 사용
                                    if not text.startswith('1@'):
                                        name = text
                                        break
                            
                            if name:
                                # 마지막 셀에서 가격 찾기
                                price = 0
                                for cell in cells:
                                    text = cell.get_text(strip=True)
                                    if text and any(char.isdigit() for char in text):
                                        price = self._extract_price(text)
                                        if price > 0:
                                            break
                                
                                if price > 0:
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '이덴트',
                                        'method': 'table_based'
                                    })
                                    self.logger.info(f"이덴트 상품 (테이블): {name} - {price:,}원")
                                    
                    except Exception as e:
                        continue
            
            # 방법 3: 모든 텍스트에서 패턴 매칭
            all_text = soup.get_text()
            lines = all_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if len(line) > 10 and '원' in line:
                    # 상품명과 가격이 함께 있는 라인 찾기
                    price_match = re.search(r'([\d,]+)원', line)
                    if price_match:
                        price = int(price_match.group(1).replace(',', ''))
                        # 가격 앞부분을 상품명으로 추정
                        name_part = line[:line.find(price_match.group())].strip()
                        if name_part and len(name_part) > 2:
                            results.append({
                                'name': name_part,
                                'price': price,
                                'site': '이덴트',
                                'method': 'pattern_matching'
                            })
                            self.logger.info(f"이덴트 상품 (패턴): {name_part} - {price:,}원")
            
            # 중복 제거
            unique_results = []
            seen_names = set()
            for result in results:
                if result['name'] not in seen_names:
                    unique_results.append(result)
                    seen_names.add(result['name'])
            
            self.logger.info(f"이덴트 총 {len(unique_results)}개 상품 파싱 성공")
            return unique_results
            
        except Exception as e:
            self.logger.error(f"이덴트 개선된 파싱 실패: {e}")
            return results
    
    def search_edent_improved(self, material_name):
        """이덴트 개선된 검색"""
        return self.analyze_edent_structure(material_name)

def test_edent_structure():
    """이덴트 구조 분석 테스트"""
    print("=== 이덴트 사이트 구조 재분석 테스트 ===")
    
    analyzer = EdentStructureAnalyzer(headless=False)
    try:
        material_name = "마스크"
        print(f"이덴트 검색: {material_name}")
        
        results = analyzer.analyze_edent_structure(material_name)
        print(f"이덴트 결과: {len(results)}개")
        
        for i, product in enumerate(results[:10]):
            print(f"  {i+1}. {product['name']} - {product['price']:,}원 ({product['method']})")
        
    finally:
        analyzer.close()

if __name__ == "__main__":
    test_edent_structure() 