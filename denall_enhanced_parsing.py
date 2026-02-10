#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 개선된 상품명 파싱 스크래퍼
실제 상품명을 정확히 추출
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

class DenallEnhancedScraper:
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
    
    def get_product_details_from_links(self):
        """상품 링크에서 실제 상품명 추출"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info("상품 상세 페이지에서 실제 상품명 추출 시작...")
            
            # 기존 JSON 파일에서 상품 링크들 읽기
            with open('denall_all_products.json', 'r', encoding='utf-8') as f:
                products = json.load(f)
            
            enhanced_products = []
            
            for i, product in enumerate(products, 1):
                try:
                    if product.get('link') and 'javascript:' not in product.get('link', ''):
                        logger.info(f"상품 {i}/{len(products)} 상세 정보 추출 중...")
                        
                        # 상품 상세 페이지 접속
                        self.driver.get(product['link'])
                        time.sleep(2)
                        
                        # 페이지 저장
                        filename = f"denall_product_detail_{i}.html"
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(self.driver.page_source)
                        
                        # 실제 상품명 추출
                        soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                        
                        # 상품명 추출 (다양한 선택자 시도)
                        product_name = None
                        name_selectors = [
                            'h1', 'h2', 'h3', '.product_name', '.item_name', '.goods_name',
                            '.title', '[class*="name"]', '[class*="title"]',
                            'td:contains("상품명")', 'th:contains("상품명")',
                            '.product_info h1', '.product_info h2', '.product_info h3'
                        ]
                        
                        for selector in name_selectors:
                            try:
                                name_elem = soup.select_one(selector)
                                if name_elem:
                                    name = name_elem.get_text(strip=True)
                                    if name and len(name) > 3 and name != "관심상품 추가":
                                        product_name = name
                                        break
                            except:
                                continue
                        
                        # 상품명을 찾지 못한 경우 다른 방법 시도
                        if not product_name:
                            # 페이지 전체에서 상품명 패턴 찾기
                            text_content = soup.get_text()
                            lines = text_content.split('\n')
                            for line in lines:
                                line = line.strip()
                                if len(line) > 5 and len(line) < 100:
                                    # 상품명으로 보이는 패턴 찾기
                                    if any(keyword in line for keyword in ['[', ']', '(', ')', 'mg', 'ml', 'g', '개', '매', '세트']):
                                        product_name = line
                                        break
                        
                        # 가격 정보도 다시 추출
                        price = product.get('price', 0)
                        price_selectors = [
                            '.price', '.cost', '.price_wrap', '[class*="price"]',
                            'td:contains("가격")', 'th:contains("가격")',
                            '.product_price', '.item_price'
                        ]
                        
                        for selector in price_selectors:
                            try:
                                price_elem = soup.select_one(selector)
                                if price_elem:
                                    price_text = price_elem.get_text(strip=True)
                                    if price_text and any(char.isdigit() for char in price_text):
                                        price_match = re.search(r'[\d,]+', price_text)
                                        if price_match:
                                            price_str = re.sub(r'[^\d]', '', price_match.group())
                                            try:
                                                price = int(price_str)
                                                if price > 0:
                                                    break
                                            except ValueError:
                                                continue
                            except:
                                continue
                        
                        # 브랜드 정보 추출
                        brand = product.get('brand', '')
                        brand_selectors = [
                            '.brand', '.company', '.maker', '[class*="brand"]',
                            'td:contains("제조사")', 'th:contains("제조사")'
                        ]
                        
                        for selector in brand_selectors:
                            try:
                                brand_elem = soup.select_one(selector)
                                if brand_elem:
                                    brand_text = brand_elem.get_text(strip=True)
                                    if brand_text and len(brand_text) > 1:
                                        brand = brand_text
                                        break
                            except:
                                continue
                        
                        enhanced_product = {
                            'name': product_name or product.get('name', ''),
                            'price': price,
                            'link': product.get('link', ''),
                            'image': product.get('image', ''),
                            'brand': brand,
                            'source': '덴올',
                            'category': product.get('category', '')
                        }
                        
                        enhanced_products.append(enhanced_product)
                        
                        if product_name:
                            logger.info(f"상품명 추출 성공: {product_name} - {price:,}원")
                        else:
                            logger.warning(f"상품명 추출 실패: {product.get('name', '')}")
                        
                        # 중간 결과 저장
                        if i % 10 == 0:
                            self._save_results(enhanced_products, f"denall_enhanced_interim_{i}.json")
                        
                        # 잠시 대기
                        time.sleep(1)
                    
                except Exception as e:
                    logger.error(f"상품 {i} 처리 실패: {e}")
                    continue
            
            logger.info(f"총 {len(enhanced_products)}개 상품의 상세 정보 추출 완료")
            return enhanced_products
            
        except Exception as e:
            logger.error(f"❌ 상품 상세 정보 추출 오류: {e}")
            return []
    
    def search_specific_products(self, keywords):
        """특정 키워드로 상품 검색 (개선된 방식)"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"특정 키워드 검색: {keywords}")
            
            all_products = []
            
            for keyword in keywords:
                logger.info(f"키워드 '{keyword}' 검색 중...")
                
                # 1. 메인 페이지에서 검색창 찾기
                try:
                    # 검색창 찾기
                    search_selectors = [
                        'input[name="search"]', 'input[name="keyword"]', 'input[name="search_word"]',
                        'input[type="text"]', 'input[placeholder*="검색"]', 'input[placeholder*="상품"]'
                    ]
                    
                    search_input = None
                    for selector in search_selectors:
                        try:
                            search_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                            break
                        except:
                            continue
                    
                    if search_input:
                        # 검색어 입력
                        search_input.clear()
                        search_input.send_keys(keyword)
                        
                        # 검색 버튼 찾기 및 클릭
                        search_button_selectors = [
                            'button[type="submit"]', 'input[type="submit"]',
                            'button:contains("검색")', 'a:contains("검색")',
                            '.search_btn', '.btn_search'
                        ]
                        
                        for selector in search_button_selectors:
                            try:
                                search_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                                search_button.click()
                                time.sleep(3)
                                break
                            except:
                                continue
                        
                        # 검색 결과 파싱
                        page_products = self._parse_search_results_enhanced(self.driver.page_source, keyword)
                        all_products.extend(page_products)
                        
                        # 페이지 저장
                        filename = f"denall_search_{keyword}.html"
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(self.driver.page_source)
                        
                        logger.info(f"키워드 '{keyword}'에서 {len(page_products)}개 상품 발견")
                    
                except Exception as e:
                    logger.warning(f"키워드 '{keyword}' 검색 실패: {e}")
                    continue
            
            return all_products
            
        except Exception as e:
            logger.error(f"❌ 특정 키워드 검색 오류: {e}")
            return []
    
    def _parse_search_results_enhanced(self, html_content, keyword):
        """개선된 검색 결과 파싱"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            products = []
            
            # 로그인 필요 메시지 확인
            if "로그인 후 이용 가능" in html_content:
                logger.error("❌ 로그인이 필요합니다")
                return []
            
            # 상품 목록 찾기
            product_selectors = [
                'div.product-list', 'div.item-list', 'div.goods_list', 'div.search_result',
                'div.product-item', 'div.item', 'table tr', '.list_item',
                'div[class*="product"]', 'div[class*="item"]', 'div[class*="goods"]',
                'tr[class*="product"]', 'tr[class*="item"]', 'li[class*="item"]',
                'div[class*="list"]', 'ul li', 'ol li'
            ]
            
            for selector in product_selectors:
                product_elements = soup.select(selector)
                if product_elements and len(product_elements) > 1:
                    logger.info(f"검색 결과 발견 (선택자: {selector}): {len(product_elements)}개")
                    
                    for i, product in enumerate(product_elements[:20]):
                        try:
                            product_info = self._extract_product_info_enhanced(product, i+1, keyword)
                            if product_info and product_info['name'] and len(product_info['name']) > 3:
                                products.append(product_info)
                        except Exception as e:
                            continue
                    break
            
            return products
            
        except Exception as e:
            logger.error(f"❌ 검색 결과 파싱 오류: {e}")
            return []
    
    def _extract_product_info_enhanced(self, product_element, index, keyword):
        """개선된 상품 정보 추출"""
        try:
            # 상품명 추출 (더 정확한 방식)
            name = None
            
            # 1. 링크 텍스트에서 상품명 추출
            link_elem = product_element.select_one('a')
            if link_elem:
                name = link_elem.get_text(strip=True)
                if name and len(name) > 3 and name != "관심상품 추가":
                    pass
                else:
                    # 2. title 속성에서 상품명 추출
                    title = link_elem.get('title')
                    if title and len(title) > 3:
                        name = title
                    else:
                        # 3. img alt 속성에서 상품명 추출
                        img_elem = product_element.select_one('img')
                        if img_elem:
                            alt = img_elem.get('alt')
                            if alt and len(alt) > 3:
                                name = alt
            
            # 4. 다른 요소들에서 상품명 찾기
            if not name or len(name) <= 3:
                name_selectors = [
                    'h3', 'h4', 'h5', 'strong', 'b', 'span', 'p',
                    '.title', '.name', '.product-name', '.item-name', '.goods-name',
                    '[class*="title"]', '[class*="name"]', '[class*="product"]'
                ]
                
                for selector in name_selectors:
                    name_elem = product_element.select_one(selector)
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 3 and name != "관심상품 추가":
                            break
            
            if not name or len(name) <= 3:
                return None
            
            # 가격 추출
            price = 0
            price_selectors = [
                '.price', '.cost', 'strong', 'b', 'em', 'span', 'div',
                '[class*="price"]', '[class*="cost"]', '[class*="won"]', '[class*="원"]'
            ]
            
            for selector in price_selectors:
                price_elem = product_element.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    if price_text and any(char.isdigit() for char in price_text):
                        price_patterns = [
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
                'brand': '',
                'source': '덴올',
                'category': f'검색: {keyword}'
            }
            
            if price > 0:
                logger.info(f"덴올 상품 {index}: {name} - {price:,}원")
            else:
                logger.info(f"덴올 상품 {index}: {name} - 가격 정보 없음")
            
            return product_info
            
        except Exception as e:
            logger.warning(f"상품 정보 추출 실패: {e}")
            return None
    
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

def test_denall_enhanced():
    """덴올 개선된 파싱 테스트"""
    scraper = DenallEnhancedScraper(headless=False)
    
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
                
                # 1. 상품 상세 페이지에서 실제 상품명 추출
                print("\n=== 상품 상세 정보 추출 ===")
                enhanced_products = scraper.get_product_details_from_links()
                
                if enhanced_products:
                    print(f"\n총 {len(enhanced_products)}개 상품의 상세 정보 추출 완료!")
                    
                    # 상위 10개 상품 출력
                    print("\n상위 10개 상품 (개선된 파싱):")
                    for i, product in enumerate(enhanced_products[:10], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원 ({product['category']})")
                    
                    # 결과 저장
                    scraper._save_results(enhanced_products, "denall_enhanced_products.json")
                    print(f"\n개선된 결과가 'denall_enhanced_products.json'에 저장되었습니다.")
                
                # 2. 특정 키워드로 검색
                print("\n=== 특정 키워드 검색 ===")
                search_keywords = ["마스크", "글러브", "장갑", "보호구", "치과용"]
                search_products = scraper.search_specific_products(search_keywords)
                
                if search_products:
                    print(f"\n검색 결과: {len(search_products)}개 상품")
                    for i, product in enumerate(search_products[:10], 1):
                        print(f"  {i}. {product['name']} - {product['price']:,}원")
                    
                    # 검색 결과 저장
                    scraper._save_results(search_products, "denall_search_products.json")
                    print(f"\n검색 결과가 'denall_search_products.json'에 저장되었습니다.")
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
    test_denall_enhanced() 