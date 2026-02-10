#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 개선된 스크래퍼 - 로그인 세션 재사용 및 정확한 헤더 설정
"""

import requests
import time
import json
import logging
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
import re

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('denall_improved.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DenallImprovedScraper:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://www.denall.com"
        self.mall_url = "https://mall.denall.com"
        self.software_url = "https://software.denall.com"
        
        # 정확한 헤더 설정 (실제 브라우저와 동일하게)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0'
        }
        
        # 세션에 헤더 설정
        self.session.headers.update(self.headers)
        
        # 쿠키 및 세션 관리
        self.session.verify = False
        self.session.allow_redirects = True
        
        # 로그인 상태
        self.is_logged_in = False
        self.login_data = {}
        
    def setup_session(self):
        """세션 초기 설정"""
        try:
            logger.info("덴올 세션 초기 설정 시작")
            
            # 1. 메인 페이지 접근으로 세션 초기화
            response = self.session.get(self.base_url, timeout=30)
            logger.info(f"메인 페이지 접근: {response.status_code}")
            
            # 2. 쿠키 확인
            cookies = self.session.cookies.get_dict()
            logger.info(f"초기 쿠키: {cookies}")
            
            # 3. SSO 토큰 확인
            sso_response = self.session.get(
                "https://member.denall.com/idp/api/auth/sso-token/DenJOB",
                timeout=30
            )
            logger.info(f"SSO 토큰 확인: {sso_response.status_code}")
            
            return True
            
        except Exception as e:
            logger.error(f"세션 설정 실패: {e}")
            return False
    
    def login_denall(self, username, password):
        """덴올 로그인 (개선된 버전)"""
        try:
            logger.info("덴올 로그인 시도 중...")
            
            # 1. 로그인 페이지 접근
            login_url = f"{self.mall_url}/member/login.do"
            response = self.session.get(login_url, timeout=30)
            logger.info(f"로그인 페이지 접근: {response.status_code}")
            
            if response.status_code != 200:
                logger.error("로그인 페이지 접근 실패")
                return False
            
            # 2. 로그인 폼 데이터 준비
            login_data = {
                'login_id': username,
                'login_pw': password,
                'authenticated': 'true'
            }
            
            # 3. 로그인 요청
            login_submit_url = f"{self.mall_url}/member/login.do"
            response = self.session.post(
                login_submit_url,
                data=login_data,
                timeout=30,
                allow_redirects=True
            )
            logger.info(f"로그인 요청: {response.status_code}")
            
            # 4. 로그인 성공 확인
            if response.status_code == 200:
                # 로그인 성공 여부 확인
                if 'login' not in response.url.lower() and 'logout' not in response.url.lower():
                    self.is_logged_in = True
                    self.login_data = login_data
                    logger.info("덴올 로그인 성공")
                    return True
                else:
                    logger.warning("로그인 실패 - 여전히 로그인 페이지에 있음")
                    return False
            else:
                logger.error(f"로그인 요청 실패: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"덴올 로그인 실패: {e}")
            return False
    
    def search_denall(self, material_name):
        """덴올 재료 검색 (개선된 버전)"""
        results = []
        try:
            logger.info(f"덴올 검색 시작: {material_name}")
            
            # 1. 덴올 몰 메인 페이지 접근
            mall_main_url = f"{self.mall_url}/main/main.do?method=main"
            response = self.session.get(mall_main_url, timeout=30)
            logger.info(f"덴올 몰 메인 접근: {response.status_code}")
            
            if response.status_code != 200:
                logger.error("덴올 몰 메인 접근 실패")
                return results
            
            # 2. 검색 페이지 접근
            search_url = f"{self.mall_url}/search/search.do"
            response = self.session.get(search_url, timeout=30)
            logger.info(f"검색 페이지 접근: {response.status_code}")
            
            if response.status_code != 200:
                logger.error("검색 페이지 접근 실패")
                return results
            
            # 3. 검색 요청
            search_data = {
                'search_word': material_name,
                'search_type': 'all',
                'page': 1
            }
            
            response = self.session.post(
                search_url,
                data=search_data,
                timeout=30
            )
            logger.info(f"검색 요청: {response.status_code}")
            
            if response.status_code != 200:
                logger.error("검색 요청 실패")
                return results
            
            # 4. 검색 결과 파싱
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 5. 상품 목록 찾기
            products = []
            product_selectors = [
                'div.product-item',
                'div.item',
                'li.product',
                'div.goods',
                'div.prd_item',
                'div.item_box',
                'div.product',
                'table.product-list tr',
                'table.item-list tr'
            ]
            
            for selector in product_selectors:
                products = soup.select(selector)
                if products:
                    logger.info(f"상품 컨테이너 발견: {selector} - {len(products)}개")
                    break
            
            if not products:
                logger.warning("상품을 찾을 수 없음")
                # 검색 결과 없음 메시지 확인
                no_result_selectors = [
                    'div.no-result', 'div.empty-result', 'div.search-empty',
                    'p.no-data', 'div.result-empty', 'div.no-item'
                ]
                for selector in no_result_selectors:
                    no_result = soup.select_one(selector)
                    if no_result:
                        logger.info(f"검색 결과 없음: {no_result.get_text(strip=True)}")
                        break
                return results
            
            # 6. 상품 정보 추출
            for i, product in enumerate(products[:10]):  # 최대 10개
                try:
                    # 상품명 추출
                    name = None
                    name_selectors = [
                        'h3.product-name', 'h3.name', 'h4.name', 'span.name',
                        'a.name', 'div.name', 'h3', 'h4', 'h5', 'strong', 'b'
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
                        'span.price', 'span.cost', 'div.price', 'strong.price',
                        'em.price', '.price', '.cost', 'strong', 'b', 'em'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self.extract_price(price_text)
                                if price > 0:
                                    break
                    
                    if name and price > 0:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': '덴올'
                        })
                        logger.info(f"덴올 상품 {i+1}: {name} - {price:,}원")
                    elif name:
                        results.append({
                            'name': name,
                            'price': 0,
                            'site': '덴올',
                            'note': '가격 정보 없음'
                        })
                        logger.info(f"덴올 상품 {i+1}: {name} - 가격 정보 없음")
                    
                except Exception as e:
                    logger.error(f"덴올 상품 {i+1} 파싱 실패: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"덴올 검색 실패: {e}")
            
        logger.info(f"덴올 검색 완료: {len(results)}개 결과")
        return results
    
    def extract_price(self, price_text):
        """가격 텍스트에서 숫자 추출"""
        try:
            # 숫자와 쉼표만 추출
            price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
            if price_match:
                price_str = price_match.group().replace(',', '')
                return int(price_str)
            return 0
        except:
            return 0
    
    def search_denall_alternative(self, material_name):
        """덴올 대체 검색 방법 (직접 URL 사용)"""
        results = []
        try:
            logger.info(f"덴올 대체 검색 시작: {material_name}")
            
            # 1. 직접 검색 URL 시도
            encoded_keyword = quote(material_name)
            search_url = f"{self.mall_url}/search/search.do?search_word={encoded_keyword}&search_type=all&page=1"
            
            response = self.session.get(search_url, timeout=30)
            logger.info(f"직접 검색 URL 접근: {response.status_code}")
            
            if response.status_code != 200:
                logger.error("직접 검색 URL 접근 실패")
                return results
            
            # 2. 검색 결과 파싱
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 3. 상품 목록 찾기 (더 많은 선택자)
            products = []
            product_selectors = [
                '[class*="product"]', '[class*="item"]', '[class*="goods"]',
                'div.product-item', 'div.item', 'li.product', 'div.goods',
                'div.prd_item', 'div.item_box', 'div.product',
                'table tr', 'ul li', 'div.list-item'
            ]
            
            for selector in product_selectors:
                products = soup.select(selector)
                if products:
                    logger.info(f"상품 컨테이너 발견: {selector} - {len(products)}개")
                    break
            
            if not products:
                logger.warning("상품을 찾을 수 없음")
                return results
            
            # 4. 상품 정보 추출
            for i, product in enumerate(products[:10]):
                try:
                    # 상품명 추출
                    name = None
                    name_selectors = [
                        '[class*="name"]', '[class*="title"]', '[class*="product"]',
                        'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span', 'div'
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
                        'span', 'div', 'strong', 'em', 'b', 'i'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                price = self.extract_price(price_text)
                                if price > 0:
                                    break
                    
                    if name and price > 0:
                        results.append({
                            'name': name,
                            'price': price,
                            'site': '덴올'
                        })
                        logger.info(f"덴올 상품 {i+1}: {name} - {price:,}원")
                    
                except Exception as e:
                    logger.error(f"덴올 상품 {i+1} 파싱 실패: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"덴올 대체 검색 실패: {e}")
            
        logger.info(f"덴올 대체 검색 완료: {len(results)}개 결과")
        return results
    
    def close(self):
        """세션 종료"""
        self.session.close()
        logger.info("덴올 스크래퍼 세션 종료")

def test_denall_improved():
    """개선된 덴올 스크래퍼 테스트"""
    scraper = DenallImprovedScraper()
    
    try:
        # 1. 세션 설정
        if not scraper.setup_session():
            logger.error("세션 설정 실패")
            return
        
        # 2. 로그인 (선택사항)
        # username = "your_username"
        # password = "your_password"
        # if scraper.login_denall(username, password):
        #     logger.info("로그인 성공")
        # else:
        #     logger.warning("로그인 실패 - 비로그인 상태로 진행")
        
        # 3. 검색 테스트
        test_materials = ["마스크", "글러브", "치과용"]
        
        for material in test_materials:
            logger.info(f"\n=== {material} 검색 테스트 ===")
            
            # 기본 검색 시도
            results = scraper.search_denall(material)
            if results:
                logger.info(f"기본 검색 성공: {len(results)}개 결과")
                for result in results[:3]:  # 처음 3개만 출력
                    logger.info(f"  - {result['name']}: {result['price']:,}원")
            else:
                logger.warning("기본 검색 실패 - 대체 검색 시도")
                
                # 대체 검색 시도
                results = scraper.search_denall_alternative(material)
                if results:
                    logger.info(f"대체 검색 성공: {len(results)}개 결과")
                    for result in results[:3]:
                        logger.info(f"  - {result['name']}: {result['price']:,}원")
                else:
                    logger.error("모든 검색 방법 실패")
    
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    test_denall_improved() 