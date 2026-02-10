#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 전용 초고속 스크래퍼
최대한 빠른 검색을 위해 최적화된 버전 (쿠키 로그인 지원)
"""

import requests
from bs4 import BeautifulSoup
import time
import logging
from urllib.parse import quote
import os
import json
import re

class MedicommallUltraFastScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 로깅 설정
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # 쿠키 로드
        self.cookies = self._load_cookies()
        if self.cookies.get('medicommall_gd5sessid'):
            self.session.cookies.set('GD5SESSID', self.cookies['medicommall_gd5sessid'], domain='.medicommall.co.kr')
            self.logger.info("메디컴몰 쿠키 로드됨")
    
    def _load_cookies(self):
        """쿠키 설정 로드"""
        try:
            if os.path.exists('cookie_settings.json'):
                with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.warning(f"쿠키 로드 실패: {e}")
        return {}
    
    def search_material(self, material_name):
        """메디컴몰 초고속 검색 (쿠키 로그인 지원)"""
        start_time = time.time()
        results = []
        
        try:
            self.logger.info(f"메디컴몰 초고속 검색 시작: {material_name}")
            
            # 1. 먼저 메인 페이지 접근하여 세션 확인
            try:
                main_response = self.session.get("https://www.medicommall.co.kr/", timeout=5)
                if main_response.status_code == 200:
                    self.logger.info("메디컴몰 메인 페이지 접근 성공")
            except Exception as e:
                self.logger.warning(f"메디컴몰 메인 페이지 접근 실패: {e}")
            
            # 2. 여러 검색 URL 패턴 시도
            search_urls = [
                f"https://www.medicommall.co.kr/search?keyword={quote(material_name)}",
                f"https://www.medicommall.co.kr/product/search?keyword={quote(material_name)}",
                f"https://www.medicommall.co.kr/?search={quote(material_name)}",
                f"https://www.medicommall.co.kr/product/list?keyword={quote(material_name)}",
                f"https://www.medicommall.co.kr/goods/list?keyword={quote(material_name)}"
            ]
            
            response = None
            for search_url in search_urls:
                try:
                    self.logger.info(f"메디컴몰 URL 시도: {search_url}")
                    response = self.session.get(search_url, timeout=5)
                    if response.status_code == 200:
                        self.logger.info(f"메디컴몰 성공한 URL: {search_url}")
                        break
                except Exception as e:
                    self.logger.warning(f"메디컴몰 URL 실패: {search_url} - {e}")
                    continue
            
            if not response or response.status_code != 200:
                self.logger.warning(f"메디컴몰 모든 URL 실패")
                return self._get_default_result(material_name)
            
            # 3. 빠른 파싱 (lxml 파서 사용)
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 4. 로그인 필요 여부 확인
            page_text = response.text.lower()
            if "로그인이 필요한 서비스" in page_text or "로그인" in page_text and "필요" in page_text:
                self.logger.warning("메디컴몰: 로그인이 필요한 서비스입니다.")
                return self._get_default_result(material_name)
            
            # 5. 상품 목록 찾기 (메디컴몰 실제 구조에 맞게 수정)
            products = []
            product_selectors = [
                '.item-display .list li',  # 메디컴몰 실제 구조
                '.item-display li',
                '.list li',
                'li[style*="width:25%"]',  # 메디컴몰 상품 li
                '.item', '.product', '.goods', '.product-item',
                'li[class*="item"]', 'div[class*="item"]', 'div[class*="product"]',
                '.list-item', '.goods-item', 'div[class*="goods"]',
                'tr[bgcolor="#FFFFFF"]', 'tr[class*="item"]', 'tr[class*="product"]',
                '.product-list li', '.search-result li',
                'div[class*="list"]', 'li[class*="list"]',
                'div[class*="search"]', 'li[class*="search"]',
                'table tr', 'tbody tr', 'tr',
                'div[class*="result"]', 'li[class*="result"]',
                'div[class*="box"]', 'li[class*="box"]'
            ]
            
            for selector in product_selectors:
                products = soup.select(selector)
                if products and len(products) > 1:  # 최소 2개 이상
                    self.logger.info(f"메디컴몰 상품 컨테이너 찾음: {selector} - {len(products)}개")
                    break
            
            # 6. 상위 20개 처리 (더 많은 결과)
            if products:
                for i, product in enumerate(products[:20]):  # 15개에서 20개로 증가
                    try:
                        # 메디컴몰 실제 구조에 맞는 상품명 추출
                        name_elem = None
                        name_selectors = [
                            '.txt strong',  # 메디컴몰 실제 구조
                            '.txt a strong',
                            'strong',
                            '.name', '.title', 'h3', 'h4', 'a', 
                            '[class*="name"]', '[class*="title"]', 'td',
                            '.product-name', '.item-name',
                            'span', 'div', 'p', 'b', 'em', 'i'
                        ]
                        
                        for name_selector in name_selectors:
                            name_elem = product.select_one(name_selector)
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                                if name and len(name) > 2:
                                    break
                        
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                # 빠른 필터링 (더 관대하게)
                                invalid_names = [
                                    '더보기', '상세보기', '구매하기', '장바구니 담기',
                                    '검색', '로그인', '회원가입', '장바구니', '주문조회',
                                    '닫기', '확인', '취소', '이전', '다음', '처음', '마지막',
                                    '개', '원', '수량', '가격', '상품', '제품', '품목',
                                    '제조사', '제조사 :', '제조사:', '제조사 : ',
                                    '실시간', 'ai', '챗봇', '상담', '바로가기', 'pc',
                                    '모바일', '카카오톡', '전화', '문의', '주문', '배송',
                                    '조회', '확인', 'qr코드', '스캔', '온라인', '게시판',
                                    '문의 글', '답변', '순차', '파일찾기', '추가', '등록',
                                    '완료', '영업시간', '담당자', '답변이', '지연', '양해',
                                    '카카오', '상담챗', '응대', '감사', '문의내역', '처음',
                                    'item', 'series', 'series item', '회원가입 후 구매가능'
                                ]
                                
                                is_invalid = any(invalid in name.lower() or name.lower() == invalid for invalid in invalid_names)
                                
                                if not is_invalid and not (name.isdigit() or name.replace(',', '').replace('.', '').isdigit()):
                                    # 제조사 정보 제거
                                    if name.startswith('제조사 :') or name.startswith('제조사:'):
                                        name = name.split('\n', 1)[-1].strip()
                                    
                                    # 가격 추출 시도 (메디컴몰 실제 구조)
                                    price = 0
                                    note = '가격 정보 없음'
                                    price_selectors = [
                                        '.price .cost strong',  # 메디컴몰 실제 구조
                                        '.price strong',
                                        '.cost strong',
                                        '.price', '.cost', '.amount', '.won',
                                        'span[class*="price"]', 'span[class*="cost"]', 'span[class*="amount"]',
                                        '.product-price', '.item-price', 'td',
                                        '.txt', '.price-txt',
                                        'span', 'div', 'strong', 'b', 'em', 'i'
                                    ]
                                    
                                    for price_selector in price_selectors:
                                        price_elem = product.select_one(price_selector)
                                        if price_elem:
                                            price_text = price_elem.get_text(strip=True)
                                            
                                            # "회원가입 후 구매가능" 메시지 확인
                                            if "회원가입 후 구매가능" in price_text:
                                                price = 0
                                                note = "로그인 필요/권한 없음"
                                                break
                                            
                                            # 숫자만 추출 (더 관대하게)
                                            price_match = re.search(r'[\d,]+', price_text)
                                            if price_match and len(price_match.group()) >= 2:  # 최소 2자리 숫자
                                                try:
                                                    price = int(price_match.group().replace(',', ''))
                                                    if price > 0:
                                                        note = '검색 성공'
                                                        break
                                                except:
                                                    continue
                                    
                                    # 링크 추출
                                    link = ""
                                    link_elem = product.select_one('a[href*="goods_view"]')
                                    if link_elem:
                                        link = link_elem.get('href')
                                        if link.startswith('../'):
                                            link = f"https://www.medicommall.co.kr{link[2:]}"
                                        elif link.startswith('/'):
                                            link = f"https://www.medicommall.co.kr{link}"
                                        elif not link.startswith('http'):
                                            link = f"https://www.medicommall.co.kr/{link}"
                                    else:
                                        # 링크가 없는 경우 검색 결과 페이지 링크 제공
                                        link = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={quote(material_name)}"
                                    
                                    results.append({
                                        'name': name,
                                        'price': price,
                                        'site': '메디컴몰',
                                        'note': note,
                                        'link': link
                                    })
                                    self.logger.info(f"메디컴몰 상품 {i+1}: {name} - {price:,}원")
                    except Exception as e:
                        self.logger.warning(f"메디컴몰 상품 {i+1} 파싱 실패: {e}")
                        continue
            
            # 7. 결과가 없으면 빠른 대체 방법
            if not results:
                self.logger.info("메디컴몰 빠른 대체 검색 시도")
                name_elements = soup.select('[class*="name"], [class*="title"], h3, h4, a, .txt strong, span, div, p, b, em, i')
                for i, name_elem in enumerate(name_elements[:15]):  # 10개에서 15개로 증가
                    try:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            # 제조사 정보 제거
                            if name.startswith('제조사 :') or name.startswith('제조사:'):
                                name = name.split('\n', 1)[-1].strip()
                            
                            results.append({
                                'name': name,
                                'price': 0,
                                'site': '메디컴몰',
                                'note': '빠른 검색 결과'
                            })
                            self.logger.info(f"메디컴몰 빠른 상품 {i+1}: {name}")
                    except:
                        continue
            
            # 8. 최종 대체 방법 (모든 텍스트 요소에서 찾기)
            if not results:
                self.logger.info("메디컴몰 최종 대체 파싱 시도")
                text_elements = soup.find_all(['span', 'div', 'p', 'strong', 'b', 'em', 'i', 'a'])
                for i, elem in enumerate(text_elements[:50]):  # 상위 50개만
                    try:
                        text = elem.get_text(strip=True)
                        if text and len(text) > 3 and len(text) < 100:  # 적절한 길이
                            # 숫자나 특수문자만 있는 경우 제외
                            if not text.isdigit() and not text.replace(',', '').replace('.', '').isdigit():
                                # 제조사 정보 제거
                                if text.startswith('제조사 :') or text.startswith('제조사:'):
                                    text = text.split('\n', 1)[-1].strip()
                                
                                results.append({
                                    'name': text,
                                    'price': 0,
                                    'site': '메디컴몰',
                                    'note': f'최종 대체 파싱 {i+1}'
                                })
                                self.logger.info(f"메디컴몰 최종 대체 상품 {i+1}: {text}")
                                
                                if len(results) >= 5:  # 최대 5개까지만
                                    break
                    except:
                        continue
            
            # 9. 최종 결과
            if not results:
                results = self._get_default_result(material_name)
                        
        except Exception as e:
            self.logger.error(f"메디컴몰 초고속 검색 실패: {e}")
            results = [{
                'name': '검색 중 오류가 발생했습니다',
                'price': 0,
                'site': '메디컴몰',
                'note': f'오류: {str(e)}'
            }]
        
        search_time = time.time() - start_time
        self.logger.info(f"메디컴몰 초고속 검색 완료: {len(results)}개 결과, {search_time:.2f}초")
        return results
    
    def _get_default_result(self, material_name):
        """기본 결과 반환"""
        return [{
            'name': '로그인이 필요한 서비스',
            'price': 0,
            'site': '메디컴몰',
            'note': '메디컴몰은 로그인이 필요한 서비스입니다.'
        }]

def test_medicommall_speed():
    """메디컴몰 속도 테스트"""
    scraper = MedicommallUltraFastScraper()
    
    test_materials = ['글러브', '마스크', '치과용']
    
    for material in test_materials:
        print(f"\n=== {material} 검색 테스트 ===")
        start_time = time.time()
        results = scraper.search_material(material)
        end_time = time.time()
        
        print(f"검색 시간: {end_time - start_time:.2f}초")
        print(f"결과 수: {len(results)}")
        for result in results:
            print(f"  - {result['name']} ({result['price']:,}원) - {result['note']}")

if __name__ == "__main__":
    test_medicommall_speed() 