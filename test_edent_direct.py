#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
이덴트 사이트 직접 테스트 스크립트
사용자가 제공한 Selenium 코드를 기반으로 함
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import logging

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('edent_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def setup_driver(headless=False):
    """WebDriver 설정"""
    logger = logging.getLogger(__name__)
    
    # Edge WebDriver 시도
    try:
        edge_options = EdgeOptions()
        if headless:
            edge_options.add_argument("--headless")
        edge_options.add_argument("--no-sandbox")
        edge_options.add_argument("--disable-dev-shm-usage")
        edge_options.add_argument("--disable-gpu")
        edge_options.add_argument("--window-size=1920,1080")
        # Edge LLM 오류 방지를 위한 추가 옵션
        edge_options.add_argument("--disable-features=EdgeLLM")
        edge_options.add_argument("--disable-features=OnDeviceModel")
        edge_options.add_argument("--disable-logging")
        edge_options.add_argument("--log-level=3")
        edge_options.add_argument("--silent")
        edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        edge_options.add_experimental_option('useAutomationExtension', False)
        edge_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        driver = webdriver.Edge(options=edge_options)
        driver.implicitly_wait(10)
        driver.set_page_load_timeout(30)
        logger.info("Edge WebDriver 초기화 성공")
        return driver
    except Exception as e:
        logger.warning(f"Edge WebDriver 초기화 실패: {e}")
    
    # Chrome WebDriver로 폴백
    try:
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        # Chrome 로깅 비활성화
        chrome_options.add_argument("--disable-logging")
        chrome_options.add_argument("--log-level=3")
        chrome_options.add_argument("--silent")
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        driver.set_page_load_timeout(30)
        logger.info("Chrome WebDriver 초기화 성공")
        return driver
    except Exception as e:
        logger.warning(f"Chrome WebDriver 초기화 실패: {e}")
    
    # Firefox로 최종 폴백 시도
    try:
        from selenium.webdriver.firefox.options import Options as FirefoxOptions
        firefox_options = FirefoxOptions()
        if headless:
            firefox_options.add_argument("--headless")
        firefox_options.add_argument("--no-sandbox")
        firefox_options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Firefox(options=firefox_options)
        driver.implicitly_wait(10)
        driver.set_page_load_timeout(30)
        logger.info("Firefox WebDriver 초기화 성공")
        return driver
    except Exception as e:
        logger.error(f"모든 WebDriver 초기화 실패: {e}")
        return None

def test_edent_login_and_extraction():
    """이덴트 로그인 및 제품 가격 추출 테스트"""
    logger = setup_logging()
    driver = None
    
    try:
        logger.info("=== 이덴트 로그인 및 가격 추출 테스트 시작 ===")
        
        # WebDriver 초기화
        driver = setup_driver(headless=False)  # 브라우저 창 표시
        if not driver:
            logger.error("WebDriver 초기화 실패")
            return
        
        # 1. 로그인 페이지로 이동
        logger.info("로그인 페이지로 이동 중...")
        driver.get("https://www.edent.co.kr/member/login.php")
        time.sleep(3)
        
        # 2. 로그인 정보 입력
        logger.info("로그인 정보 입력 중...")
        
        # 사용자 ID 입력
        try:
            userid_field = driver.find_element(By.ID, "userid")
            userid_field.send_keys("YOUR_ID")  # 실제 아이디로 변경
            logger.info("사용자 ID 입력 완료")
        except NoSuchElementException:
            logger.error("사용자 ID 필드를 찾을 수 없습니다")
            return
        except Exception as e:
            logger.error(f"사용자 ID 입력 중 오류: {e}")
            return
        
        # 비밀번호 입력
        try:
            password_field = driver.find_element(By.ID, "passwd")
            password_field.send_keys("YOUR_PASSWORD")  # 실제 비밀번호로 변경
            logger.info("비밀번호 입력 완료")
        except NoSuchElementException:
            logger.error("비밀번호 필드를 찾을 수 없습니다")
            return
        except Exception as e:
            logger.error(f"비밀번호 입력 중 오류: {e}")
            return
        
        # 3. 로그인 버튼 클릭
        try:
            login_btn = driver.find_element(By.ID, "loginBtn")
            login_btn.click()
            logger.info("로그인 버튼 클릭 완료")
        except NoSuchElementException:
            logger.error("로그인 버튼을 찾을 수 없습니다")
            return
        except Exception as e:
            logger.error(f"로그인 버튼 클릭 중 오류: {e}")
            return
        
        # 4. 로그인 후 대기
        logger.info("로그인 처리 대기 중...")
        time.sleep(5)
        
        # 5. 로그인 성공 확인
        current_url = driver.current_url
        logger.info(f"현재 URL: {current_url}")
        
        if "login" not in current_url.lower():
            logger.info("로그인 성공!")
        else:
            logger.warning("로그인 실패 가능성 - 현재 페이지 확인 필요")
        
        # 6. 제품 페이지로 이동
        logger.info("제품 페이지로 이동 중...")
        product_url = "https://www.edent.co.kr/shop/item.php?pd_idx=XXXXX"  # 실제 제품 URL로 변경
        driver.get(product_url)
        time.sleep(3)
        
        # 7. 가격 추출
        logger.info("가격 추출 시도 중...")
        
        # 원본 코드의 선택자 시도
        try:
            price_element = driver.find_element(By.CSS_SELECTOR, ".price-class")
            price_text = price_element.text
            logger.info(f"가격 텍스트 (원본 선택자): {price_text}")
        except NoSuchElementException:
            logger.warning("원본 선택자 '.price-class'로 가격을 찾을 수 없습니다")
            
            # 대체 선택자들 시도
            alternative_selectors = [
                ".price", ".cost", ".amount", ".money", ".won",
                "span.price", "div.price", "strong.price", "em.price",
                ".product-price", ".item-price", ".goods-price",
                "[class*='price']", "[class*='cost']", "[class*='amount']",
                "span", "div", "strong", "em", "b", "i"
            ]
            
            price_found = False
            for selector in alternative_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            text = element.text.strip()
                            if text and any(char.isdigit() for char in text):
                                logger.info(f"가격 후보 발견 (선택자: {selector}): {text}")
                                # 숫자만 추출
                                import re
                                price_match = re.search(r'[\d,]+', text.replace(',', ''))
                                if price_match:
                                    price_str = price_match.group().replace(',', '')
                                    if price_str.isdigit():
                                        price = int(price_str)
                                        if 1 <= price <= 100000000:  # 합리적인 가격 범위
                                            logger.info(f"가격 추출 성공: {price:,}원 (선택자: {selector})")
                                            price_found = True
                                            break
                    if price_found:
                        break
                except Exception as e:
                    continue
            
            if not price_found:
                logger.warning("가격을 찾을 수 없습니다")
        
        # 8. 페이지 정보 출력 (디버깅용)
        logger.info(f"현재 페이지 제목: {driver.title}")
        logger.info(f"현재 페이지 URL: {driver.current_url}")
        
        # 9. 페이지 소스 일부 출력 (디버깅용)
        page_source = driver.page_source
        logger.info(f"페이지 소스 길이: {len(page_source)}")
        
        # 가격 관련 텍스트가 포함된 부분 찾기
        import re
        price_patterns = [
            r'[\d,]+원', r'[\d,]+원', r'가격[:\s]*[\d,]+', r'Price[:\s]*[\d,]+',
            r'[\d,]+[,]*원', r'[\d,]+[,]*WON', r'[\d,]+[,]*₩'
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, page_source, re.IGNORECASE)
            if matches:
                logger.info(f"페이지에서 발견된 가격 패턴 ({pattern}): {matches[:5]}")  # 처음 5개만
        
    except Exception as e:
        logger.error(f"테스트 실행 중 오류: {e}")
    
    finally:
        # 브라우저 종료
        if driver:
            driver.quit()
            logger.info("브라우저 종료")

def test_without_login():
    """로그인 없이 제품 페이지 접근 테스트"""
    logger = setup_logging()
    driver = None
    
    try:
        logger.info("=== 로그인 없이 제품 페이지 접근 테스트 ===")
        
        driver = setup_driver(headless=False)
        if not driver:
            logger.error("WebDriver 초기화 실패")
            return
        
        # 제품 페이지로 직접 이동
        product_url = "https://www.edent.co.kr/shop/item.php?pd_idx=XXXXX"  # 실제 제품 URL로 변경
        driver.get(product_url)
        time.sleep(3)
        
        logger.info(f"페이지 제목: {driver.title}")
        logger.info(f"페이지 URL: {driver.current_url}")
        
        # 가격 정보 찾기 시도
        price_selectors = [
            ".price-class", ".price", ".cost", ".amount", ".money", ".won",
            "span.price", "div.price", "strong.price", "em.price",
            ".product-price", ".item-price", ".goods-price",
            "[class*='price']", "[class*='cost']", "[class*='amount']"
        ]
        
        for selector in price_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed():
                        text = element.text.strip()
                        if text and any(char.isdigit() for char in text):
                            logger.info(f"가격 정보 발견 (선택자: {selector}): {text}")
            except:
                continue
        
    except Exception as e:
        logger.error(f"로그인 없이 테스트 중 오류: {e}")
    
    finally:
        if driver:
            driver.quit()
            logger.info("브라우저 종료")

if __name__ == "__main__":
    print("이덴트 사이트 테스트 스크립트")
    print("=" * 50)
    
    # 실제 사용 시 아래 주석을 해제하고 실행
    # test_edent_login_and_extraction()
    # test_without_login()
    
    print("\n사용 방법:")
    print("1. YOUR_ID와 YOUR_PASSWORD를 실제 값으로 변경")
    print("2. product_url을 실제 제품 URL로 변경")
    print("3. 원하는 테스트 함수의 주석을 해제하고 실행")
    print("\n주의사항:")
    print("- 실제 계정 정보를 사용하기 전에 테스트 계정으로 먼저 시도하세요")
    print("- 웹사이트의 이용약관을 준수하세요")
    print("- 과도한 요청을 피하여 서버에 부하를 주지 마세요")
    print("\n로그 파일: edent_test.log") 