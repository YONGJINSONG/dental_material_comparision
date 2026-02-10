#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 API 기반 접근 방법 시도
"""

import requests
from bs4 import BeautifulSoup
import time
import re
import json

class BluepharmAPIScraper:
    def __init__(self):
        """블루팜코리아 API 스크래퍼 초기화"""
        self.session = requests.Session()
        self.setup_session()
        
    def setup_session(self):
        """세션 설정"""
        # 기본 헤더 설정
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 쿠키 설정 (사용자가 제공한 쿠키값)
        self.session.cookies.set('PHPSESSID', '17jr7cplf71hlv7o2cfhjtkdr7', domain='bluepharmkorea.co.kr')
        
    def try_direct_search_api(self, keyword):
        """직접 검색 API 시도"""
        results = []
        
        try:
            print(f"=== 블루팜코리아 API 검색 시도: {keyword} ===")
            
            # 1. 메인 페이지 접속하여 세션 초기화
            print("1. 메인 페이지 접속...")
            main_response = self.session.get("https://bluepharmkorea.co.kr/", timeout=10)
            print(f"   메인 페이지 상태: {main_response.status_code}")
            
            # 2. 다양한 검색 URL 패턴 시도
            search_patterns = [
                f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={keyword}",
                f"https://bluepharmkorea.co.kr/search.php?keyword={keyword}",
                f"https://bluepharmkorea.co.kr/product/search.php?keyword={keyword}",
                f"https://bluepharmkorea.co.kr/product/list.php?keyword={keyword}",
                f"https://bluepharmkorea.co.kr/?search={keyword}",
                f"https://bluepharmkorea.co.kr/product/?search={keyword}",
                f"https://bluepharmkorea.co.kr/search/?q={keyword}",
                f"https://bluepharmkorea.co.kr/product/search/?q={keyword}",
                f"https://bluepharmkorea.co.kr/api/search?keyword={keyword}",
                f"https://bluepharmkorea.co.kr/ajax/search.php?keyword={keyword}",
            ]
            
            for i, search_url in enumerate(search_patterns, 1):
                try:
                    print(f"2.{i}. 검색 URL 시도: {search_url}")
                    
                    response = self.session.get(search_url, timeout=10)
                    print(f"   상태 코드: {response.status_code}")
                    
                    if response.status_code == 200:
                        # 응답 내용 확인
                        content = response.text
                        
                        if "로그인이 필요한 서비스" in content:
                            print("   → 로그인 필요 메시지 발견")
                            continue
                        
                        if "검색 결과" in content or "상품" in content or "product" in content.lower():
                            print("   → 검색 결과 페이지 발견!")
                            
                            # HTML 파싱
                            soup = BeautifulSoup(content, 'html.parser')
                            
                            # 상품 정보 추출
                            products = self.extract_products_from_html(soup)
                            
                            if products:
                                results.extend(products)
                                print(f"   → {len(products)}개 상품 발견")
                                break
                            else:
                                print("   → 상품 정보 추출 실패")
                        else:
                            print("   → 검색 결과 페이지가 아님")
                    else:
                        print(f"   → HTTP 오류: {response.status_code}")
                        
                except Exception as e:
                    print(f"   → 오류: {e}")
                    continue
            
            # 3. JSON API 시도
            if not results:
                print("3. JSON API 시도...")
                json_apis = [
                    f"https://bluepharmkorea.co.kr/api/products?search={keyword}",
                    f"https://bluepharmkorea.co.kr/ajax/products.php?keyword={keyword}",
                    f"https://bluepharmkorea.co.kr/api/search?q={keyword}",
                ]
                
                for api_url in json_apis:
                    try:
                        print(f"   JSON API 시도: {api_url}")
                        
                        response = self.session.get(api_url, timeout=10)
                        
                        if response.status_code == 200:
                            try:
                                data = response.json()
                                print(f"   JSON 응답: {type(data)}")
                                
                                # JSON에서 상품 정보 추출
                                products = self.extract_products_from_json(data)
                                
                                if products:
                                    results.extend(products)
                                    print(f"   → {len(products)}개 상품 발견")
                                    break
                                    
                            except json.JSONDecodeError:
                                print("   → JSON 파싱 실패")
                                
                    except Exception as e:
                        print(f"   → JSON API 오류: {e}")
                        continue
            
            # 4. 결과가 없으면 기본 메시지 추가
            if not results:
                results.append({
                    'name': '블루팜코리아 검색 실패',
                    'price': 0,
                    'site': '블루팜코리아',
                    'note': 'API 접근이 차단되었거나 로그인이 필요합니다.'
                })
            
        except Exception as e:
            print(f"❌ 블루팜코리아 API 검색 중 오류: {e}")
            results.append({
                'name': '블루팜코리아 오류',
                'price': 0,
                'site': '블루팜코리아',
                'note': f'오류: {str(e)}'
            })
        
        return results
    
    def extract_products_from_html(self, soup):
        """HTML에서 상품 정보 추출"""
        products = []
        
        try:
            # 다양한 상품 컨테이너 선택자
            container_selectors = [
                'div.item', 'div.product', 'div.goods', 'div.product-item',
                'li.item', 'li.product', 'li.goods',
                'tr.item', 'tr.product', 'tr.goods',
                '[class*="item"]', '[class*="product"]', '[class*="goods"]',
                'table tr', 'ul li', 'ol li'
            ]
            
            containers = []
            for selector in container_selectors:
                containers = soup.select(selector)
                if containers:
                    print(f"   상품 컨테이너 발견: {selector} - {len(containers)}개")
                    break
            
            if not containers:
                print("   상품 컨테이너를 찾을 수 없음")
                return products
            
            # 상품 정보 추출
            for i, container in enumerate(containers[:10]):
                try:
                    # 상품명 추출
                    name = self.extract_product_name(container)
                    
                    # 가격 추출
                    price = self.extract_product_price(container)
                    
                    # 링크 추출
                    link = self.extract_product_link(container)
                    
                    if name and len(name) > 2:
                        products.append({
                            'name': name,
                            'price': price,
                            'site': '블루팜코리아',
                            'link': link
                        })
                        print(f"   상품 {i+1}: {name} - {price:,}원")
                
                except Exception as e:
                    print(f"   상품 {i+1} 파싱 실패: {e}")
                    continue
            
        except Exception as e:
            print(f"HTML 파싱 오류: {e}")
        
        return products
    
    def extract_products_from_json(self, data):
        """JSON에서 상품 정보 추출"""
        products = []
        
        try:
            # JSON 구조에 따라 상품 정보 추출
            if isinstance(data, dict):
                # 상품 리스트가 있는 키 찾기
                product_keys = ['products', 'items', 'data', 'list', 'result']
                
                for key in product_keys:
                    if key in data and isinstance(data[key], list):
                        product_list = data[key]
                        break
                else:
                    # 최상위가 리스트인 경우
                    if isinstance(data, list):
                        product_list = data
                    else:
                        print("   JSON에서 상품 리스트를 찾을 수 없음")
                        return products
                
                # 상품 정보 추출
                for item in product_list[:10]:
                    try:
                        if isinstance(item, dict):
                            name = item.get('name') or item.get('title') or item.get('product_name')
                            price = item.get('price') or item.get('cost') or 0
                            link = item.get('link') or item.get('url') or ""
                            
                            if name:
                                products.append({
                                    'name': name,
                                    'price': int(price) if price else 0,
                                    'site': '블루팜코리아',
                                    'link': link
                                })
                    
                    except Exception as e:
                        print(f"   JSON 상품 파싱 실패: {e}")
                        continue
            
        except Exception as e:
            print(f"JSON 파싱 오류: {e}")
        
        return products
    
    def extract_product_name(self, container):
        """상품명 추출"""
        name_selectors = [
            'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span',
            '.title', '.name', '.product-name', '.item-name',
            '[class*="title"]', '[class*="name"]'
        ]
        
        for selector in name_selectors:
            name_elem = container.select_one(selector)
            if name_elem:
                name = name_elem.get_text(strip=True)
                if name and len(name) > 2:
                    return name
        
        return None
    
    def extract_product_price(self, container):
        """상품 가격 추출"""
        price_selectors = [
            '.price', '.cost', 'strong', 'b', 'em',
            'span', 'div', '[class*="price"]', '[class*="cost"]'
        ]
        
        for selector in price_selectors:
            price_elem = container.select_one(selector)
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                if price_text and any(char.isdigit() for char in price_text):
                    return self._extract_price(price_text)
        
        return 0
    
    def extract_product_link(self, container):
        """상품 링크 추출"""
        link_elem = container.select_one('a')
        if link_elem and 'href' in link_elem.attrs:
            link = link_elem['href']
            if link and not link.startswith('http'):
                link = "https://bluepharmkorea.co.kr" + link
            return link
        return ""
    
    def _extract_price(self, price_text):
        """가격 텍스트에서 숫자 추출"""
        try:
            if not price_text:
                return 0
            
            # 다양한 가격 형식 처리
            text = price_text.replace(',', '').replace(' ', '')
            text = re.sub(r'[원|won|₩|\\]', '', text, flags=re.IGNORECASE)
            
            # 숫자만 추출
            price_match = re.search(r'[\d,]+', text)
            if price_match:
                price_str = price_match.group().replace(',', '')
                if price_str.isdigit():
                    price = int(price_str)
                    if 1 <= price <= 100000000:
                        return price
            
            return 0
        except:
            return 0

def main():
    """메인 실행 함수"""
    print("=== 블루팜코리아 API 기반 접근 시도 ===")
    
    scraper = BluepharmAPIScraper()
    
    try:
        test_keyword = "마스크"
        results = scraper.try_direct_search_api(test_keyword)
        
        print(f"\n=== 검색 결과 ({len(results)}개) ===")
        for i, result in enumerate(results, 1):
            name = result.get('name', '이름 없음')
            price = result.get('price', 0)
            note = result.get('note', '')
            print(f"{i}. {name} - {price:,}원 {note}")
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")

if __name__ == "__main__":
    main() 