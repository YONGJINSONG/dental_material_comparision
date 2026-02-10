#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 완전한 스크래퍼 - 로그인 포함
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
        logging.FileHandler('denall_with_login.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DenallCompleteScraper:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://www.denall.com"
        self.mall_url = "https://mall.denall.com"
        
        # 정확한 헤더 설정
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
        
        self.session.headers.update(self.headers)
        self.session.verify = False
        self.session.allow_redirects = True
        
        # 로그인 상태
        self.is_logged_in = False
        
    def setup_session(self):
        """세션 초기 설정"""
        try:
            logger.info("덴올 세션 초기 설정 시작")
            
            # 1. 메인 페이지 접근
            response = self.session.get(self.base_url, timeout=30)
            logger.info(f"메인 페이지 접근: {response.status_code}")
            
            # 2. 덴올 몰 메인 페이지 접근
            mall_main_url = f"{self.mall_url}/main/main.do?method=main"
            response = self.session.get(mall_main_url, timeout=30)
            logger.info(f"덴올 몰 메인 접근: {response.status_code}")
            
            # 3. 쿠키 확인
            cookies = self.session.cookies.get_dict()
            logger.info(f"초기 쿠키: {cookies}")
            
            return True
            
        except Exception as e:
            logger.error(f"세션 설정 실패: {e}")
            return False
    
    def login_denall(self, username, password):
        """덴올 로그인 (완전한 버전)"""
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
                'authenticated': 'true',
                'return_url': '/main/main.do?method=main'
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
                    logger.info("덴올 로그인 성공")
                    
                    # 로그인 후 메인 페이지 접근
                    main_response = self.session.get(f"{self.mall_url}/main/main.do?method=main", timeout=30)
                    logger.info(f"로그인 후 메인 페이지: {main_response.status_code}")
                    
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
    
    def check_login_status(self):
        """로그인 상태 확인"""
        try:
            # 메인 페이지 접근하여 로그인 상태 확인
            response = self.session.get(f"{self.mall_url}/main/main.do?method=main", timeout=30)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 로그인 관련 텍스트 확인
                page_text = soup.get_text()
                
                if '로그인' in page_text and '로그아웃' not in page_text:
                    self.is_logged_in = False
                    logger.info("로그인 상태: 비로그인")
                    return False
                elif '로그아웃' in page_text:
                    self.is_logged_in = True
                    logger.info("로그인 상태: 로그인됨")
                    return True
                else:
                    # 쿠키로 확인
                    cookies = self.session.cookies.get_dict()
                    if any('login' in key.lower() or 'session' in key.lower() for key in cookies.keys()):
                        self.is_logged_in = True
                        logger.info("로그인 상태: 쿠키로 확인됨")
                        return True
                    else:
                        self.is_logged_in = False
                        logger.info("로그인 상태: 쿠키로 확인 안됨")
                        return False
            
            return False
            
        except Exception as e:
            logger.error(f"로그인 상태 확인 실패: {e}")
            return False
    
    def search_denall(self, material_name):
        """덴올 재료 검색 (로그인 필요)"""
        results = []
        try:
            logger.info(f"덴올 검색 시작: {material_name}")
            
            # 1. 로그인 상태 확인
            if not self.is_logged_in:
                if not self.check_login_status():
                    logger.error("로그인이 필요합니다")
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
                'page': 1,
                'sort': 'new'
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
            
            # 4. 검색 결과 확인
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 로그인 필요 메시지 확인
            page_text = soup.get_text()
            if "로그인 후 이용 가능" in page_text or "로그인 후 이용해 주세요" in page_text:
                logger.error("로그인이 필요합니다")
                self.is_logged_in = False
                return results
            
            # 5. 상품 목록 찾기
            products = []
            product_selectors = [
                'div.product-item', 'div.item', 'li.product', 'div.goods',
                'div.prd_item', 'div.item_box', 'div.product',
                'table.product-list tr', 'table.item-list tr',
                'div.list-item', 'div.search-item', 'div.result-item'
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
                        'a.name', 'div.name', 'h3', 'h4', 'h5', 'strong', 'b',
                        'a', 'span', 'div'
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
                        'em.price', '.price', '.cost', 'strong', 'b', 'em',
                        'span', 'div'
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
    
    def close(self):
        """세션 종료"""
        self.session.close()
        logger.info("덴올 스크래퍼 세션 종료")

def test_denall_with_login():
    """로그인 포함 덴올 스크래퍼 테스트"""
    scraper = DenallCompleteScraper()
    
    try:
        # 1. 세션 설정
        if not scraper.setup_session():
            logger.error("세션 설정 실패")
            return
        
        # 2. 로그인 (실제 계정 정보 필요)
        username = input("덴올 아이디를 입력하세요: ")
        password = input("덴올 비밀번호를 입력하세요: ")
        
        if scraper.login_denall(username, password):
            logger.info("로그인 성공")
            
            # 3. 검색 테스트
            test_materials = ["마스크", "글러브", "치과용"]
            
            for material in test_materials:
                logger.info(f"\n=== {material} 검색 테스트 ===")
                
                results = scraper.search_denall(material)
                if results:
                    logger.info(f"검색 성공: {len(results)}개 결과")
                    for result in results[:3]:  # 처음 3개만 출력
                        logger.info(f"  - {result['name']}: {result['price']:,}원")
                else:
                    logger.warning("검색 결과 없음")
        else:
            logger.error("로그인 실패")
    
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
    
    finally:
        scraper.close()

def test_denall_without_login():
    """비로그인 상태 테스트"""
    scraper = DenallCompleteScraper()
    
    try:
        # 1. 세션 설정
        if not scraper.setup_session():
            logger.error("세션 설정 실패")
            return
        
        # 2. 로그인 상태 확인
        if scraper.check_login_status():
            logger.info("이미 로그인된 상태")
        else:
            logger.info("비로그인 상태")
        
        # 3. 검색 시도 (실패할 것으로 예상)
        test_materials = ["마스크"]
        
        for material in test_materials:
            logger.info(f"\n=== {material} 검색 테스트 (비로그인) ===")
            
            results = scraper.search_denall(material)
            if results:
                logger.info(f"예상과 다르게 검색 성공: {len(results)}개 결과")
            else:
                logger.info("예상대로 검색 실패 (로그인 필요)")
    
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    print("덴올 스크래퍼 테스트")
    print("1. 로그인 포함 테스트")
    print("2. 비로그인 테스트")
    
    choice = input("선택하세요 (1 또는 2): ")
    
    if choice == "1":
        test_denall_with_login()
    elif choice == "2":
        test_denall_without_login()
    else:
        print("잘못된 선택입니다.") 