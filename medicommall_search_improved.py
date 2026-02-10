#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
메디컴몰 검색 정확도 개선 스크래퍼
마스크 검색 시 실제 마스크 관련 상품만 추출하도록 개선
"""

import requests
from bs4 import BeautifulSoup
import time
import logging
from urllib.parse import quote
import os
import json
import re

class MedicommallSearchImprovedScraper:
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
            self.logger.info("메디컴몰 쿠키 로그인 성공")
    
    def _load_cookies(self):
        """쿠키 설정 로드"""
        try:
            if os.path.exists('cookie_settings.json'):
                with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.warning(f"쿠키 로드 실패: {e}")
        return {}
    
    def search_improved(self, material_name):
        """개선된 검색 (정확도 향상)"""
        start_time = time.time()
        try:
            self.logger.info(f"메디컴몰 개선된 검색 시작: {material_name}")
            
            # 1. 쿠키 상태 확인 및 로그인 상태 점검
            if self.cookies.get('medicommall_gd5sessid'):
                self.logger.info("메디컴몰 로그인 쿠키 발견, 상태 확인 중...")
                if self._check_and_refresh_cookies():
                    self.logger.info("메디컴몰 로그인 상태 정상, 가격 추출 가능")
                else:
                    self.logger.warning("메디컴몰 로그인 쿠키가 만료되었습니다. 가격 추출이 제한적일 수 있습니다.")
            else:
                self.logger.warning("메디컴몰 로그인 쿠키가 없습니다. 가격 추출이 제한적일 수 있습니다.")
            
            # 2. 메인 페이지 접근
            if not self._access_main_page():
                return []
            
            # 3. 검색어 매핑 (글러브 -> 장갑)
            search_keywords = [material_name]
            if material_name == "글러브":
                search_keywords = ["글러브", "장갑"]  # 글러브 검색 실패 시 장갑으로 재시도
                self.logger.info(f"메디컴몰: '글러브' 검색 시 '장갑' 키워드도 함께 시도")
            
            # 4. 다양한 검색 URL 시도
            search_urls = [
                f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={quote(material_name)}&recentCount=10",
                f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={quote(material_name)}",
                f"https://www.medicommall.co.kr/goods/goods_search.php?searchtype=goodsNm&keyword={quote(material_name)}",
                f"https://www.medicommall.co.kr/goods/goods_search.php?searchtype=goodsNm&keyword={quote(material_name)}&recentCount=10"
            ]
            
            results = []
            
            # 5. 각 검색어에 대해 시도
            for search_keyword in search_keywords:
                self.logger.info(f"메디컴몰 검색어 시도: {search_keyword}")
                
                for i, base_url in enumerate(search_urls):
                    # URL에서 키워드 부분만 교체
                    search_url = base_url.replace(quote(material_name), quote(search_keyword))
                    self.logger.info(f"메디컴몰 검색 URL 시도 {i+1}: {search_url}")
                    
                    # 6. 검색 페이지 접근
                    response = self.session.get(search_url, timeout=10)
                    if response.status_code != 200:
                        self.logger.warning(f"메디컴몰 검색 URL {i+1} 실패: {response.status_code}")
                        continue
                    
                    # 7. HTML 저장 (디버깅용)
                    filename = f"medicommall_search_{search_keyword}_{i+1}.html"
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(response.text)
                    self.logger.info(f"메디컴몰 검색 결과 HTML 저장: {filename}")
                    
                    # 8. HTML 파싱
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # 9. 상품 컨테이너 찾기 (다양한 선택자 시도) - no-data 체크 제거
                    products = []
                    selectors = [
                        '.item-display .list li',  # 메디컴몰 기본 구조
                        '.item-display li',        # list 클래스 없이
                        '.item-display .item',     # item 클래스
                        '.item-display [class*="item"]',  # item이 포함된 클래스
                        '.goods-list li',
                        '.goods-list .item',
                        '[class*="item"]',
                        '.item',
                        '.product',
                        '[class*="product"]',
                        '.goods',
                        '[class*="goods"]',
                        'li[class*="item"]',
                        'div[class*="item"]',
                        '.list li',  # list 클래스만
                        'li'  # 모든 li 태그 (마지막 수단)
                    ]
                    
                    for selector in selectors:
                        products = soup.select(selector)
                        if products:
                            # 실제 상품인지 확인 (너무 많은 li가 선택되지 않도록)
                            valid_products = []
                            for product in products:
                                # 상품명이 있는지 확인
                                name_elem = product.select_one('.txt strong, strong, a, span, div')
                                if name_elem and name_elem.get_text(strip=True):
                                    valid_products.append(product)
                            
                            if valid_products:
                                self.logger.info(f"메디컴몰 상품 컨테이너 찾음: {selector} - {len(valid_products)}개")
                                products = valid_products
                                break
                            else:
                                products = []
                    
                    if not products:
                        # "상품이 존재하지 않습니다" 메시지 확인
                        no_data = soup.find('div', class_='no-data')
                        if no_data and '상품이 존재하지 않습니다' in no_data.get_text():
                            self.logger.warning(f"메디컴몰 검색 URL {i+1}: 상품이 존재하지 않습니다")
                            continue
                        else:
                            self.logger.warning(f"메디컴몰 검색 URL {i+1}: 상품 컨테이너를 찾을 수 없습니다")
                            continue
                    
                    # 10. 상품 정보 추출 (정확도 향상)
                    seen_products = set()  # 중복 제거를 위한 set
                    url_results = []
                    
                    for j, product in enumerate(products[:30]):  # 최대 30개
                        try:
                            # 상품명 추출 (정확도 향상)
                            name = self._extract_product_name(product, search_keyword)
                            if not name:
                                continue
                            
                            # 중복 제거
                            if name in seen_products:
                                continue
                            seen_products.add(name)
                            
                            # 검색어와 관련성 확인 (엄격한 필터링)
                            if not self._is_relevant_product_strict(name, search_keyword):
                                continue
                            
                            # 가격 추출
                            price = self._extract_price(product)
                            
                            # 링크 추출
                            link = self._extract_link(product)
                            
                            # 이미지 추출
                            image = self._extract_image(product)
                            
                            # 브랜드 추출
                            brand = self._extract_brand(product)
                            
                            product_info = {
                                'name': name,
                                'price': price,
                                'link': link,
                                'image': image,
                                'brand': brand,
                                'source': '메디컴몰',
                                'site': '메디컴몰',
                                'search_keyword': material_name  # 원래 검색어 유지
                            }
                            
                            url_results.append(product_info)
                            
                            if price > 0:
                                self.logger.info(f"메디컴몰 상품 {len(url_results)}: {name} - {price:,}원")
                            else:
                                self.logger.info(f"메디컴몰 상품 {len(url_results)}: {name} - 가격 정보 없음")
                                
                        except Exception as e:
                            self.logger.warning(f"메디컴몰 상품 {j+1} 파싱 실패: {e}")
                            continue
                    
                    # 11. 결과가 있으면 해당 URL 사용
                    if url_results:
                        results = url_results
                        self.logger.info(f"메디컴몰 검색 URL {i+1}에서 {len(results)}개 상품 발견 (키워드: {search_keyword})")
                        break
                    else:
                        self.logger.warning(f"메디컴몰 검색 URL {i+1}에서 상품을 찾을 수 없습니다 (키워드: {search_keyword})")
                
                # 12. 현재 검색어로 결과가 있으면 다음 검색어 시도하지 않음
                if results:
                    break
            
            self.logger.info(f"메디컴몰 개선된 검색 완료: {len(results)}개 결과, {time.time() - start_time:.2f}초")
            return results
            
        except Exception as e:
            self.logger.error(f"메디컴몰 개선된 검색 오류: {e}")
            return []
    
    def _access_main_page(self):
        """메인 페이지에 접근하여 세션 확인"""
        try:
            main_response = self.session.get("https://www.medicommall.co.kr/", timeout=5)
            if main_response.status_code == 200:
                self.logger.info("메디컴몰 메인 페이지 접근 성공")
                return True
            else:
                self.logger.warning(f"메디컴몰 메인 페이지 접근 실패: {main_response.status_code}")
                return False
        except Exception as e:
            self.logger.warning(f"메디컴몰 메인 페이지 접근 실패: {e}")
            return False
    
    def _extract_product_name(self, product, search_keyword):
        """상품명 추출 (정확도 향상) - 메디컴몰 정확한 선택자 사용"""
        # 메디컴몰 정확한 선택자 우선 사용
        name_selectors = [
            '.txt > a > strong',  # 메디컴몰 정확한 구조
            '.txt strong',        # 백업
            '.txt a strong',      # 백업
            'strong',
            '.name', '.title', 'h3', 'h4',
            'a', 'span', 'div', 'p', 'b', 'em', 'i',
            '[class*="name"]', '[class*="title"]',
            '.item-name', '.product-name', '.goods-name',
            '.item-title', '.product-title', '.goods-title',
            'a[title]', 'img[alt]',  # 링크나 이미지의 title/alt 속성
            '.txt', '.text', '.content'
        ]
        
        for selector in name_selectors:
            name_elem = product.select_one(selector)
            if name_elem:
                name = name_elem.get_text(strip=True)
                if name and len(name) > 2:
                    # 제조사 정보 제거
                    if name.startswith('제조사 :') or name.startswith('제조사:'):
                        name = name.split('\n', 1)[-1].strip()
                    
                    # 메디컴몰 상품번호 제거 (끝에 있는 "- 숫자" 패턴)
                    name = re.sub(r'\s*-\s*\d+\s*$', '', name)
                    
                    # 유효하지 않은 이름 필터링
                    if self._is_valid_product_name(name):
                        return name
        
        # 링크나 이미지의 title/alt 속성에서 상품명 찾기
        link_elem = product.select_one('a')
        if link_elem and 'title' in link_elem.attrs:
            title = link_elem['title'].strip()
            if title and len(title) > 2:
                # 메디컴몰 상품번호 제거
                title = re.sub(r'\s*-\s*\d+\s*$', '', title)
                if self._is_valid_product_name(title):
                    return title
        
        img_elem = product.select_one('img')
        if img_elem and 'alt' in img_elem.attrs:
            alt = img_elem['alt'].strip()
            if alt and len(alt) > 2:
                # 메디컴몰 상품번호 제거
                alt = re.sub(r'\s*-\s*\d+\s*$', '', alt)
                if self._is_valid_product_name(alt):
                    return alt
        
        return None
    
    def _is_valid_product_name(self, name):
        """유효한 상품명인지 확인"""
        invalid_names = [
            '더보기', '상세보기', '구매하기', '장바구니 담기',
            '검색', '로그인', '회원가입', '장바구니', '주문조회',
            '닫기', '확인', '취소', '이전', '다음', '처음', '마지막',
            '개', '원', '수량', '가격', '상품', '제품', '품목',
            '실시간', 'ai', '챗봇', '상담', '바로가기', 'pc',
            '모바일', '카카오톡', '전화', '문의', '주문', '배송',
            '조회', '확인', 'qr코드', '스캔', '온라인', '게시판',
            '문의 글', '답변', '순차', '파일찾기', '추가', '등록',
            '완료', '영업시간', '담당자', '답변이', '지연', '양해',
            '카카오', '상담챗', '응대', '감사', '문의내역', '처음',
            'item', 'series', 'series item', '회원가입 후 구매가능'
        ]
        
        name_lower = name.lower()
        is_invalid = any(invalid in name_lower or name_lower == invalid for invalid in invalid_names)
        
        # 숫자만으로 구성된 이름 제외
        if name.isdigit() or name.replace(',', '').replace('.', '').isdigit():
            return False
        
        return not is_invalid
    
    def _is_relevant_product_strict(self, name, search_keyword):
        """검색어와 관련된 상품인지 확인 (엄격한 필터링)"""
        name_lower = name.lower()
        keyword_lower = search_keyword.lower()
        
        # 검색어가 상품명에 포함되어 있는지 확인
        if keyword_lower in name_lower:
            return True
        
        # 마스크 관련 키워드 매칭 (엄격하게)
        if search_keyword == "마스크":
            mask_keywords = ['마스크', 'mask', 'kf', 'kf94', 'kf80', 'ffp', 'n95', '방역', '보호', '덴탈마스크']
            if any(keyword in name_lower for keyword in mask_keywords):
                return True
            # 마스크 검색 시 관련 없는 상품은 제외
            return False
        
        # 글러브 관련 키워드 매칭
        elif search_keyword == "글러브" or search_keyword == "장갑":
            glove_keywords = ['글러브', '장갑', 'glove', '니트릴', '라텍스', '수술용', '의료용', '진료용', '멸균']
            if any(keyword in name_lower for keyword in glove_keywords):
                return True
            return False
        
        # 치과용 관련 키워드 매칭
        elif search_keyword == "치과용":
            dental_keywords = ['치과', 'dental', '치료', '진료', '의료', '치과용', '치과의료']
            if any(keyword in name_lower for keyword in dental_keywords):
                return True
            return False
        
        # 검색어가 없을 때는 더 유연하게 처리
        # 상품명이 너무 짧거나 일반적인 단어가 아닌 경우만 포함
        if len(name) < 3:
            return False
        
        # 일반적인 단어들 제외
        common_words = ['더보기', '상세보기', '구매하기', '장바구니', '상품', '제품', '품목', '개', '원', '수량']
        if any(word in name_lower for word in common_words):
            return False
        
        return True  # 기본적으로는 모든 상품을 포함
    
    def _is_logged_in(self):
        """메디컴몰 로그인 상태 확인 (마이페이지, 로그아웃 등 요소로 판별)"""
        try:
            resp = self.session.get("https://www.medicommall.co.kr/", timeout=10)
            if resp.status_code != 200:
                return False
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # 로그인 상태 확인 요소들
            login_indicators = [
                soup.find('a', href='/member/mypage.php'),  # 마이페이지 링크
                soup.find('a', href='/member/logout.php'),  # 로그아웃 링크
                soup.find('a', text='마이페이지'),
                soup.find('a', text='로그아웃'),
                soup.find('span', text='마이페이지'),
                soup.find('span', text='로그아웃'),
                soup.find('div', text='마이페이지'),
                soup.find('div', text='로그아웃'),
                soup.find('li', text='마이페이지'),
                soup.find('li', text='로그아웃')
            ]
            
            # 로그인 폼이 없는지 확인
            login_form = soup.find('form', {'action': '/member/login.php'}) or soup.find('form', {'id': 'login'})
            
            # 로그인 상태 판별
            has_login_indicators = any(indicator for indicator in login_indicators if indicator is not None)
            has_login_form = login_form is not None
            
            if has_login_indicators and not has_login_form:
                self.logger.info("메디컴몰 로그인 상태: 로그인됨")
                return True
            else:
                self.logger.warning("메디컴몰 로그인 상태: 로그인 안됨")
                return False
        except Exception as e:
            self.logger.warning(f"메디컴몰 로그인 상태 확인 실패: {e}")
            return False
    
    def _check_and_refresh_cookies(self):
        """쿠키 상태 확인 및 필요시 갱신"""
        try:
            # 현재 쿠키 상태 확인
            current_cookies = self.session.cookies.get_dict()
            gd5sessid = current_cookies.get('GD5SESSID')
            
            if not gd5sessid:
                self.logger.warning("메디컴몰 GD5SESSID 쿠키가 없습니다")
                return False
            
            # 로그인 상태 확인
            if self._is_logged_in():
                self.logger.info("메디컴몰 쿠키 상태: 정상")
                return True
            else:
                self.logger.warning("메디컴몰 쿠키가 만료되었습니다")
                return False
                
        except Exception as e:
            self.logger.warning(f"메디컴몰 쿠키 상태 확인 실패: {e}")
            return False

    def _extract_price_from_detail(self, link):
        """상품 상세페이지에서 가격 추출 (로그인 쿠키 방식)"""
        try:
            if not link:
                return 0
            
            # 로그인 쿠키가 있는지 확인
            if not self.cookies.get('medicommall_gd5sessid'):
                self.logger.warning("메디컴몰 로그인 쿠키가 없어 상세페이지 가격 추출 불가")
                return 0
            
            resp = self.session.get(link, timeout=10)
            if resp.status_code != 200:
                return 0
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # 1. 메디컴몰 로그인 후 정확한 가격 구조 확인
            price_selectors = [
                '.price.gd-default > span > strong',  # 메디컴몰 정확한 구조
                '.price.gd-default strong',
                '.price strong',
                '.price span strong',
                '.price .cost strong',
                '.cost strong',
                '.price',
                '.cost',
                '.amount',
                '.won',
                # 로그인 후 가격 관련 선택자
                '.member-price',
                '.member-price strong',
                '.member-price span',
                '.login-price',
                '.login-price strong',
                '.login-price span',
                '.user-price',
                '.user-price strong',
                '.user-price span',
                # 메디컴몰 특화 선택자
                '.gd-default strong',
                '.gd-default span',
                '.gd-default .price',
                '.gd-default .cost',
                '.gd-default .amount',
                '.gd-default .won',
                # 상품 정보 영역
                '.goods-info .price',
                '.goods-info .cost',
                '.goods-info .amount',
                '.goods-info .won',
                '.goods-info strong',
                '.goods-info span',
                '.goods-info div',
                # 구매 정보 영역
                '.buy-info .price',
                '.buy-info .cost',
                '.buy-info .amount',
                '.buy-info .won',
                '.buy-info strong',
                '.buy-info span',
                '.buy-info div',
                # 주문 정보 영역
                '.order-info .price',
                '.order-info .cost',
                '.order-info .amount',
                '.order-info .won',
                '.order-info strong',
                '.order-info span',
                '.order-info div',
                # 메디컴몰 가격 관련 클래스
                '.goods-price',
                '.goods-price strong',
                '.goods-price span',
                '.goods-price .price',
                '.goods-price .cost',
                '.goods-price .amount',
                '.goods-price .won',
                # 더 구체적인 선택자
                '.price.gd-default',
                '.price.gd-default span',
                '.price.gd-default strong',
                '.price.gd-default em',
                '.price.gd-default b',
                '.price.gd-default i',
                # 메디컴몰 특화 추가 선택자
                '.item-price',
                '.item-cost',
                '.item-amount',
                '.item-won',
                '.product-price',
                '.product-cost',
                '.product-amount',
                '.product-won',
                '.list-price',
                '.list-cost',
                '.list-amount',
                '.list-won',
                '.display-price',
                '.display-cost',
                '.display-amount',
                '.display-won',
                '.show-price',
                '.show-cost',
                '.show-amount',
                '.show-won',
                '.visible-price',
                '.visible-cost',
                '.visible-amount',
                '.visible-won',
                # 메디컴몰 가격 관련 속성
                '[data-price]',
                '[data-cost]',
                '[data-amount]',
                '[data-won]',
                '[data-money]',
                '[data-value]',
                '[data-goods-price]',
                '[data-goods-cost]',
                '[data-goods-amount]',
                '[data-goods-won]',
                '[data-product-price]',
                '[data-product-cost]',
                '[data-product-amount]',
                '[data-product-won]',
                '[data-item-price]',
                '[data-item-cost]',
                '[data-item-amount]',
                '[data-item-won]'
            ]
            
            for selector in price_selectors:
                price_elem = soup.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    price_match = re.search(r'([\d,]+)\s*원', price_text)
                    if price_match:
                        try:
                            price = int(price_match.group(1).replace(',', ''))
                            if 1000 <= price <= 1000000:
                                self.logger.info(f"메디컴몰 상세페이지 {selector}에서 가격 추출: {price}원 ({link})")
                                return price
                        except:
                            continue
            
            # 2. 히든 필드에서 실제 상품 가격 추출
            hidden_price_fields = [
                'set_goods_price',
                'goods_price',
                'price',
                'cost',
                'amount',
                'won',
                'money',
                'value',
                'goods_cost',
                'goods_amount',
                'goods_won',
                'goods_money',
                'goods_value',
                'product_price',
                'product_cost',
                'product_amount',
                'item_price',
                'item_cost',
                'item_amount',
                'sale_price',
                'discount_price',
                'member_price',
                'nonmember_price',
                'final_price',
                'total_price',
                'sum_price',
                'result_price',
                'display_price',
                'show_price',
                'visible_price',
                'main_price',
                'primary_price',
                'secondary_price',
                'extra_price',
                'additional_price'
            ]
            
            for field_name in hidden_price_fields:
                input_elem = soup.find('input', {'name': field_name})
                if input_elem and input_elem.has_attr('value'):
                    try:
                        price = int(input_elem['value'].replace(',', ''))
                        if 1000 <= price <= 1000000:
                            self.logger.info(f"메디컴몰 상세페이지 히든필드 {field_name}에서 가격 추출: {price}원 ({link})")
                            return price
                    except:
                        pass
            
            # 3. data 속성에서 가격 찾기
            for selector in price_selectors:
                price_elem = soup.select_one(selector)
                if price_elem:
                    for attr in ['data-price', 'data-cost', 'data-amount', 'data-won', 'data-money', 'data-value', 'data-goods-price', 'data-goods-cost', 'data-goods-amount', 'data-goods-won', 'data-product-price', 'data-product-cost', 'data-product-amount', 'data-product-won', 'data-item-price', 'data-item-cost', 'data-item-amount', 'data-item-won']:
                        if price_elem.has_attr(attr):
                            try:
                                price = int(price_elem[attr].replace(',', ''))
                                if 1000 <= price <= 1000000:
                                    self.logger.info(f"메디컴몰 상세페이지 {selector}의 {attr} 속성에서 가격 추출: {price}원 ({link})")
                                    return price
                            except:
                                continue
            
            return 0
        except Exception as e:
            self.logger.warning(f"메디컴몰 상세페이지 가격 추출 실패: {e}")
            return 0

    def _extract_price(self, product):
        """가격 추출 (로그인 쿠키 방식) - 메디컴몰 정확한 선택자 사용"""
        # 0. 로그인 쿠키 확인
        if not self.cookies.get('medicommall_gd5sessid'):
            self.logger.warning("메디컴몰 로그인 쿠키가 없어 가격 추출이 제한적입니다")
        
        # 1. 상세페이지에서 가격 추출 우선 시도 (로그인 쿠키 사용)
        link = self._extract_link(product)
        if link and self.cookies.get('medicommall_gd5sessid'):
            detail_price = self._extract_price_from_detail(link)
            if detail_price > 0:
                self.logger.info(f"메디컴몰 상세페이지에서 가격 추출 성공: {detail_price}원")
                return detail_price
        
        # 2. 메디컴몰 로그인 후 정확한 가격 구조 (.price.gd-default > span > strong) 우선 확인
        price_elem = product.select_one('.price.gd-default > span > strong')
        if price_elem:
            price_text = price_elem.get_text(strip=True)
            self.logger.info(f"메디컴몰 정확한 가격 요소 발견: {price_text}")
            price_match = re.search(r'([\d,]+)\s*원', price_text)
            if price_match:
                try:
                    price = int(price_match.group(1).replace(',', ''))
                    if price >= 1000 and price <= 1000000:
                        self.logger.info(f"메디컴몰 정확한 가격에서 추출: {price}원")
                        return price
                except:
                    pass
        
        # 3. 메디컴몰 기본 가격 구조 (.price.gd-default) 확인 (백업)
        price_elem = product.select_one('.price.gd-default')
        if price_elem:
            price_text = price_elem.get_text(strip=True)
            self.logger.info(f"메디컴몰 기본 가격 요소 발견: {price_text}")
            price_match = re.search(r'([\d,]+)\s*원', price_text)
            if price_match:
                try:
                    price = int(price_match.group(1).replace(',', ''))
                    if price >= 1000 and price <= 1000000:
                        self.logger.info(f"메디컴몰 기본 가격에서 추출: {price}원")
                        return price
                except:
                    pass
        
        # 4. 로그인 후 가격 관련 선택자들 시도
        login_price_selectors = [
            '.member-price strong',
            '.member-price span',
            '.login-price strong',
            '.login-price span',
            '.user-price strong',
            '.user-price span',
            '.price .cost strong',
            '.price strong',
            '.cost strong',
            '.price',
            '.cost',
            '.amount',
            '.won',
            'span[class*="price"]',
            'span[class*="cost"]',
            'span[class*="amount"]',
            'span[class*="won"]',
            'div[class*="price"]',
            'div[class*="cost"]',
            'div[class*="amount"]',
            'div[class*="won"]',
            '.product-price',
            '.item-price',
            '.goods-price',
            '.txt strong',
            'strong',
            'span',
            'div',
            'b',
            'em',
            'i'
        ]
        
        for selector in login_price_selectors:
            price_elem = product.select_one(selector)
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                price_match = re.search(r'([\d,]+)\s*원', price_text)
                if price_match:
                    try:
                        price = int(price_match.group(1).replace(',', ''))
                        if price >= 1000 and price <= 1000000:
                            self.logger.info(f"메디컴몰 {selector}에서 가격 추출: {price}원")
                            return price
                    except:
                        continue
        
        # 5. "회원가입 후 구매가능" 상품의 경우 추가 시도
        product_text = product.get_text()
        if "회원가입 후 구매가능" in product_text or "회원가입 후 구매 가능" in product_text:
            self.logger.info(f"메디컴몰 회원가입 후 구매가능 상품 발견, 추가 가격 추출 시도")
            
            # 5-1. 더 많은 가격 선택자 시도
            additional_selectors = [
                '[class*="price"]',
                '[class*="cost"]',
                '[class*="amount"]',
                '[class*="won"]',
                '[class*="money"]',
                '[class*="value"]',
                '.price-info',
                '.price-detail',
                '.price-current',
                '.price-sale',
                '.price-original',
                '.price-member',
                '.price-nonmember',
                '.price-discount',
                '.price-final',
                '.price-total',
                '.price-sum',
                '.price-result',
                '.price-display',
                '.price-show',
                '.price-visible',
                '.price-main',
                '.price-primary',
                '.price-secondary',
                '.price-extra',
                '.price-additional',
                # 메디컴몰 특화 추가 선택자
                '.gd-default',
                '.gd-default strong',
                '.gd-default span',
                '.gd-default .price',
                '.gd-default .cost',
                '.gd-default .amount',
                '.gd-default .won',
                '.gd-default [class*="price"]',
                '.gd-default [class*="cost"]',
                '.gd-default [class*="amount"]',
                '.gd-default [class*="won"]',
                # 더 구체적인 선택자
                '.price.gd-default',
                '.price.gd-default span',
                '.price.gd-default strong',
                '.price.gd-default em',
                '.price.gd-default b',
                '.price.gd-default i',
                # 메디컴몰 가격 관련 클래스
                '.goods-price',
                '.goods-price strong',
                '.goods-price span',
                '.goods-price .price',
                '.goods-price .cost',
                '.goods-price .amount',
                '.goods-price .won',
                # 상품 정보 영역
                '.goods-info .price',
                '.goods-info .cost',
                '.goods-info .amount',
                '.goods-info .won',
                '.goods-info strong',
                '.goods-info span',
                '.goods-info div',
                # 구매 정보 영역
                '.buy-info .price',
                '.buy-info .cost',
                '.buy-info .amount',
                '.buy-info .won',
                '.buy-info strong',
                '.buy-info span',
                '.buy-info div',
                # 주문 정보 영역
                '.order-info .price',
                '.order-info .cost',
                '.order-info .amount',
                '.order-info .won',
                '.order-info strong',
                '.order-info span',
                '.order-info div',
                # 메디컴몰 특화 클래스
                '.item-price',
                '.item-cost',
                '.item-amount',
                '.item-won',
                '.product-price',
                '.product-cost',
                '.product-amount',
                '.product-won',
                '.list-price',
                '.list-cost',
                '.list-amount',
                '.list-won',
                '.display-price',
                '.display-cost',
                '.display-amount',
                '.display-won',
                '.show-price',
                '.show-cost',
                '.show-amount',
                '.show-won',
                '.visible-price',
                '.visible-cost',
                '.visible-amount',
                '.visible-won',
                # 메디컴몰 가격 관련 속성
                '[data-price]',
                '[data-cost]',
                '[data-amount]',
                '[data-won]',
                '[data-money]',
                '[data-value]',
                '[data-goods-price]',
                '[data-goods-cost]',
                '[data-goods-amount]',
                '[data-goods-won]',
                '[data-product-price]',
                '[data-product-cost]',
                '[data-product-amount]',
                '[data-product-won]',
                '[data-item-price]',
                '[data-item-cost]',
                '[data-item-amount]',
                '[data-item-won]'
            ]
            
            for selector in additional_selectors:
                price_elem = product.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    price_match = re.search(r'([\d,]+)\s*원', price_text)
                    if price_match:
                        try:
                            price = int(price_match.group(1).replace(',', ''))
                            if 1000 <= price <= 1000000:
                                self.logger.info(f"메디컴몰 회원가입 후 구매가능 상품에서 {selector}로 가격 추출: {price}원")
                                return price
                        except:
                            continue
            
            # 5-2. data 속성에서 가격 찾기
            for selector in additional_selectors:
                price_elem = product.select_one(selector)
                if price_elem:
                    for attr in ['data-price', 'data-cost', 'data-amount', 'data-won', 'data-money', 'data-value', 'data-goods-price', 'data-goods-cost', 'data-goods-amount', 'data-goods-won', 'data-product-price', 'data-product-cost', 'data-product-amount', 'data-product-won', 'data-item-price', 'data-item-cost', 'data-item-amount', 'data-item-won']:
                        if price_elem.has_attr(attr):
                            try:
                                price = int(price_elem[attr].replace(',', ''))
                                if 1000 <= price <= 1000000:
                                    self.logger.info(f"메디컴몰 회원가입 후 구매가능 상품에서 {selector}의 {attr} 속성으로 가격 추출: {price}원")
                                    return price
                            except:
                                continue
        
        return 0
    
    def _extract_link(self, product):
        """링크 추출"""
        link_elem = product.select_one('a')
        if link_elem and 'href' in link_elem.attrs:
            link = link_elem['href']
            if link and not link.startswith('http'):
                # 상대 경로를 절대 경로로 변환
                if link.startswith('../'):
                    link = "https://www.medicommall.co.kr" + link[2:]  # ../ 제거
                elif link.startswith('./'):
                    link = "https://www.medicommall.co.kr" + link[1:]   # ./ 제거
                elif link.startswith('/'):
                    link = "https://www.medicommall.co.kr" + link
                else:
                    link = "https://www.medicommall.co.kr/" + link
            return link
        return ""
    
    def _extract_image(self, product):
        """이미지 추출"""
        img_elem = product.select_one('img')
        if img_elem and 'src' in img_elem.attrs:
            image = img_elem['src']
            if image and not image.startswith('http'):
                image = "https://www.medicommall.co.kr" + image
            return image
        return ""
    
    def _extract_brand(self, product):
        """브랜드 추출"""
        # 메디컴몰에서 브랜드 정보가 있는 경우 추출
        brand_selectors = [
            '.brand', '.company', '.maker',
            'span[class*="brand"]', 'span[class*="company"]',
            '.txt', 'span', 'div'
        ]
        
        for selector in brand_selectors:
            brand_elem = product.select_one(selector)
            if brand_elem:
                brand = brand_elem.get_text(strip=True)
                if brand and len(brand) > 1 and brand not in ['더보기', '상세보기']:
                    return brand
        
        return ""
    
    def _get_default_result(self, material_name):
        """기본 결과 반환"""
        return [{
            'name': f'메디컴몰 {material_name} 검색 결과 없음',
            'price': 0,
            'link': '',
            'image': '',
            'brand': '',
            'source': '메디컴몰',
            'site': '메디컴몰',
            'search_keyword': material_name
        }]

def test_medicommall_improved():
    """메디컴몰 개선된 검색 테스트"""
    scraper = MedicommallSearchImprovedScraper()
    
    # 테스트 키워드들
    test_keywords = ["마스크", "글러브", "장갑", "치과용"]
    
    for keyword in test_keywords:
        print(f"\n=== 메디컴몰 '{keyword}' 개선된 검색 테스트 ===")
        results = scraper.search_improved(keyword)
        
        print(f"검색 결과: {len(results)}개")
        for i, result in enumerate(results[:10], 1):
            if result['price'] > 0:
                print(f"  {i}. {result['name']} - {result['price']:,}원")
            else:
                print(f"  {i}. {result['name']} - 가격 정보 없음")

if __name__ == "__main__":
    test_medicommall_improved() 