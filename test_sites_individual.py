#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
각 사이트별 개별 테스트 - 문제 해결
"""

import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementNotInteractableException
from bs4 import BeautifulSoup
import re

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)

def extract_price(price_text):
    """가격 텍스트에서 숫자 추출"""
    if not price_text:
        return 0
    
    price_match = re.search(r'[\d,]+', price_text.replace('원', '').replace(',', ''))
    if price_match:
        return int(price_match.group().replace(',', ''))
    return 0

def test_dvmall_individual():
    """DV몰 개별 테스트"""
    logger = setup_logging()
    logger.info("=== DV몰 개별 테스트 시작 ===")
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        # 1. 메인 페이지로 이동
        driver.get("https://www.dvmall.co.kr")
        time.sleep(5)
        
        # 2. 검색창 찾기
        search_box = None
        search_selectors = [
            "input[name='keyword']",
            "input[name='search']",
            "input[type='text'][placeholder*='검색']",
            "input[type='text'][placeholder*='Search']",
            "#search", "#keyword"
        ]
        
        for selector in search_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        search_box = element
                        logger.info(f"검색창 발견: {selector}")
                        break
                if search_box:
                    break
            except:
                continue
        
        if not search_box:
            logger.error("검색창을 찾을 수 없음")
            return []
        
        # 3. 검색어 입력
        material_name = "마스크"
        search_box.clear()
        search_box.send_keys(material_name)
        time.sleep(2)
        
        # 4. 검색 실행
        from selenium.webdriver.common.keys import Keys
        search_box.send_keys(Keys.RETURN)
        time.sleep(5)
        
        # 5. 검색 결과 확인
        current_url = driver.current_url
        logger.info(f"검색 후 URL: {current_url}")
        
        # 6. 페이지 소스 저장
        with open("dvmall_individual_test.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        logger.info("DV몰 HTML 저장: dvmall_individual_test.html")
        
        # 7. 검색 결과 파싱
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # 다양한 선택자로 상품 찾기
        products = []
        selectors = [
            '[class*="product"]',
            '[class*="item"]',
            'div[class*="product"]',
            'li[class*="product"]',
            'div[class*="item"]',
            'li[class*="item"]'
        ]
        
        for selector in selectors:
            found_products = soup.select(selector)
            if found_products:
                products = found_products
                logger.info(f"상품 컨테이너 발견 ({selector}): {len(products)}개")
                break
        
        results = []
        for i, product in enumerate(products[:10]):
            try:
                name_elem = product.select_one('[class*="name"], h3, h4, a')
                if name_elem:
                    name = name_elem.get_text(strip=True)
                    if name and len(name) > 2:
                        price = 0
                        price_elem = product.select_one('[class*="price"], [class*="cost"], [class*="amount"]')
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            price = extract_price(price_text)
                        
                        if price > 0:
                            results.append({
                                'name': name,
                                'price': price,
                                'site': 'DV몰'
                            })
                            logger.info(f"DV몰 상품 {i+1}: {name} - {price:,}원")
            except:
                continue
        
        logger.info(f"DV몰 검색 완료: {len(results)}개 결과")
        return results
        
    except Exception as e:
        logger.error(f"DV몰 테스트 실패: {e}")
        return []
    finally:
        driver.quit()

def test_bluepharm_individual():
    """블루팜코리아 개별 테스트"""
    logger = setup_logging()
    logger.info("=== 블루팜코리아 개별 테스트 시작 ===")
    
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        # 1. 메인 페이지로 이동
        driver.get("https://bluepharmkorea.co.kr")
        time.sleep(3)
        
        # 2. 검색창 찾기 (더 안정적인 방법)
        search_box = None
        try:
            # JavaScript로 검색창 찾기
            search_box = driver.execute_script("""
                var inputs = document.querySelectorAll('input[type="text"]');
                for (var i = 0; i < inputs.length; i++) {
                    var input = inputs[i];
                    if (input.offsetWidth > 0 && input.offsetHeight > 0) {
                        return input;
                    }
                }
                return null;
            """)
            
            if search_box:
                logger.info("JavaScript로 검색창 발견")
            else:
                logger.warning("JavaScript로 검색창을 찾을 수 없음")
        except:
            pass
        
        if not search_box:
            # 일반적인 방법으로 검색창 찾기
            search_selectors = [
                "input[name='keyword']",
                "input[name='search']",
                "input[type='text']"
            ]
            
            for selector in search_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            search_box = element
                            logger.info(f"검색창 발견: {selector}")
                            break
                    if search_box:
                        break
                except:
                    continue
        
        if not search_box:
            logger.error("검색창을 찾을 수 없음")
            return []
        
        # 3. 검색어 입력 (JavaScript 사용)
        material_name = "마스크"
        try:
            driver.execute_script("arguments[0].value = arguments[1];", search_box, material_name)
            time.sleep(1)
            
            # Enter 키로 검색
            from selenium.webdriver.common.keys import Keys
            search_box.send_keys(Keys.RETURN)
            time.sleep(3)
            
            # 4. 검색 결과 파싱
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # 페이지 소스 저장
            with open("bluepharm_individual_test.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            logger.info("블루팜코리아 HTML 저장: bluepharm_individual_test.html")
            
            # 상품 찾기
            products = soup.select('.product-item, .item, [class*="product"], [class*="item"]')
            
            results = []
            for i, product in enumerate(products[:10]):
                try:
                    name_elem = product.select_one('.product-name, .name, h3, h4, a')
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            results.append({
                                'name': name,
                                'price': 0,
                                'site': '블루팜코리아',
                                'note': '로그인 필요'
                            })
                            logger.info(f"블루팜코리아 상품 {i+1}: {name} - 로그인 필요")
                except:
                    continue
            
            logger.info(f"블루팜코리아 검색 완료: {len(results)}개 결과")
            return results
            
        except Exception as e:
            logger.error(f"블루팜코리아 검색 실행 실패: {e}")
            return []
        
    except Exception as e:
        logger.error(f"블루팜코리아 테스트 실패: {e}")
        return []
    finally:
        driver.quit()

def test_denall_individual():
    """덴올 개별 테스트"""
    logger = setup_logging()
    logger.info("=== 덴올 개별 테스트 시작 ===")
    
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        # 1. 메인 페이지로 이동
        driver.get("https://www.denall.com")
        time.sleep(5)
        
        # 2. 알림창 처리 (덴올의 주요 문제)
        try:
            # JavaScript로 알림창 닫기
            driver.execute_script("""
                // 알림창 닫기
                var alerts = document.querySelectorAll('[class*="alert"], [class*="popup"], [class*="modal"]');
                for (var i = 0; i < alerts.length; i++) {
                    if (alerts[i].style.display !== 'none') {
                        alerts[i].style.display = 'none';
                    }
                }
                
                // ESC 키 이벤트 발생
                var event = new KeyboardEvent('keydown', {
                    'key': 'Escape',
                    'keyCode': 27,
                    'which': 27,
                    'bubbles': true
                });
                document.dispatchEvent(event);
            """)
            time.sleep(2)
            
            # 알림창 닫기 버튼 찾기
            close_buttons = driver.find_elements(By.CSS_SELECTOR, "[class*='close'], [class*='Close'], button[class*='close'], .btn-close")
            for button in close_buttons:
                if button.is_displayed():
                    try:
                        driver.execute_script("arguments[0].click();", button)
                        time.sleep(1)
                    except:
                        pass
            
        except:
            pass
        
        # 3. 검색창 찾기
        search_box = None
        search_selectors = [
            "input[name='keyword']",
            "input[name='search']", 
            "input[name='q']",
            "input[type='text'][placeholder*='검색']",
            "input[type='text'][placeholder*='Search']",
            "#search", "#keyword", "#q"
        ]
        
        for selector in search_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        try:
                            element.clear()
                            search_box = element
                            logger.info(f"검색창 발견: {selector}")
                            break
                        except ElementNotInteractableException:
                            continue
                if search_box:
                    break
            except:
                continue
        
        if not search_box:
            logger.error("검색창을 찾을 수 없음")
            return []
        
        # 4. 검색어 입력 (JavaScript 사용)
        material_name = "마스크"
        try:
            driver.execute_script("arguments[0].value = arguments[1];", search_box, material_name)
            time.sleep(1)
            
            # Enter 키로 검색
            from selenium.webdriver.common.keys import Keys
            search_box.send_keys(Keys.RETURN)
            time.sleep(3)
            
            # 5. 검색 결과 파싱
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # 페이지 소스 저장
            with open("denall_individual_test.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            logger.info("덴올 HTML 저장: denall_individual_test.html")
            
            # 상품 찾기
            products = soup.select('.product-item, .item, [class*="product"], [class*="item"]')
            
            results = []
            for i, product in enumerate(products[:10]):
                try:
                    name_elem = product.select_one('.product-name, .name, h3, h4, a')
                    if name_elem:
                        name = name_elem.get_text(strip=True)
                        if name and len(name) > 2:
                            price = 0
                            price_elem = product.select_one('.price, .cost, .amount, [class*="price"]')
                            if price_elem:
                                price_text = price_elem.get_text(strip=True)
                                price = extract_price(price_text)
                            
                            if price > 0:
                                results.append({
                                    'name': name,
                                    'price': price,
                                    'site': '덴올'
                                })
                                logger.info(f"덴올 상품 {i+1}: {name} - {price:,}원")
                            else:
                                results.append({
                                    'name': name,
                                    'price': 0,
                                    'site': '덴올',
                                    'note': '가격 정보 없음'
                                })
                                logger.info(f"덴올 상품 {i+1}: {name} - 가격 정보 없음")
                except:
                    continue
            
            logger.info(f"덴올 검색 완료: {len(results)}개 결과")
            return results
            
        except Exception as e:
            logger.error(f"덴올 검색 실행 실패: {e}")
            return []
        
    except Exception as e:
        logger.error(f"덴올 테스트 실패: {e}")
        return []
    finally:
        driver.quit()

def main():
    """메인 테스트 함수"""
    print("=== 각 사이트별 개별 테스트 시작 ===")
    
    # DV몰 테스트
    print("\n1. DV몰 테스트")
    dvmall_results = test_dvmall_individual()
    print(f"DV몰 결과: {len(dvmall_results)}개")
    for product in dvmall_results[:3]:
        print(f"  - {product['name']}: {product['price']:,}원")
    
    # 블루팜코리아 테스트
    print("\n2. 블루팜코리아 테스트")
    bluepharm_results = test_bluepharm_individual()
    print(f"블루팜코리아 결과: {len(bluepharm_results)}개")
    for product in bluepharm_results[:3]:
        print(f"  - {product['name']}: {product.get('note', '가격 정보 없음')}")
    
    # 덴올 테스트
    print("\n3. 덴올 테스트")
    denall_results = test_denall_individual()
    print(f"덴올 결과: {len(denall_results)}개")
    for product in denall_results[:3]:
        print(f"  - {product['name']}: {product['price']:,}원")

if __name__ == "__main__":
    main() 