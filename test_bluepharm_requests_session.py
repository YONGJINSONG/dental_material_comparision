#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
import re

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bluepharm_requests_session_test.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

class BluepharmSessionScraper:
    """블루팜코리아 requests + Session 스크래퍼"""
    
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://bluepharmkorea.co.kr"
        
        # 기본 헤더 설정
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 쿠키 설정 (제공된 정보 기반)
        self.session.cookies.set('PHPSESSID', 'be7f4quhtvu8fs3siac4sl47bk', domain='.bluepharmkorea.co.kr')
        self.session.cookies.set('AuthCounterCOOKIEID', 'e698b719ae22353a117f6fab15bf5371', domain='.bluepharmkorea.co.kr')
    
    def extract_price(self, price_text):
        """가격 텍스트에서 숫자 추출"""
        if not price_text:
            return 0
        
        # 숫자와 쉼표만 추출
        price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
        if price_match:
            try:
                return int(price_match.group().replace(',', ''))
            except:
                return 0
        return 0
    
    def search_products(self, material_name):
        """블루팜코리아 제품 검색"""
        results = []
        
        try:
            print(f"블루팜코리아 제품 검색 시작: {material_name}")
            
            # 1. 메인 페이지 접속하여 세션 초기화
            print("1. 메인 페이지 접속...")
            main_response = self.session.get(self.base_url, timeout=10)
            main_response.raise_for_status()
            
            # 메인 페이지 파싱하여 CSRF 토큰이나 폼 정보 확인
            main_soup = BeautifulSoup(main_response.text, 'html.parser')
            
            # 디버그용 HTML 저장
            with open("bluepharm_main_page.html", "w", encoding="utf-8") as f:
                f.write(main_response.text)
            print("메인 페이지 HTML 저장: bluepharm_main_page.html")
            
            # 2. 검색 폼 찾기 및 검색 실행
            print("2. 검색 폼 찾기...")
            
            # 방법 1: 직접 검색 URL 시도
            search_urls = [
                f"{self.base_url}/?pn=product.search&search_word={quote(material_name)}",
                f"{self.base_url}/?pn=product.search.list&search_word={quote(material_name)}",
                f"{self.base_url}/product/search?search_word={quote(material_name)}",
                f"{self.base_url}/search?keyword={quote(material_name)}",
                f"{self.base_url}/?search={quote(material_name)}"
            ]
            
            for search_url in search_urls:
                try:
                    print(f"검색 URL 시도: {search_url}")
                    search_response = self.session.get(search_url, timeout=10)
                    search_response.raise_for_status()
                    
                    # 검색 결과 페이지 파싱
                    soup = BeautifulSoup(search_response.text, 'html.parser')
                    
                    # 디버그용 HTML 저장
                    with open(f"bluepharm_{material_name}_search.html", "w", encoding="utf-8") as f:
                        f.write(search_response.text)
                    print(f"검색 결과 HTML 저장: bluepharm_{material_name}_search.html")
                    
                    # 상품 목록 찾기
                    products = self.parse_products(soup, material_name)
                    
                    if products:
                        results.extend(products)
                        print(f"✅ {search_url}에서 {len(products)}개 상품 발견")
                        break
                    else:
                        print(f"❌ {search_url}에서 상품을 찾을 수 없음")
                        
                except Exception as e:
                    print(f"❌ {search_url} 접속 실패: {e}")
                    continue
            
            # 방법 2: POST 방식 검색 시도
            if not results:
                print("3. POST 방식 검색 시도...")
                try:
                    # 검색 폼 데이터 준비
                    search_data = {
                        'pn': 'product.search',
                        'search_word': material_name,
                        'searchtype': '',
                        'errataSearch': 'Y'
                    }
                    
                    post_url = f"{self.base_url}/"
                    post_response = self.session.post(post_url, data=search_data, timeout=10)
                    post_response.raise_for_status()
                    
                    # POST 검색 결과 파싱
                    soup = BeautifulSoup(post_response.text, 'html.parser')
                    
                    # 디버그용 HTML 저장
                    with open(f"bluepharm_{material_name}_post_search.html", "w", encoding="utf-8") as f:
                        f.write(post_response.text)
                    print(f"POST 검색 결과 HTML 저장: bluepharm_{material_name}_post_search.html")
                    
                    # 상품 목록 찾기
                    products = self.parse_products(soup, material_name)
                    
                    if products:
                        results.extend(products)
                        print(f"✅ POST 검색에서 {len(products)}개 상품 발견")
                        
                except Exception as e:
                    print(f"❌ POST 검색 실패: {e}")
            
            # 방법 3: 카테고리별 검색 시도
            if not results:
                print("4. 카테고리별 검색 시도...")
                category_urls = [
                    f"{self.base_url}/?pn=product.list&category=001",
                    f"{self.base_url}/?pn=product.list&category=002",
                    f"{self.base_url}/?pn=product.list&category=003"
                ]
                
                for category_url in category_urls:
                    try:
                        category_response = self.session.get(category_url, timeout=10)
                        category_response.raise_for_status()
                        
                        soup = BeautifulSoup(category_response.text, 'html.parser')
                        products = self.parse_products(soup, material_name)
                        
                        if products:
                            results.extend(products)
                            print(f"✅ 카테고리 검색에서 {len(products)}개 상품 발견")
                            break
                            
                    except Exception as e:
                        print(f"❌ 카테고리 검색 실패: {e}")
                        continue
            
            # 결과가 없으면 기본 메시지 반환
            if not results:
                results.append({
                    'name': f'"{material_name}" 검색 결과 없음',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': 'requests + Session 검색 결과 없음'
                })
            
        except Exception as e:
            print(f"❌ 블루팜코리아 검색 중 오류: {e}")
            results.append({
                'name': '검색 중 오류가 발생했습니다',
                'price': 0,
                'site': '블루팜코리아',
                'note': f'오류: {str(e)}'
            })
        
        return results
    
    def parse_products(self, soup, material_name):
        """HTML에서 상품 정보 파싱"""
        products = []
        
        # 상품 목록 찾기 (다양한 선택자 시도)
        product_selectors = [
            '.item', '.product', '.goods', '[class*="item"]', '[class*="product"]',
            'li[class*="item"]', 'div[class*="item"]', '.product-item', '.item-display',
            '.list-item', '.goods-item', 'div[class*="goods"]', 'li[class*="goods"]',
            'table tr', '.table tr', 'tbody tr'  # 테이블 형태일 수도 있음
        ]
        
        all_products = []
        for selector in product_selectors:
            all_products = soup.select(selector)
            if all_products:
                print(f"상품 컨테이너 찾음: {selector} - {len(all_products)}개")
                break
        
        if all_products:
            for i, product in enumerate(all_products[:10]):
                try:
                    # 상품명 추출
                    name_selectors = [
                        '.name', '.title', 'h3', 'h4', 'a', 'strong', 'b',
                        'td:nth-child(2)', 'td:nth-child(1)', '.text', '.product-name'
                    ]
                    
                    name = ""
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                break
                    
                    if name:
                        # 잘못된 상품명 필터링
                        invalid_names = [
                            '더보기', '상세보기', '구매하기', '장바구니 담기', '바로가기',
                            '검색', '로그인', '회원가입', '장바구니', '주문조회',
                            '문의 제목', '문의 내용', '첨부파일', '닫기', '확인',
                            '취소', '이전', '다음', '처음', '마지막', '페이지',
                            '개', '원', '수량', '가격', '상품', '제품', '품목'
                        ]
                        
                        is_invalid = False
                        for invalid in invalid_names:
                            if invalid in name or name == invalid:
                                is_invalid = True
                                break
                        
                        # 숫자만으로 구성된 이름도 제외
                        if name.isdigit() or name.replace(',', '').replace('.', '').isdigit():
                            is_invalid = True
                        
                        if not is_invalid:
                            # 검색어와 일치하는지 확인
                            if material_name.lower() in name.lower():
                                # 가격 추출
                                price = 0
                                price_selectors = [
                                    '.price', '.cost', '.amount', '.money', '.won',
                                    'td:nth-child(3)', 'td:nth-child(4)', '.text-right',
                                    'span[class*="price"]', 'div[class*="price"]'
                                ]
                                
                                for price_selector in price_selectors:
                                    price_elem = product.select_one(price_selector)
                                    if price_elem:
                                        price_text = price_elem.get_text(strip=True)
                                        if price_text and any(char.isdigit() for char in price_text):
                                            price = self.extract_price(price_text)
                                            break
                                
                                products.append({
                                    'name': name,
                                    'price': price,
                                    'site': '블루팜코리아',
                                    'note': 'requests + Session 검색 결과'
                                })
                                print(f"블루팜코리아 상품 {i+1}: {name} - {price:,}원")
                                
                except Exception as e:
                    print(f"블루팜코리아 상품 {i+1} 파싱 실패: {e}")
                    continue
        
        return products

def test_bluepharm_requests_session():
    """블루팜코리아 requests + Session 검색 테스트"""
    try:
        print("=== 블루팜코리아 requests + Session 검색 테스트 시작 ===")
        
        # 스크래퍼 초기화
        scraper = BluepharmSessionScraper()
        
        # 테스트 검색어들
        test_materials = ["마스크", "글러브", "치과용"]
        
        for material in test_materials:
            print(f"\n--- {material} requests + Session 검색 테스트 ---")
            
            # 검색 실행
            results = scraper.search_products(material)
            
            if results:
                print(f"✅ {material} 검색 성공: {len(results)}개 결과")
                for i, result in enumerate(results[:5], 1):
                    price_str = f"{result['price']:,}원" if result['price'] > 0 else "가격 없음"
                    note_str = f" ({result.get('note', '')})" if result.get('note') else ""
                    print(f"  {i}. {result['name']} - {price_str}{note_str}")
            else:
                print(f"❌ {material} 검색 실패: 결과 없음")
            
            time.sleep(1)  # 검색 간격
        
        print("\n=== 블루팜코리아 requests + Session 검색 테스트 완료 ===")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")
        logging.error(f"테스트 오류: {e}", exc_info=True)

if __name__ == "__main__":
    test_bluepharm_requests_session() 