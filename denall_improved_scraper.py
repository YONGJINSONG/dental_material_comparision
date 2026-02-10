#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 쇼핑몰 개선된 스크래퍼
- API 기반 로그인
- 올바른 검색 엔드포인트 사용
- 세션 관리 개선
"""

import requests
import json
import time
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DenallScraper:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://mall.denall.com"
        self.member_url = "https://member.denall.com"
        self.access_token = None
        self.is_logged_in = False
        
        # 기본 헤더 설정
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def login(self, username, password):
        """덴올 API 로그인"""
        try:
            logger.info(f"덴올 로그인 시도: {username}")
            
            # 1. 로그인 페이지 접속 (세션 확립)
            login_page_url = f"{self.member_url}/idp/login"
            login_params = {
                'channel-id': 'DenALLTV',
                'lang': 'ko_KR'
            }
            
            logger.info("로그인 페이지 접속 중...")
            page_response = self.session.get(login_page_url, params=login_params, timeout=10)
            
            if page_response.status_code != 200:
                logger.error(f"로그인 페이지 접속 실패: {page_response.status_code}")
                return False
            
            # 2. API 로그인 요청
            login_url = f"{self.member_url}/idp/api/auth/token"
            login_data = {
                "user-name": username,
                "sequence": 0
            }
            
            # 세션 헤더 업데이트 (기존 코드와 동일하게)
            self.session.headers.update({
                'Accept': 'application/json, text/plain, */*',
                'Content-Type': 'application/json; charset=utf-8',
                'Origin': self.member_url,
                'Referer': f"{self.member_url}/idp/login?channel-id=DenALLTV&lang=ko_KR",
                'Sec-Fetch-Dest': 'empty',
                'Sec-Fetch-Mode': 'cors',
                'Sec-Fetch-Site': 'same-origin'
            })
            
            # 비밀번호를 JSON 형태로 전송
            password_data = json.dumps(password)
            
            logger.info("API 로그인 요청 중...")
            response = self.session.post(
                login_url, 
                params=login_data, 
                data=password_data, 
                timeout=10
            )
            
            if response.status_code != 200:
                logger.error(f"API 로그인 실패: {response.status_code}")
                return False
            
            login_result = response.json()
            
            if login_result.get("access_token"):
                self.access_token = login_result["access_token"]
                self.is_logged_in = True
                logger.info(f"✅ 로그인 성공! 액세스 토큰: {self.access_token[:50]}...")
                
                # 3. 쇼핑몰 세션 확립
                return self._establish_mall_session()
            else:
                logger.error("❌ 로그인 실패: 액세스 토큰 없음")
                return False
                
        except Exception as e:
            logger.error(f"❌ 로그인 오류: {e}")
            return False
    
    def _establish_mall_session(self):
        """쇼핑몰 세션 확립"""
        try:
            logger.info("쇼핑몰 세션 확립 중...")
            
            # 쇼핑몰 메인 페이지 방문
            mall_main_url = f"{self.base_url}/main/main.do?method=main"
            main_response = self.session.get(mall_main_url, timeout=10)
            
            if main_response.status_code == 200:
                logger.info("✅ 쇼핑몰 세션 확립 성공")
                time.sleep(2)  # 잠시 대기
                return True
            else:
                logger.error(f"❌ 쇼핑몰 세션 확립 실패: {main_response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ 쇼핑몰 세션 확립 오류: {e}")
            return False
    
    def search_products(self, keyword, category="ALL"):
        """상품 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"덴올 상품 검색: {keyword} (카테고리: {category})")
            
            # 검색 URL
            search_url = f"{self.base_url}/search/search.do?method=searchTotResult"
            
            # 검색 데이터
            search_data = {
                'search_word': keyword,
                'searchRootCategory': category,
                'list_div': '32',  # 페이지당 상품 수
                'denallMemChk': '',
                'formCk': '',
                'autoSearchTerm': ''
            }
            
            # 검색 헤더
            search_headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Origin': self.base_url,
                'Referer': f"{self.base_url}/main/main.do?method=main",
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            }
            
            logger.info(f"검색 요청: {search_url}")
            response = self.session.post(search_url, data=search_data, headers=search_headers, timeout=15)
            
            if response.status_code != 200:
                logger.error(f"❌ 검색 실패: {response.status_code}")
                return []
            
            # 검색 결과 HTML 저장 (디버깅용)
            debug_filename = f"denall_search_{keyword}_{int(time.time())}.html"
            with open(debug_filename, 'w', encoding='utf-8') as f:
                f.write(response.text)
            logger.info(f"검색 결과 HTML 저장: {debug_filename}")
            
            # 검색 결과 파싱
            return self._parse_search_results(response.text, keyword)
            
        except Exception as e:
            logger.error(f"❌ 검색 오류: {e}")
            return []
    
    def _parse_search_results(self, html_content, keyword):
        """검색 결과 파싱"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            products = []
            
            # 상품 목록 선택자들 (여러 가능한 패턴 시도)
            product_selectors = [
                'div.product-list', 'div.item-list', 'div.goods_list', 'div.search_result',
                'div.product-item', 'div.item', 'table tr', '.list_item',
                'div[class*="product"]', 'div[class*="item"]', 'div[class*="goods"]',
                'tr[class*="product"]', 'tr[class*="item"]'
            ]
            
            found_products = False
            for selector in product_selectors:
                product_elements = soup.select(selector)
                if product_elements and len(product_elements) > 1:  # 헤더 제외
                    logger.info(f"상품 목록 발견 (선택자: {selector}): {len(product_elements)}개")
                    found_products = True
                    
                    for i, product in enumerate(product_elements[:20]):  # 최대 20개
                        try:
                            product_info = self._extract_product_info(product, i+1)
                            if product_info:
                                products.append(product_info)
                        except Exception as e:
                            logger.warning(f"상품 {i+1} 파싱 실패: {e}")
                            continue
                    break
            
            if not found_products:
                logger.warning("상품 목록을 찾을 수 없습니다")
                # 전체 HTML에서 상품 관련 정보 찾기
                self._debug_html_structure(soup)
            
            logger.info(f"추출된 상품 수: {len(products)}")
            return products
            
        except Exception as e:
            logger.error(f"❌ 검색 결과 파싱 오류: {e}")
            return []
    
    def _extract_product_info(self, product_element, index):
        """개별 상품 정보 추출"""
        try:
            # 상품명 추출
            name = None
            name_selectors = [
                'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span',
                '.title', '.name', '.product-name', '.item-name',
                'td:nth-child(2)', 'td:nth-child(3)',
                '[class*="title"]', '[class*="name"]'
            ]
            
            for selector in name_selectors:
                name_elem = product_element.select_one(selector)
                if name_elem:
                    name = name_elem.get_text(strip=True)
                    if name and len(name) > 2:
                        break
            
            if not name:
                return None
            
            # 가격 추출
            price = 0
            price_selectors = [
                '.price', '.cost', 'strong', 'b', 'em',
                'span', 'div', '[class*="price"]', '[class*="cost"]',
                'td:nth-child(4)', 'td:nth-child(5)',
                '[class*="won"]', '[class*="원"]'
            ]
            
            for selector in price_selectors:
                price_elem = product_element.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    if price_text and any(char.isdigit() for char in price_text):
                        # 가격에서 숫자만 추출
                        price_match = re.search(r'[\d,]+', price_text)
                        if price_match:
                            price_str = price_match.group().replace(',', '')
                            try:
                                price = int(price_str)
                                break
                            except ValueError:
                                continue
            
            # 링크 추출
            link = ""
            link_elem = product_element.select_one('a')
            if link_elem and 'href' in link_elem.attrs:
                link = link_elem['href']
                if link and not link.startswith('http'):
                    link = urljoin(self.base_url, link)
            
            # 이미지 추출
            image = ""
            img_elem = product_element.select_one('img')
            if img_elem and 'src' in img_elem.attrs:
                image = img_elem['src']
                if image and not image.startswith('http'):
                    image = urljoin(self.base_url, image)
            
            product_info = {
                'name': name,
                'price': price,
                'link': link,
                'image': image,
                'source': '덴올'
            }
            
            if price > 0:
                logger.info(f"덴올 상품 {index}: {name} - {price:,}원")
            else:
                logger.info(f"덴올 상품 {index}: {name} - 가격 정보 없음")
            
            return product_info
            
        except Exception as e:
            logger.warning(f"상품 정보 추출 실패: {e}")
            return None
    
    def _debug_html_structure(self, soup):
        """HTML 구조 디버깅"""
        logger.info("=== HTML 구조 분석 ===")
        
        # 주요 div 클래스들 찾기
        div_classes = set()
        for div in soup.find_all('div', class_=True):
            div_classes.update(div.get('class', []))
        
        logger.info(f"발견된 div 클래스들: {list(div_classes)[:20]}")
        
        # 테이블 구조 확인
        tables = soup.find_all('table')
        logger.info(f"테이블 개수: {len(tables)}")
        
        for i, table in enumerate(tables[:3]):
            rows = table.find_all('tr')
            logger.info(f"테이블 {i+1}: {len(rows)}행")
            if rows:
                cols = rows[0].find_all(['td', 'th'])
                logger.info(f"  - 첫 번째 행의 열 개수: {len(cols)}")
    
    def get_session_info(self):
        """세션 정보 반환"""
        return {
            'is_logged_in': self.is_logged_in,
            'has_access_token': bool(self.access_token),
            'cookies_count': len(self.session.cookies)
        }

def test_denall_scraper():
    """덴올 스크래퍼 테스트"""
    scraper = DenallScraper()
    
    # 로그인 테스트
    username = "songynjn8"
    password = "syj@767408"
    
    if scraper.login(username, password):
        print("✅ 로그인 성공!")
        
        # 검색 테스트
        search_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in search_keywords:
            print(f"\n--- {keyword} 검색 ---")
            products = scraper.search_products(keyword)
            
            if products:
                print(f"검색 결과: {len(products)}개 상품")
                for i, product in enumerate(products[:5], 1):
                    print(f"  {i}. {product['name']} - {product['price']:,}원")
            else:
                print("검색 결과 없음")
        
        # 세션 정보 출력
        session_info = scraper.get_session_info()
        print(f"\n세션 정보: {session_info}")
    else:
        print("❌ 로그인 실패")

if __name__ == "__main__":
    test_denall_scraper() 