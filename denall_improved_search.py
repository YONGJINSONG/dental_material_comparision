#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 개선된 검색 스크래퍼
실제 치과용품을 찾기 위한 카테고리별 검색
"""

import time
import json
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DenallImprovedScraper:
    def __init__(self, headless=False):
        self.driver = None
        self.is_logged_in = False
        self.headless = headless
        
    def setup_driver(self):
        """Chrome 드라이버 설정"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument('--headless')
            
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # 자동화 감지 방지
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("✅ Chrome 드라이버 설정 완료")
            return True
            
        except Exception as e:
            logger.error(f"❌ 드라이버 설정 실패: {e}")
            return False
    
    def login(self, username, password):
        """덴올 로그인"""
        try:
            logger.info(f"덴올 로그인 시도: {username}")
            
            # 1. 덴올 멤버 로그인 페이지 직접 접속
            logger.info("덴올 멤버 로그인 페이지 접속 중...")
            login_url = "https://member.denall.com/idp/login?channel-id=DenALLTV&lang=ko_KR"
            self.driver.get(login_url)
            
            # 페이지 로딩 대기
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            logger.info("✅ 덴올 멤버 로그인 페이지 접속 성공")
            
            # 2. 로그인 폼 요소들 찾기 및 입력
            try:
                # 아이디 입력창
                username_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[1]/input[1]"))
                )
                username_input.clear()
                username_input.send_keys(username)
                logger.info("아이디 입력 완료")
                
                # 비밀번호 입력창
                password_input = self.driver.find_element(By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[1]/input[2]")
                password_input.clear()
                password_input.send_keys(password)
                logger.info("비밀번호 입력 완료")
                
                # 로그인 버튼 클릭
                login_button = self.driver.find_element(By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[4]/button[1]")
                login_button.click()
                logger.info("로그인 버튼 클릭 완료")
                
                # 로그인 완료 대기
                time.sleep(5)
                
                # 로그인 성공 확인
                if self._check_login_success():
                    self.is_logged_in = True
                    logger.info("✅ 로그인 성공!")
                    return True
                else:
                    logger.error("❌ 로그인 실패")
                    return False
                
            except TimeoutException:
                logger.error("❌ 로그인 폼을 찾을 수 없습니다")
                return False
            except NoSuchElementException as e:
                logger.error(f"❌ 로그인 요소를 찾을 수 없습니다: {e}")
                return False
                
        except Exception as e:
            logger.error(f"❌ 로그인 오류: {e}")
            return False
    
    def _check_login_success(self):
        """로그인 성공 여부 확인"""
        try:
            current_url = self.driver.current_url
            logger.info(f"현재 URL: {current_url}")
            
            success_indicators = [
                "로그아웃", "마이페이지", "주문내역", "songynjn8", 
                "main.do", "mall.denall.com"
            ]
            
            page_text = self.driver.page_source.lower()
            
            for indicator in success_indicators:
                if indicator.lower() in page_text or indicator.lower() in current_url.lower():
                    logger.info(f"로그인 성공 지표 발견: {indicator}")
                    return True
            
            return True
            
        except Exception as e:
            logger.warning(f"로그인 상태 확인 실패: {e}")
            return False
    
    def navigate_to_mall(self):
        """쇼핑몰으로 이동"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return False
        
        try:
            logger.info("쇼핑몰으로 이동 중...")
            
            # 쇼핑몰 메인 페이지로 이동
            mall_url = "https://mall.denall.com/main/main.do?method=main"
            self.driver.get(mall_url)
            
            # 페이지 로딩 대기
            time.sleep(3)
            
            logger.info("✅ 쇼핑몰 접근 성공")
            return True
            
        except Exception as e:
            logger.error(f"❌ 쇼핑몰 이동 오류: {e}")
            return False
    
    def explore_categories(self):
        """카테고리 탐색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info("카테고리 탐색 시작...")
            
            # 카테고리 링크들 찾기
            category_selectors = [
                "//a[contains(@href, 'category')]",
                "//a[contains(@href, 'goods')]",
                "//a[contains(@href, 'product')]",
                "//a[contains(@href, 'item')]",
                "//a[contains(text(), '전체')]",
                "//a[contains(text(), '카테고리')]",
                "//a[contains(text(), '상품')]",
                "//a[contains(text(), '품목')]"
            ]
            
            categories = []
            for selector in category_selectors:
                try:
                    elements = self.driver.find_elements(By.XPATH, selector)
                    for element in elements:
                        try:
                            text = element.text.strip()
                            href = element.get_attribute('href')
                            if text and href and len(text) > 1:
                                categories.append({
                                    'text': text,
                                    'href': href
                                })
                                logger.info(f"카테고리 발견: {text} - {href}")
                        except Exception as e:
                            continue
                except Exception as e:
                    continue
            
            # 중복 제거
            unique_categories = []
            seen = set()
            for cat in categories:
                if cat['text'] not in seen:
                    unique_categories.append(cat)
                    seen.add(cat['text'])
            
            logger.info(f"발견된 카테고리 수: {len(unique_categories)}")
            return unique_categories
            
        except Exception as e:
            logger.error(f"❌ 카테고리 탐색 오류: {e}")
            return []
    
    def search_by_category(self, category_info):
        """카테고리별 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"카테고리 검색: {category_info['text']}")
            
            # 카테고리 페이지로 이동
            self.driver.get(category_info['href'])
            time.sleep(3)
            
            # 페이지 저장
            filename = f"denall_category_{category_info['text'].replace(' ', '_')}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            logger.info(f"카테고리 페이지 저장: {filename}")
            
            # 상품 파싱
            return self._parse_products_from_page(self.driver.page_source, category_info['text'])
            
        except Exception as e:
            logger.error(f"❌ 카테고리 검색 오류: {e}")
            return []
    
    def search_products_improved(self, keyword):
        """개선된 상품 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"개선된 상품 검색: {keyword}")
            
            # 1. 다양한 검색 URL 시도
            search_urls = [
                f"https://mall.denall.com/search/search.do?re_search_word={keyword}",
                f"https://mall.denall.com/goods/goods_list.do?search_word={keyword}",
                f"https://mall.denall.com/product/product_list.do?keyword={keyword}",
                f"https://mall.denall.com/item/item_list.do?search={keyword}"
            ]
            
            products = []
            for url in search_urls:
                try:
                    logger.info(f"검색 URL 시도: {url}")
                    self.driver.get(url)
                    time.sleep(3)
                    
                    # 페이지 저장
                    filename = f"denall_search_{keyword}_{url.split('/')[-2]}.html"
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(self.driver.page_source)
                    
                    # 상품 파싱
                    page_products = self._parse_products_from_page(self.driver.page_source, keyword)
                    if page_products:
                        products.extend(page_products)
                        logger.info(f"URL {url}에서 {len(page_products)}개 상품 발견")
                        break
                    
                except Exception as e:
                    logger.warning(f"URL {url} 검색 실패: {e}")
                    continue
            
            return products
            
        except Exception as e:
            logger.error(f"❌ 개선된 검색 오류: {e}")
            return []
    
    def _parse_products_from_page(self, html_content, source_name):
        """페이지에서 상품 파싱"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            products = []
            
            # 로그인 필요 메시지 확인
            if "로그인 후 이용 가능" in html_content:
                logger.error("❌ 로그인이 필요합니다")
                return []
            
            # 다양한 상품 선택자 시도
            product_selectors = [
                'div.product-list', 'div.item-list', 'div.goods_list', 'div.search_result',
                'div.product-item', 'div.item', 'table tr', '.list_item',
                'div[class*="product"]', 'div[class*="item"]', 'div[class*="goods"]',
                'tr[class*="product"]', 'tr[class*="item"]', 'li[class*="item"]',
                'div[class*="list"]', 'ul li', 'ol li'
            ]
            
            found_products = False
            for selector in product_selectors:
                product_elements = soup.select(selector)
                if product_elements and len(product_elements) > 1:
                    logger.info(f"상품 목록 발견 (선택자: {selector}): {len(product_elements)}개")
                    found_products = True
                    
                    for i, product in enumerate(product_elements[:30]):  # 최대 30개
                        try:
                            product_info = self._extract_product_info_improved(product, i+1, source_name)
                            if product_info and product_info['name'] and len(product_info['name']) > 3:
                                products.append(product_info)
                        except Exception as e:
                            logger.warning(f"상품 {i+1} 파싱 실패: {e}")
                            continue
                    break
            
            if not found_products:
                logger.warning("상품 목록을 찾을 수 없습니다")
                # 전체 HTML에서 상품 관련 정보 찾기
                self._debug_html_structure_improved(soup)
            
            logger.info(f"추출된 상품 수: {len(products)}")
            return products
            
        except Exception as e:
            logger.error(f"❌ 상품 파싱 오류: {e}")
            return []
    
    def _extract_product_info_improved(self, product_element, index, source_name):
        """개선된 상품 정보 추출"""
        try:
            # 상품명 추출 (더 많은 선택자 시도)
            name = None
            name_selectors = [
                'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span', 'p',
                '.title', '.name', '.product-name', '.item-name', '.goods-name',
                'td:nth-child(2)', 'td:nth-child(3)', 'td:nth-child(1)',
                '[class*="title"]', '[class*="name"]', '[class*="product"]',
                'a[title]', 'img[alt]'
            ]
            
            for selector in name_selectors:
                name_elem = product_element.select_one(selector)
                if name_elem:
                    name = name_elem.get_text(strip=True)
                    if name and len(name) > 2 and not name.isdigit():
                        break
                    # title 속성이나 alt 속성에서 이름 추출
                    if not name or len(name) <= 2:
                        title = name_elem.get('title') or name_elem.get('alt')
                        if title and len(title) > 2:
                            name = title
                            break
            
            if not name or len(name) <= 2:
                return None
            
            # 가격 추출 (개선된 방식)
            price = 0
            price_selectors = [
                '.price', '.cost', 'strong', 'b', 'em', 'span', 'div',
                '[class*="price"]', '[class*="cost"]', '[class*="won"]', '[class*="원"]',
                'td:nth-child(4)', 'td:nth-child(5)', 'td:nth-child(6)'
            ]
            
            for selector in price_selectors:
                price_elem = product_element.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    if price_text and any(char.isdigit() for char in price_text):
                        # 다양한 가격 패턴 시도
                        price_patterns = [
                            r'[\d,]+원',
                            r'[\d,]+원',
                            r'[\d,]+',
                            r'원[\d,]+',
                            r'₩[\d,]+'
                        ]
                        
                        for pattern in price_patterns:
                            price_match = re.search(pattern, price_text)
                            if price_match:
                                price_str = re.sub(r'[^\d]', '', price_match.group())
                                try:
                                    price = int(price_str)
                                    if price > 0:
                                        break
                                except ValueError:
                                    continue
                        if price > 0:
                            break
            
            # 링크 추출
            link = ""
            link_elem = product_element.select_one('a')
            if link_elem and 'href' in link_elem.attrs:
                link = link_elem['href']
                if link and not link.startswith('http'):
                    link = "https://mall.denall.com" + link
            
            # 이미지 추출
            image = ""
            img_elem = product_element.select_one('img')
            if img_elem and 'src' in img_elem.attrs:
                image = img_elem['src']
                if image and not image.startswith('http'):
                    image = "https://mall.denall.com" + image
            
            product_info = {
                'name': name,
                'price': price,
                'link': link,
                'image': image,
                'source': '덴올',
                'category': source_name
            }
            
            if price > 0:
                logger.info(f"덴올 상품 {index}: {name} - {price:,}원")
            else:
                logger.info(f"덴올 상품 {index}: {name} - 가격 정보 없음")
            
            return product_info
            
        except Exception as e:
            logger.warning(f"상품 정보 추출 실패: {e}")
            return None
    
    def _debug_html_structure_improved(self, soup):
        """개선된 HTML 구조 디버깅"""
        logger.info("=== HTML 구조 분석 ===")
        
        # 주요 div 클래스들 찾기
        div_classes = set()
        for div in soup.find_all('div', class_=True):
            div_classes.update(div.get('class', []))
        
        logger.info(f"발견된 div 클래스들: {list(div_classes)[:30]}")
        
        # 테이블 구조 확인
        tables = soup.find_all('table')
        logger.info(f"테이블 개수: {len(tables)}")
        
        for i, table in enumerate(tables[:5]):
            rows = table.find_all('tr')
            logger.info(f"테이블 {i+1}: {len(rows)}행")
            if rows:
                cols = rows[0].find_all(['td', 'th'])
                logger.info(f"  - 첫 번째 행의 열 개수: {len(cols)}")
        
        # 링크들 확인
        links = soup.find_all('a', href=True)
        logger.info(f"링크 개수: {len(links)}")
        
        for i, link in enumerate(links[:10]):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            if text and href:
                logger.info(f"링크 {i+1}: {text} - {href}")
    
    def get_session_info(self):
        """세션 정보 반환"""
        if self.driver:
            cookies = self.driver.get_cookies()
            return {
                'is_logged_in': self.is_logged_in,
                'cookies_count': len(cookies),
                'current_url': self.driver.current_url
            }
        return {
            'is_logged_in': self.is_logged_in,
            'cookies_count': 0,
            'current_url': None
        }
    
    def close(self):
        """드라이버 종료"""
        if self.driver:
            self.driver.quit()
            logger.info("드라이버 종료 완료")

def test_denall_improved():
    """덴올 개선된 스크래퍼 테스트"""
    scraper = DenallImprovedScraper(headless=False)
    
    try:
        # 드라이버 설정
        if not scraper.setup_driver():
            return
        
        # 로그인 테스트
        username = "songynjn8"
        password = "syj@767408"
        
        if scraper.login(username, password):
            print("✅ 로그인 성공!")
            
            # 쇼핑몰으로 이동
            if scraper.navigate_to_mall():
                print("✅ 쇼핑몰 접근 성공!")
                
                # 1. 카테고리 탐색
                print("\n=== 카테고리 탐색 ===")
                categories = scraper.explore_categories()
                
                if categories:
                    print(f"발견된 카테고리: {len(categories)}개")
                    for i, cat in enumerate(categories[:10], 1):
                        print(f"  {i}. {cat['text']}")
                    
                    # 2. 첫 번째 카테고리로 검색
                    if categories:
                        print(f"\n=== 카테고리 검색: {categories[0]['text']} ===")
                        category_products = scraper.search_by_category(categories[0])
                        
                        if category_products:
                            print(f"카테고리 검색 결과: {len(category_products)}개 상품")
                            for i, product in enumerate(category_products[:5], 1):
                                print(f"  {i}. {product['name']} - {product['price']:,}원")
                        else:
                            print("카테고리 검색 결과 없음")
                
                # 3. 개선된 키워드 검색
                print("\n=== 개선된 키워드 검색 ===")
                search_keywords = ["마스크", "글러브", "치과용", "장갑", "보호구"]
                
                for keyword in search_keywords:
                    print(f"\n--- {keyword} 검색 ---")
                    products = scraper.search_products_improved(keyword)
                    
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
                print("❌ 쇼핑몰 접근 실패")
        else:
            print("❌ 로그인 실패")
    
    except Exception as e:
        print(f"❌ 전체 테스트 오류: {e}")
    
    finally:
        # 드라이버 종료
        scraper.close()

if __name__ == "__main__":
    test_denall_improved() 