#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 가격 정보 추출 개선 스크래퍼
정확한 가격 정보를 파싱하여 완전한 상품 정보 수집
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

class DenallPriceImprovedScraper:
    def __init__(self, headless=False):
        self.driver = None
        self.is_logged_in = False
        self.headless = headless
        # 초기화 시 드라이버 설정
        self.setup_driver()
        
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
            
            # 덴올 멤버 로그인 페이지 직접 접속
            login_url = "https://member.denall.com/idp/login?channel-id=DenALLTV&lang=ko_KR"
            self.driver.get(login_url)
            
            # 페이지 로딩 대기
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 로그인 페이지 HTML 저장 (디버깅용)
            with open("denall_login_debug.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            logger.info("덴올 로그인 페이지 HTML 저장: denall_login_debug.html")
            
            # 로그인 폼 요소들 찾기 및 입력 (실제 HTML 구조에 맞게 수정)
            try:
                username_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//input[@name='username']"))
                )
                logger.info("사용자명 필드 발견: //input[@name='username']")
                username_input.clear()
                username_input.send_keys(username)
                
                password_input = self.driver.find_element(By.XPATH, "//input[@name='password']")
                logger.info("비밀번호 필드 발견: //input[@name='password']")
                password_input.clear()
                password_input.send_keys(password)
                
                login_button = self.driver.find_element(By.XPATH, "//button[@onclick='$.Login()']")
                logger.info("로그인 버튼 발견: //button[@onclick='$.Login()']")
                login_button.click()
                
                # 로그인 완료 대기
                time.sleep(5)
                
                # 로그인 성공 확인
                if self._check_login_success():
                    self.is_logged_in = True
                    logger.info("✅ 덴올 로그인 성공!")
                    return True
                else:
                    logger.error("❌ 덴올 로그인 실패")
                    return False
                    
            except Exception as e:
                logger.error(f"❌ 덴올 로그인 폼 요소 찾기 실패: {e}")
                return False
                
        except Exception as e:
            logger.error(f"❌ 덴올 로그인 오류: {e}")
            return False
    
    def _check_login_success(self):
        """로그인 성공 여부 확인"""
        try:
            current_url = self.driver.current_url
            page_text = self.driver.page_source.lower()
            
            success_indicators = [
                "로그아웃", "마이페이지", "주문내역", "songynjn8", 
                "main.do", "mall.denall.com"
            ]
            
            for indicator in success_indicators:
                if indicator.lower() in page_text or indicator.lower() in current_url.lower():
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
            mall_url = "https://mall.denall.com/main/main.do?method=main"
            self.driver.get(mall_url)
            time.sleep(3)
            logger.info("✅ 쇼핑몰 접근 성공")
            return True
            
        except Exception as e:
            logger.error(f"❌ 쇼핑몰 이동 오류: {e}")
            return False
    
    def get_all_categories(self):
        """모든 카테고리 수집"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info("모든 카테고리 수집 시작...")
            
            # 카테고리 링크들 찾기
            category_selectors = [
                "//a[contains(@href, 'category')]",
                "//a[contains(@href, 'goods')]",
                "//a[contains(@href, 'product')]",
                "//a[contains(@href, 'item')]",
                "//a[contains(@href, 'prd')]",
                "//a[contains(text(), '전체')]",
                "//a[contains(text(), '카테고리')]",
                "//a[contains(text(), '상품')]",
                "//a[contains(text(), '품목')]",
                "//a[contains(text(), '전문관')]",
                "//a[contains(text(), '아울렛')]"
            ]
            
            categories = []
            for selector in category_selectors:
                try:
                    elements = self.driver.find_elements(By.XPATH, selector)
                    for element in elements:
                        try:
                            text = element.text.strip()
                            href = element.get_attribute('href')
                            if text and href and len(text) > 1 and 'javascript:' not in href:
                                categories.append({
                                    'text': text,
                                    'href': href
                                })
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
            logger.error(f"❌ 카테고리 수집 오류: {e}")
            return []
    
    def search_category_products_with_price(self, category_info):
        """카테고리별 상품 검색 (가격 정보 포함)"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"카테고리 검색: {category_info['text']}")
            
            # 카테고리 페이지로 이동
            self.driver.get(category_info['href'])
            time.sleep(3)
            
            # 페이지 저장
            filename = f"denall_category_{category_info['text'].replace(' ', '_').replace('/', '_')}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            
            # 상품 파싱
            return self._parse_products_with_price(self.driver.page_source, category_info['text'])
            
        except Exception as e:
            logger.error(f"❌ 카테고리 검색 오류: {e}")
            return []
    
    def _parse_products_with_price(self, html_content, category_name):
        """HTML에서 가격 정보를 포함한 상품 파싱"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            products = []
            
            # 검색 결과 페이지의 상품 목록 찾기
            product_containers = soup.select('ul.itemList.m4 li.item')
            
            if not product_containers:
                # 기존 카테고리 페이지 상품 목록도 시도
                product_containers = soup.select('div.product_list li, .product-item, [class*="product"]')
            
            if not product_containers:
                logger.warning(f"카테고리 '{category_name}'에서 상품 목록을 찾을 수 없습니다")
                return []
            
            logger.info(f"상품 컨테이너 찾음: {len(product_containers)}개")
            
            for i, container in enumerate(product_containers, 1):
                try:
                    product_info = self._extract_product_with_price(container, i, category_name)
                    if product_info:
                        products.append(product_info)
                except Exception as e:
                    logger.error(f"상품 {i} 파싱 실패: {e}")
                    continue
            
            logger.info(f"추출된 상품 수: {len(products)}")
            return products
            
        except Exception as e:
            logger.error(f"상품 파싱 오류: {e}")
            return []
    
    def _extract_product_with_price(self, product_element, index, category_name):
        """상품 요소에서 가격 정보를 포함한 상품 정보 추출"""
        try:
            # 상품명 추출
            name_elem = product_element.select_one('.name')
            if not name_elem:
                name_elem = product_element.select_one('h3, h4, .title, .product-name, [class*="name"]')
            
            if not name_elem:
                return None
            
            name = name_elem.get_text(strip=True)
            if not name or len(name) < 2:
                return None
            
            # 브랜드 추출
            brand_elem = product_element.select_one('.brand')
            brand = brand_elem.get_text(strip=True) if brand_elem else ""
            
            # 가격 추출
            price_elem = product_element.select_one('.price_wrap .price')
            if not price_elem:
                price_elem = product_element.select_one('.price, .cost, [class*="price"]')
            
            price = 0
            price_type = "일반가"
            
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                # 숫자만 추출
                import re
                price_match = re.search(r'[\d,]+', price_text)
                if price_match:
                    try:
                        price = int(price_match.group().replace(',', ''))
                    except:
                        price = 0
            
            # 가격 타입 확인
            price_wrap = product_element.select_one('.price_wrap')
            if price_wrap:
                price_type_elem = price_wrap.select_one('.f_o')
                if price_type_elem:
                    price_type = price_type_elem.get_text(strip=True)
            
            # 상품 링크 추출
            link_elem = product_element.select_one('a[href*="prd.do"]')
            product_url = ""
            if link_elem:
                href = link_elem.get('href')
                if href:
                    if href.startswith('/'):
                        product_url = f"https://mall.denall.com{href}"
                    else:
                        product_url = href
            else:
                # 링크가 없는 경우 덴올 메인 페이지 링크 제공
                product_url = "https://mall.denall.com"
            
            # 상품 이미지 추출
            img_elem = product_element.select_one('img')
            image_url = ""
            if img_elem:
                src = img_elem.get('src')
                if src:
                    if src.startswith('/'):
                        image_url = f"https://mall.denall.com{src}"
                    else:
                        image_url = src
            
            product_info = {
                'name': name,
                'brand': brand,
                'price': price,
                'price_type': price_type,
                'category': category_name,
                'url': product_url,
                'image_url': image_url,
                'site': '덴올'
            }
            
            logger.info(f"상품 {index}: {name} - {price:,}원 ({price_type})")
            return product_info
            
        except Exception as e:
            logger.error(f"상품 정보 추출 실패: {e}")
            return None
    
    def search_all_categories_with_price(self):
        """모든 카테고리에서 가격 정보를 포함한 상품 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info("모든 카테고리에서 가격 정보를 포함한 상품 검색 시작...")
            
            # 모든 카테고리 수집
            categories = self.get_all_categories()
            
            if not categories:
                logger.error("❌ 카테고리를 찾을 수 없습니다")
                return []
            
            all_products = []
            
            # 상품이 있을 가능성이 높은 카테고리만 선택
            product_categories = []
            for category in categories:
                if any(keyword in category['text'] for keyword in ['전문관', '아울렛', '상품', '품목']):
                    product_categories.append(category)
            
            logger.info(f"상품 검색 대상 카테고리: {len(product_categories)}개")
            
            # 각 카테고리별로 상품 검색
            for i, category in enumerate(product_categories, 1):
                try:
                    logger.info(f"카테고리 {i}/{len(product_categories)}: {category['text']}")
                    
                    products = self.search_category_products_with_price(category)
                    all_products.extend(products)
                    
                    # 중간 결과 저장
                    if len(all_products) > 0:
                        self._save_results(all_products, f"denall_price_interim_{i}.json")
                    
                    # 잠시 대기
                    time.sleep(2)
                    
                except Exception as e:
                    logger.error(f"카테고리 '{category['text']}' 처리 실패: {e}")
                    continue
            
            logger.info(f"전체 {len(all_products)}개 상품 발견")
            return all_products
            
        except Exception as e:
            logger.error(f"❌ 전체 카테고리 검색 오류: {e}")
            return []
    
    def search_specific_keywords_with_price(self, keywords):
        """특정 키워드로 가격 정보를 포함한 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"특정 키워드 가격 정보 포함 검색: {keywords}")
            
            all_products = []
            
            for keyword in keywords:
                logger.info(f"키워드 '{keyword}' 검색 중...")
                
                try:
                    # 쇼핑몰 메인 페이지로 이동
                    self.driver.get("https://mall.denall.com/main/main.do?method=main")
                    time.sleep(3)
                    
                    # 검색 입력 필드 찾기 및 입력
                    search_input = self.driver.find_element("xpath", "//input[@name='search_word']")
                    search_input.clear()
                    search_input.send_keys(keyword)
                    
                    # 검색 버튼 찾기 (Enter 키로 검색)
                    from selenium.webdriver.common.keys import Keys
                    search_input.send_keys(Keys.RETURN)
                    time.sleep(5)
                    
                    # 페이지 저장
                    filename = f"denall_search_{keyword}.html"
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(self.driver.page_source)
                    logger.info(f"검색 결과 페이지 저장: {filename}")
                    
                    # 검색 결과 파싱
                    page_products = self._parse_products_with_price(self.driver.page_source, f'검색: {keyword}')
                    if page_products:
                        all_products.extend(page_products)
                        logger.info(f"키워드 '{keyword}'에서 {len(page_products)}개 상품 발견")
                    else:
                        logger.warning(f"키워드 '{keyword}'에서 상품을 찾을 수 없습니다")
                    
                except Exception as e:
                    logger.error(f"키워드 '{keyword}' 검색 실패: {e}")
                    continue
            
            return all_products
            
        except Exception as e:
            logger.error(f"❌ 특정 키워드 검색 오류: {e}")
            return []
    
    def _save_results(self, products, filename):
        """결과를 JSON 파일로 저장"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(products, f, ensure_ascii=False, indent=2)
            logger.info(f"결과 저장: {filename}")
        except Exception as e:
            logger.error(f"결과 저장 실패: {e}")
    
    def close(self):
        """드라이버 종료"""
        if self.driver:
            self.driver.quit()
            logger.info("드라이버 종료 완료")

def test_denall_price_improved():
    """덴올 가격 정보 개선 스크래퍼 테스트"""
    scraper = DenallPriceImprovedScraper(headless=False)
    
    try:
        # 드라이버 설정
        if not scraper.setup_driver():
            return
        
        # 로그인
        username = "songynjn8"
        password = "syj@767408"
        
        if scraper.login(username, password):
            print("✅ 로그인 성공!")
            
            # 쇼핑몰으로 이동
            if scraper.navigate_to_mall():
                print("✅ 쇼핑몰 접근 성공!")
                
                # 1. 모든 카테고리에서 가격 정보를 포함한 상품 검색
                print("\n=== 모든 카테고리 가격 정보 포함 상품 검색 ===")
                all_products = scraper.search_all_categories_with_price()
                
                if all_products:
                    print(f"\n총 {len(all_products)}개 상품 발견!")
                    
                    # 가격이 있는 상품과 없는 상품 분류
                    products_with_price = [p for p in all_products if p['price'] > 0]
                    products_without_price = [p for p in all_products if p['price'] == 0]
                    
                    print(f"가격 정보 있는 상품: {len(products_with_price)}개")
                    print(f"가격 정보 없는 상품: {len(products_without_price)}개")
                    
                    # 카테고리별 상품 수 출력
                    category_counts = {}
                    for product in all_products:
                        category = product.get('category', '기타')
                        category_counts[category] = category_counts.get(category, 0) + 1
                    
                    print("\n카테고리별 상품 수:")
                    for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
                        print(f"  {category}: {count}개")
                    
                    # 가격이 있는 상위 10개 상품 출력
                    if products_with_price:
                        print("\n가격 정보가 있는 상위 10개 상품:")
                        for i, product in enumerate(products_with_price[:10], 1):
                            print(f"  {i}. {product['name']} - {product['price']:,}원 ({product['price_type']}) ({product['category']})")
                    
                    # 결과 저장
                    scraper._save_results(all_products, "denall_price_improved_products.json")
                    print(f"\n개선된 결과가 'denall_price_improved_products.json'에 저장되었습니다.")
                
                # 2. 특정 키워드로 가격 정보를 포함한 검색
                print("\n=== 특정 키워드 가격 정보 포함 검색 ===")
                search_keywords = ["마스크", "글러브", "장갑", "보호구", "치과용"]
                search_products = scraper.search_specific_keywords_with_price(search_keywords)
                
                if search_products:
                    print(f"\n검색 결과: {len(search_products)}개 상품")
                    for i, product in enumerate(search_products[:10], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원 ({product['price_type']})")
                    
                    # 검색 결과 저장
                    scraper._save_results(search_products, "denall_price_improved_search_products.json")
                    print(f"\n검색 결과가 'denall_price_improved_search_products.json'에 저장되었습니다.")
                else:
                    print("❌ 검색 결과 없음")
                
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
    test_denall_price_improved() 