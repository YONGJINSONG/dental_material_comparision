#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 Selenium 로그인 스크래퍼 (작동 버전)
제공된 XPath를 사용한 로그인 방식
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

class DenallWorkingScraper:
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
                # 아이디 입력창 (제공된 XPath 사용)
                username_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[1]/input[1]"))
                )
                username_input.clear()
                username_input.send_keys(username)
                logger.info("아이디 입력 완료")
                
                # 비밀번호 입력창 (제공된 XPath 사용)
                password_input = self.driver.find_element(By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[1]/input[2]")
                password_input.clear()
                password_input.send_keys(password)
                logger.info("비밀번호 입력 완료")
                
                # 로그인 버튼 클릭 (제공된 XPath 사용)
                login_button = self.driver.find_element(By.XPATH, "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[4]/button[1]")
                login_button.click()
                logger.info("로그인 버튼 클릭 완료")
                
                # 로그인 완료 대기
                time.sleep(5)
                
                # 로그인 성공 확인
                if self._check_login_success():
                    self.is_logged_in = True
                    logger.info("✅ 로그인 성공!")
                    
                    # 로그인 후 페이지 저장
                    with open("denall_after_login_success.html", 'w', encoding='utf-8') as f:
                        f.write(self.driver.page_source)
                    logger.info("로그인 후 페이지 HTML 저장: denall_after_login_success.html")
                    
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
            # 현재 URL 확인
            current_url = self.driver.current_url
            logger.info(f"현재 URL: {current_url}")
            
            # 로그인 성공 지표들 확인
            success_indicators = [
                "로그아웃",
                "마이페이지", 
                "주문내역",
                "songynjn8",  # 사용자명
                "main.do",    # 메인 페이지로 리다이렉트
                "mall.denall.com"  # 쇼핑몰 도메인
            ]
            
            page_text = self.driver.page_source.lower()
            
            for indicator in success_indicators:
                if indicator.lower() in page_text or indicator.lower() in current_url.lower():
                    logger.info(f"로그인 성공 지표 발견: {indicator}")
                    return True
            
            # 로그인 실패 지표들 확인
            failure_indicators = [
                "로그인",
                "아이디",
                "비밀번호",
                "오류",
                "실패"
            ]
            
            for indicator in failure_indicators:
                if indicator.lower() in page_text:
                    logger.warning(f"로그인 실패 지표 발견: {indicator}")
                    return False
            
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
            
            # 쇼핑몰 페이지 저장
            with open("denall_mall_after_login.html", 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            logger.info("쇼핑몰 페이지 HTML 저장: denall_mall_after_login.html")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ 쇼핑몰 이동 오류: {e}")
            return False
    
    def search_products(self, keyword, category="ALL"):
        """상품 검색"""
        if not self.is_logged_in:
            logger.error("❌ 로그인이 필요합니다")
            return []
        
        try:
            logger.info(f"덴올 상품 검색: {keyword} (카테고리: {category})")
            
            # 1. 검색창 찾기 및 검색
            try:
                # 검색창 찾기
                search_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//input[@id='search_word']"))
                )
                search_input.clear()
                search_input.send_keys(keyword)
                logger.info(f"검색어 입력: {keyword}")
                
                # 검색 버튼 클릭
                search_button = self.driver.find_element(By.XPATH, "//a[@id='header_search_btn']")
                search_button.click()
                logger.info("검색 버튼 클릭 완료")
                
                # 검색 결과 로딩 대기
                time.sleep(3)
                
            except Exception as e:
                logger.warning(f"검색창을 통한 검색 실패: {e}")
                # 직접 URL로 검색 시도
                search_url = f"https://mall.denall.com/search/search.do?re_search_word={keyword}"
                self.driver.get(search_url)
                time.sleep(3)
                logger.info(f"직접 URL 검색: {search_url}")
            
            # 2. 검색 결과 페이지 저장
            page_source = self.driver.page_source
            filename = f"denall_search_{keyword}_working.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(page_source)
            logger.info(f"검색 결과 HTML 저장: {filename}")
            
            # 3. 검색 결과 파싱
            return self._parse_search_results(page_source, keyword)
            
        except Exception as e:
            logger.error(f"❌ 검색 오류: {e}")
            return []
    
    def _parse_search_results(self, html_content, keyword):
        """검색 결과 파싱"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            products = []
            
            # 로그인 필요 메시지 확인
            if "로그인 후 이용 가능" in html_content:
                logger.error("❌ 로그인이 필요합니다")
                return []
            
            # 상품 목록 선택자들
            product_selectors = [
                'div.product-list', 'div.item-list', 'div.goods_list', 'div.search_result',
                'div.product-item', 'div.item', 'table tr', '.list_item',
                'div[class*="product"]', 'div[class*="item"]', 'div[class*="goods"]',
                'tr[class*="product"]', 'tr[class*="item"]'
            ]
            
            found_products = False
            for selector in product_selectors:
                product_elements = soup.select(selector)
                if product_elements and len(product_elements) > 1:  # 헤더 제외
                    logger.info(f"상품 목록 발견 (선택자: {selector}): {len(product_elements)}개")
                    found_products = True
                    
                    for i, product in enumerate(product_elements[:20]):  # 최대 20개
                        try:
                            product_info = self._extract_product_info(product, i+1)
                            if product_info:
                                products.append(product_info)
                        except Exception as e:
                            logger.warning(f"상품 {i+1} 파싱 실패: {e}")
                            continue
                    break
            
            if not found_products:
                logger.warning("상품 목록을 찾을 수 없습니다")
                # 전체 HTML에서 상품 관련 정보 찾기
                self._debug_html_structure(soup)
            
            logger.info(f"추출된 상품 수: {len(products)}")
            return products
            
        except Exception as e:
            logger.error(f"❌ 검색 결과 파싱 오류: {e}")
            return []
    
    def _extract_product_info(self, product_element, index):
        """개별 상품 정보 추출"""
        try:
            # 상품명 추출
            name = None
            name_selectors = [
                'h3', 'h4', 'h5', 'strong', 'b', 'a', 'span',
                '.title', '.name', '.product-name', '.item-name',
                'td:nth-child(2)', 'td:nth-child(3)',
                '[class*="title"]', '[class*="name"]'
            ]
            
            for selector in name_selectors:
                name_elem = product_element.select_one(selector)
                if name_elem:
                    name = name_elem.get_text(strip=True)
                    if name and len(name) > 2:
                        break
            
            if not name:
                return None
            
            # 가격 추출
            price = 0
            price_selectors = [
                '.price', '.cost', 'strong', 'b', 'em',
                'span', 'div', '[class*="price"]', '[class*="cost"]',
                'td:nth-child(4)', 'td:nth-child(5)',
                '[class*="won"]', '[class*="원"]'
            ]
            
            for selector in price_selectors:
                price_elem = product_element.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    if price_text and any(char.isdigit() for char in price_text):
                        price_match = re.search(r'[\d,]+', price_text)
                        if price_match:
                            price_str = price_match.group().replace(',', '')
                            try:
                                price = int(price_str)
                                break
                            except ValueError:
                                continue
            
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
                'source': '덴올'
            }
            
            if price > 0:
                logger.info(f"덴올 상품 {index}: {name} - {price:,}원")
            else:
                logger.info(f"덴올 상품 {index}: {name} - 가격 정보 없음")
            
            return product_info
            
        except Exception as e:
            logger.warning(f"상품 정보 추출 실패: {e}")
            return None
    
    def _debug_html_structure(self, soup):
        """HTML 구조 디버깅"""
        logger.info("=== HTML 구조 분석 ===")
        
        # 주요 div 클래스들 찾기
        div_classes = set()
        for div in soup.find_all('div', class_=True):
            div_classes.update(div.get('class', []))
        
        logger.info(f"발견된 div 클래스들: {list(div_classes)[:20]}")
        
        # 테이블 구조 확인
        tables = soup.find_all('table')
        logger.info(f"테이블 개수: {len(tables)}")
        
        for i, table in enumerate(tables[:3]):
            rows = table.find_all('tr')
            logger.info(f"테이블 {i+1}: {len(rows)}행")
            if rows:
                cols = rows[0].find_all(['td', 'th'])
                logger.info(f"  - 첫 번째 행의 열 개수: {len(cols)}")
    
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

def test_denall_working():
    """덴올 Selenium 스크래퍼 테스트"""
    scraper = DenallWorkingScraper(headless=False)  # 디버깅을 위해 headless=False
    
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
                
                # 검색 테스트
                search_keywords = ["마스크", "글러브", "치과용"]
                
                for keyword in search_keywords:
                    print(f"\n--- {keyword} 검색 ---")
                    products = scraper.search_products(keyword)
                    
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
    test_denall_working() 