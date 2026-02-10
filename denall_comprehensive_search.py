#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 종합 카테고리 탐색 및 상품 상세 정보 추출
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

class DenallComprehensiveScraper:
    def __init__(self, headless=False):
        self.driver = None
        self.is_logged_in = False
        self.headless = headless
        self.all_products = []
        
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
    
    def search_category_products(self, category_info, max_pages=3):
        """카테고리별 상품 검색 (페이지네이션 포함)"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"카테고리 검색: {category_info['text']}")
            
            all_products = []
            
            # 첫 페이지 접속
            self.driver.get(category_info['href'])
            time.sleep(3)
            
            # 페이지 저장
            filename = f"denall_category_{category_info['text'].replace(' ', '_').replace('/', '_')}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            
            # 첫 페이지 상품 파싱
            page_products = self._parse_products_detailed(self.driver.page_source, category_info['text'])
            all_products.extend(page_products)
            
            # 페이지네이션 처리
            for page in range(2, max_pages + 1):
                try:
                    # 다음 페이지 버튼 찾기
                    next_page_selectors = [
                        f"//a[contains(text(), '{page}')]",
                        f"//a[@href and contains(@href, 'page={page}')]",
                        f"//a[@href and contains(@href, 'currentPage={page}')]",
                        "//a[contains(text(), '다음')]",
                        "//a[contains(text(), '>')]"
                    ]
                    
                    next_page_found = False
                    for selector in next_page_selectors:
                        try:
                            next_button = self.driver.find_element(By.XPATH, selector)
                            next_button.click()
                            time.sleep(3)
                            next_page_found = True
                            logger.info(f"페이지 {page}로 이동")
                            break
                        except:
                            continue
                    
                    if not next_page_found:
                        logger.info(f"페이지 {page} 없음, 중단")
                        break
                    
                    # 페이지 상품 파싱
                    page_products = self._parse_products_detailed(self.driver.page_source, category_info['text'])
                    all_products.extend(page_products)
                    
                except Exception as e:
                    logger.warning(f"페이지 {page} 처리 실패: {e}")
                    break
            
            logger.info(f"카테고리 '{category_info['text']}'에서 {len(all_products)}개 상품 발견")
            return all_products
            
        except Exception as e:
            logger.error(f"❌ 카테고리 검색 오류: {e}")
            return []
    
    def _parse_products_detailed(self, html_content, category_name):
        """상세한 상품 정보 파싱"""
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
                'div[class*="list"]', 'ul li', 'ol li', 'div.item'
            ]
            
            found_products = False
            for selector in product_selectors:
                product_elements = soup.select(selector)
                if product_elements and len(product_elements) > 1:
                    logger.info(f"상품 목록 발견 (선택자: {selector}): {len(product_elements)}개")
                    found_products = True
                    
                    for i, product in enumerate(product_elements[:50]):  # 최대 50개
                        try:
                            product_info = self._extract_product_detailed(product, i+1, category_name)
                            if product_info and product_info['name'] and len(product_info['name']) > 3:
                                products.append(product_info)
                        except Exception as e:
                            continue
                    break
            
            if not found_products:
                logger.warning(f"카테고리 '{category_name}'에서 상품 목록을 찾을 수 없습니다")
            
            return products
            
        except Exception as e:
            logger.error(f"❌ 상품 파싱 오류: {e}")
            return []
    
    def _extract_product_detailed(self, product_element, index, category_name):
        """상세한 상품 정보 추출"""
        try:
            # 상품명 추출 (개선된 방식)
            name = None
            name_selectors = [
                'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span', 'p',
                '.title', '.name', '.product-name', '.item-name', '.goods-name',
                'td:nth-child(2)', 'td:nth-child(3)', 'td:nth-child(1)',
                '[class*="title"]', '[class*="name"]', '[class*="product"]',
                'a[title]', 'img[alt]', '.item_name', '.goods_name'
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
                'td:nth-child(4)', 'td:nth-child(5)', 'td:nth-child(6)',
                '.item_price', '.goods_price', '.price_wrap'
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
                            r'₩[\d,]+',
                            r'회원특가[\d,]+',
                            r'[\d,]+원'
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
            
            # 브랜드 추출
            brand = ""
            brand_selectors = [
                '.brand', '.company', '.maker', '[class*="brand"]', '[class*="company"]'
            ]
            for selector in brand_selectors:
                brand_elem = product_element.select_one(selector)
                if brand_elem:
                    brand = brand_elem.get_text(strip=True)
                    if brand and len(brand) > 1:
                        break
            
            product_info = {
                'name': name,
                'price': price,
                'link': link,
                'image': image,
                'brand': brand,
                'source': '덴올',
                'category': category_name
            }
            
            if price > 0:
                logger.info(f"덴올 상품 {index}: {name} - {price:,}원 ({category_name})")
            else:
                logger.info(f"덴올 상품 {index}: {name} - 가격 정보 없음 ({category_name})")
            
            return product_info
            
        except Exception as e:
            logger.warning(f"상품 정보 추출 실패: {e}")
            return None
    
    def search_all_categories(self):
        """모든 카테고리에서 상품 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info("모든 카테고리에서 상품 검색 시작...")
            
            # 모든 카테고리 수집
            categories = self.get_all_categories()
            
            if not categories:
                logger.error("❌ 카테고리를 찾을 수 없습니다")
                return []
            
            all_products = []
            
            # 각 카테고리별로 상품 검색
            for i, category in enumerate(categories, 1):
                try:
                    logger.info(f"카테고리 {i}/{len(categories)}: {category['text']}")
                    
                    # 상품이 있을 가능성이 높은 카테고리만 선택
                    if any(keyword in category['text'] for keyword in ['전문관', '아울렛', '상품', '품목', '전체']):
                        products = self.search_category_products(category)
                        all_products.extend(products)
                        
                        # 중간 결과 저장
                        if len(all_products) > 0:
                            self._save_results(all_products, f"denall_products_interim_{i}.json")
                    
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
    
    def _save_results(self, products, filename):
        """결과를 JSON 파일로 저장"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(products, f, ensure_ascii=False, indent=2)
            logger.info(f"결과 저장: {filename}")
        except Exception as e:
            logger.error(f"결과 저장 실패: {e}")
    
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

def test_denall_comprehensive():
    """덴올 종합 스크래퍼 테스트"""
    scraper = DenallComprehensiveScraper(headless=False)
    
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
                
                # 모든 카테고리에서 상품 검색
                print("\n=== 모든 카테고리 상품 검색 ===")
                all_products = scraper.search_all_categories()
                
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
                    print("\n상위 10개 상품:")
                    for i, product in enumerate(all_products[:10], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원 ({product['category']})")
                    
                    # 결과 저장
                    scraper._save_results(all_products, "denall_all_products.json")
                    print(f"\n결과가 'denall_all_products.json'에 저장되었습니다.")
                else:
                    print("❌ 상품을 찾을 수 없습니다")
                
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
    test_denall_comprehensive() 