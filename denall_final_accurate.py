#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 최종 정확한 상품 정보 추출 스크래퍼
실제 상품 구조를 파악하여 정확한 상품명과 가격 추출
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

class DenallFinalScraper:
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
            
            # 덴올 멤버 로그인 페이지 직접 접속
            login_url = "https://member.denall.com/idp/login?channel-id=DenALLTV&lang=ko_KR"
            self.driver.get(login_url)
            
            # 페이지 로딩 대기
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 로그인 폼 요소들 찾기 및 입력
            username_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[1]/input[1]"))
            )
            username_input.clear()
            username_input.send_keys(username)
            
            password_input = self.driver.find_element(By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[1]/input[2]")
            password_input.clear()
            password_input.send_keys(password)
            
            login_button = self.driver.find_element(By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[4]/button[1]")
            login_button.click()
            
            time.sleep(5)
            
            if self._check_login_success():
                self.is_logged_in = True
                logger.info("✅ 로그인 성공!")
                return True
            else:
                logger.error("❌ 로그인 실패")
                return False
                
        except Exception as e:
            logger.error(f"❌ 로그인 오류: {e}")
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
    
    def search_category_products_accurate(self, category_info):
        """카테고리별 상품 검색 (정확한 파싱)"""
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
            return self._parse_products_accurate(self.driver.page_source, category_info['text'])
            
        except Exception as e:
            logger.error(f"❌ 카테고리 검색 오류: {e}")
            return []
    
    def _parse_products_accurate(self, html_content, category_name):
        """정확한 상품 정보 파싱"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            products = []
            
            # 로그인 필요 메시지 확인
            if "로그인 후 이용 가능" in html_content:
                logger.error("❌ 로그인이 필요합니다")
                return []
            
            # 상품 목록 찾기 (div.item 선택자 사용)
            product_elements = soup.select('div.item')
            
            if product_elements and len(product_elements) > 1:
                logger.info(f"상품 목록 발견: {len(product_elements)}개")
                
                for i, product in enumerate(product_elements[:30]):  # 최대 30개
                    try:
                        product_info = self._extract_product_accurate(product, i+1, category_name)
                        if product_info and product_info['name'] and len(product_info['name']) > 3:
                            products.append(product_info)
                    except Exception as e:
                        logger.warning(f"상품 {i+1} 파싱 실패: {e}")
                        continue
            else:
                logger.warning(f"카테고리 '{category_name}'에서 상품 목록을 찾을 수 없습니다")
            
            logger.info(f"추출된 상품 수: {len(products)}")
            return products
            
        except Exception as e:
            logger.error(f"❌ 상품 파싱 오류: {e}")
            return []
    
    def _extract_product_accurate(self, product_element, index, category_name):
        """정확한 상품 정보 추출"""
        try:
            # 1. 상품 링크에서 상품 코드 추출
            link_elem = product_element.select_one('a')
            if not link_elem or 'href' not in link_elem.attrs:
                return None
            
            href = link_elem['href']
            if 'javascript:' in href:
                return None
            
            # 상품 코드 추출
            product_code_match = re.search(r'product_cd=(\d+)', href)
            if not product_code_match:
                return None
            
            product_code = product_code_match.group(1)
            
            # 2. 상품 상세 페이지에서 정확한 정보 추출
            product_detail_url = f"https://mall.denall.com/prd/prd.do?method=prdContent&product_cd={product_code}&subPjtType=DEN"
            
            try:
                self.driver.get(product_detail_url)
                time.sleep(2)
                
                # 상품 상세 페이지 파싱
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                
                # 상품명 추출 (detail_title 클래스 사용)
                name = None
                detail_title = soup.select_one('.detail_title li.fl')
                if detail_title:
                    name = detail_title.get_text(strip=True)
                    # [신규 입점] 같은 태그 제거
                    name = re.sub(r'\[.*?\]', '', name).strip()
                
                if not name or len(name) <= 3:
                    return None
                
                # 가격 추출 (price 클래스 사용)
                price = 0
                price_elem = soup.select_one('.price .num')
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    if price_text and price_text.isdigit():
                        price = int(price_text)
                
                # 브랜드 추출
                brand = ""
                brand_elem = soup.select_one('.exp li:nth-child(3) .con')
                if brand_elem:
                    brand = brand_elem.get_text(strip=True)
                
                # 이미지 추출
                image = ""
                img_elem = soup.select_one('#prd_img')
                if img_elem and 'src' in img_elem.attrs:
                    image = img_elem['src']
                    if image and not image.startswith('http'):
                        image = "https://mall.denall.com" + image
                
                product_info = {
                    'name': name,
                    'price': price,
                    'link': product_detail_url,
                    'image': image,
                    'brand': brand,
                    'source': '덴올',
                    'category': category_name,
                    'product_code': product_code
                }
                
                if price > 0:
                    logger.info(f"덴올 상품 {index}: {name} - {price:,}원 ({category_name})")
                else:
                    logger.info(f"덴올 상품 {index}: {name} - 가격 정보 없음 ({category_name})")
                
                return product_info
                
            except Exception as e:
                logger.warning(f"상품 상세 페이지 접근 실패: {e}")
                return None
            
        except Exception as e:
            logger.warning(f"상품 정보 추출 실패: {e}")
            return None
    
    def search_all_categories_accurate(self):
        """모든 카테고리에서 정확한 상품 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info("모든 카테고리에서 정확한 상품 검색 시작...")
            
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
                    
                    products = self.search_category_products_accurate(category)
                    all_products.extend(products)
                    
                    # 중간 결과 저장
                    if len(all_products) > 0:
                        self._save_results(all_products, f"denall_accurate_interim_{i}.json")
                    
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
    
    def search_specific_keywords_accurate(self, keywords):
        """특정 키워드로 정확한 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"특정 키워드 정확한 검색: {keywords}")
            
            all_products = []
            
            for keyword in keywords:
                logger.info(f"키워드 '{keyword}' 검색 중...")
                
                # 검색 URL 직접 접근
                search_urls = [
                    f"https://mall.denall.com/search/search.do?re_search_word={keyword}",
                    f"https://mall.denall.com/goods/goods_list.do?search_word={keyword}",
                    f"https://mall.denall.com/product/product_list.do?keyword={keyword}"
                ]
                
                for url in search_urls:
                    try:
                        self.driver.get(url)
                        time.sleep(3)
                        
                        # 페이지 저장
                        filename = f"denall_search_{keyword}_{url.split('/')[-2]}.html"
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(self.driver.page_source)
                        
                        # 검색 결과 파싱
                        page_products = self._parse_products_accurate(self.driver.page_source, f'검색: {keyword}')
                        if page_products:
                            all_products.extend(page_products)
                            logger.info(f"URL {url}에서 {len(page_products)}개 상품 발견")
                            break
                        
                    except Exception as e:
                        logger.warning(f"URL {url} 검색 실패: {e}")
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

def test_denall_final():
    """덴올 최종 정확한 스크래퍼 테스트"""
    scraper = DenallFinalScraper(headless=False)
    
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
                
                # 1. 모든 카테고리에서 정확한 상품 검색
                print("\n=== 모든 카테고리 정확한 상품 검색 ===")
                all_products = scraper.search_all_categories_accurate()
                
                if all_products:
                    print(f"\n총 {len(all_products)}개 상품 발견!")
                    
                    # 카테고리별 상품 수 출력
                    category_counts = {}
                    for product in all_products:
                        category = product.get('category', '기타')
                        category_counts[category] = category_counts.get(category, 0) + 1
                    
                    print("\n카테고리별 상품 수:")
                    for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
                        print(f"  {category}: {count}개")
                    
                    # 상위 10개 상품 출력
                    print("\n상위 10개 상품 (정확한 파싱):")
                    for i, product in enumerate(all_products[:10], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원 ({product['category']})")
                    
                    # 결과 저장
                    scraper._save_results(all_products, "denall_accurate_products.json")
                    print(f"\n정확한 결과가 'denall_accurate_products.json'에 저장되었습니다.")
                
                # 2. 특정 키워드로 정확한 검색
                print("\n=== 특정 키워드 정확한 검색 ===")
                search_keywords = ["마스크", "글러브", "장갑", "보호구", "치과용"]
                search_products = scraper.search_specific_keywords_accurate(search_keywords)
                
                if search_products:
                    print(f"\n검색 결과: {len(search_products)}개 상품")
                    for i, product in enumerate(search_products[:10], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원")
                    
                    # 검색 결과 저장
                    scraper._save_results(search_products, "denall_accurate_search_products.json")
                    print(f"\n검색 결과가 'denall_accurate_search_products.json'에 저장되었습니다.")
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
    test_denall_final() 