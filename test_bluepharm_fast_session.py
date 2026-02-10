#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
import re

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bluepharm_fast_session_test.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

class BluepharmFastScraper:
    """블루팜코리아 빠른 requests + Session 스크래퍼"""
    
    def __init__(self):
        self.session = requests.Session()
        self.base_url = "https://bluepharmkorea.co.kr"
        
        # 빠른 요청을 위한 헤더 설정
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
        })
        
        # 쿠키 설정
        self.session.cookies.set('PHPSESSID', 'be7f4quhtvu8fs3siac4sl47bk', domain='.bluepharmkorea.co.kr')
        self.session.cookies.set('AuthCounterCOOKIEID', 'e698b719ae22353a117f6fab15bf5371', domain='.bluepharmkorea.co.kr')
        
        # 타임아웃 설정 (빠른 응답을 위해)
        self.timeout = 5
    
    def extract_price(self, price_text):
        """가격 텍스트에서 숫자 추출"""
        if not price_text:
            return 0
        
        price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
        if price_match:
            try:
                return int(price_match.group().replace(',', ''))
            except:
                return 0
        return 0
    
    def search_products_fast(self, material_name):
        """블루팜코리아 빠른 제품 검색"""
        results = []
        
        try:
            print(f"블루팜코리아 빠른 검색 시작: {material_name}")
            
            # 1. 메인 페이지 빠른 접속 (세션 초기화만)
            print("1. 메인 페이지 접속...")
            try:
                main_response = self.session.get(self.base_url, timeout=self.timeout)
                main_response.raise_for_status()
                print("✅ 메인 페이지 접속 성공")
            except Exception as e:
                print(f"⚠️ 메인 페이지 접속 실패: {e}")
                # 메인 페이지 실패해도 계속 진행
            
            # 2. 직접 검색 URL 시도 (가장 빠른 방법)
            print("2. 직접 검색 URL 시도...")
            search_urls = [
                f"{self.base_url}/?pn=product.search&search_word={quote(material_name)}",
                f"{self.base_url}/?pn=product.search.list&search_word={quote(material_name)}",
                f"{self.base_url}/?search={quote(material_name)}"
            ]
            
            for search_url in search_urls:
                try:
                    print(f"  시도: {search_url}")
                    search_response = self.session.get(search_url, timeout=self.timeout)
                    search_response.raise_for_status()
                    
                    # 검색 결과 페이지 파싱
                    soup = BeautifulSoup(search_response.text, 'html.parser')
                    
                    # 빠른 상품 목록 찾기
                    products = self.parse_products_fast(soup, material_name)
                    
                    if products:
                        results.extend(products)
                        print(f"✅ {len(products)}개 상품 발견")
                        break
                    else:
                        print("❌ 상품을 찾을 수 없음")
                        
                except Exception as e:
                    print(f"❌ 접속 실패: {e}")
                    continue
            
            # 3. POST 방식 빠른 검색 시도
            if not results:
                print("3. POST 방식 빠른 검색 시도...")
                try:
                    search_data = {
                        'pn': 'product.search',
                        'search_word': material_name,
                        'searchtype': '',
                        'errataSearch': 'Y'
                    }
                    
                    post_response = self.session.post(self.base_url, data=search_data, timeout=self.timeout)
                    post_response.raise_for_status()
                    
                    soup = BeautifulSoup(post_response.text, 'html.parser')
                    products = self.parse_products_fast(soup, material_name)
                    
                    if products:
                        results.extend(products)
                        print(f"✅ POST 검색에서 {len(products)}개 상품 발견")
                        
                except Exception as e:
                    print(f"❌ POST 검색 실패: {e}")
            
            # 결과가 없으면 기본 메시지 반환
            if not results:
                results.append({
                    'name': f'"{material_name}" 검색 결과 없음',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': '빠른 검색 결과 없음'
                })
            
        except Exception as e:
            print(f"❌ 블루팜코리아 빠른 검색 중 오류: {e}")
            results.append({
                'name': '검색 중 오류가 발생했습니다',
                'price': 0,
                'site': '블루팜코리아',
                'note': f'오류: {str(e)}'
            })
        
        return results
    
    def parse_products_fast(self, soup, material_name):
        """HTML에서 상품 정보 빠른 파싱"""
        products = []
        
        # 빠른 상품 목록 찾기 (가장 일반적인 선택자들만)
        product_selectors = [
            '.item', '.product', '.goods', '[class*="item"]', '[class*="product"]',
            'table tr', '.table tr', 'tbody tr'  # 테이블 형태
        ]
        
        all_products = []
        for selector in product_selectors:
            all_products = soup.select(selector)
            if all_products:
                print(f"상품 컨테이너 찾음: {selector} - {len(all_products)}개")
                break
        
        if all_products:
            # 상위 5개만 빠르게 파싱
            for i, product in enumerate(all_products[:5]):
                try:
                    # 빠른 상품명 추출
                    name_selectors = ['.name', '.title', 'h3', 'h4', 'a', 'strong', 'b']
                    name = ""
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                            if name and len(name) > 2:
                                break
                    
                    if name:
                        # 검색어와 일치하는지 빠르게 확인
                        if material_name.lower() in name.lower():
                            # 빠른 가격 추출
                            price = 0
                            price_selectors = ['.price', '.cost', '.amount', '.money', '.won']
                            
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
                                'note': '빠른 검색 결과'
                            })
                            print(f"상품 {i+1}: {name} - {price:,}원")
                            
                except Exception as e:
                    print(f"상품 {i+1} 파싱 실패: {e}")
                    continue
        
        return products

def test_bluepharm_fast_session():
    """블루팜코리아 빠른 requests + Session 검색 테스트"""
    try:
        print("=== 블루팜코리아 빠른 requests + Session 검색 테스트 시작 ===")
        print("⏱️  빠른 검색 모드 (타임아웃: 5초)")
        
        start_time = time.time()
        
        # 스크래퍼 초기화
        scraper = BluepharmFastScraper()
        
        # 테스트 검색어들 (하나씩만 테스트)
        test_materials = ["마스크"]  # 하나만 테스트하여 빠르게 확인
        
        for material in test_materials:
            print(f"\n--- {material} 빠른 검색 테스트 ---")
            
            # 검색 실행
            results = scraper.search_products_fast(material)
            
            if results:
                print(f"✅ {material} 검색 성공: {len(results)}개 결과")
                for i, result in enumerate(results[:3], 1):  # 상위 3개만 출력
                    price_str = f"{result['price']:,}원" if result['price'] > 0 else "가격 없음"
                    note_str = f" ({result.get('note', '')})" if result.get('note') else ""
                    print(f"  {i}. {result['name']} - {price_str}{note_str}")
            else:
                print(f"❌ {material} 검색 실패: 결과 없음")
        
        end_time = time.time()
        total_time = end_time - start_time
        
        print(f"\n=== 블루팜코리아 빠른 검색 테스트 완료 ===")
        print(f"⏱️  총 소요 시간: {total_time:.2f}초")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")
        logging.error(f"테스트 오류: {e}", exc_info=True)

if __name__ == "__main__":
    test_bluepharm_fast_session() 