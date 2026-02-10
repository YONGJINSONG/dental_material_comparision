#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WebDriver 설정 및 테스트 스크립트
다양한 브라우저 설정을 테스트하고 최적의 설정을 찾습니다.
"""

import logging
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('webdriver_setup.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_edge_driver():
    """Edge WebDriver 테스트"""
    logger = logging.getLogger(__name__)
    logger.info("=== Edge WebDriver 테스트 시작 ===")
    
    try:
        from selenium.webdriver.edge.options import Options
        edge_options = Options()
        
        # 기본 옵션
        edge_options.add_argument("--no-sandbox")
        edge_options.add_argument("--disable-dev-shm-usage")
        edge_options.add_argument("--disable-gpu")
        edge_options.add_argument("--window-size=1920,1080")
        
        # Edge LLM 오류 방지
        edge_options.add_argument("--disable-features=EdgeLLM")
        edge_options.add_argument("--disable-features=OnDeviceModel")
        edge_options.add_argument("--disable-logging")
        edge_options.add_argument("--log-level=3")
        edge_options.add_argument("--silent")
        edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        edge_options.add_experimental_option('useAutomationExtension', False)
        
        # User Agent 설정
        edge_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        driver = webdriver.Edge(options=edge_options)
        driver.implicitly_wait(10)
        driver.set_page_load_timeout(30)
        
        # 간단한 테스트
        driver.get("https://www.google.com")
        time.sleep(2)
        
        title = driver.title
        logger.info(f"Edge 테스트 성공 - 페이지 제목: {title}")
        
        driver.quit()
        return True
        
    except Exception as e:
        logger.error(f"Edge WebDriver 테스트 실패: {e}")
        return False

def test_chrome_driver():
    """Chrome WebDriver 테스트"""
    logger = logging.getLogger(__name__)
    logger.info("=== Chrome WebDriver 테스트 시작 ===")
    
    try:
        from selenium.webdriver.chrome.options import Options
        chrome_options = Options()
        
        # 기본 옵션
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # 로깅 비활성화
        chrome_options.add_argument("--disable-logging")
        chrome_options.add_argument("--log-level=3")
        chrome_options.add_argument("--silent")
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # User Agent 설정
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        driver.set_page_load_timeout(30)
        
        # 간단한 테스트
        driver.get("https://www.google.com")
        time.sleep(2)
        
        title = driver.title
        logger.info(f"Chrome 테스트 성공 - 페이지 제목: {title}")
        
        driver.quit()
        return True
        
    except Exception as e:
        logger.error(f"Chrome WebDriver 테스트 실패: {e}")
        return False

def test_firefox_driver():
    """Firefox WebDriver 테스트"""
    logger = logging.getLogger(__name__)
    logger.info("=== Firefox WebDriver 테스트 시작 ===")
    
    try:
        from selenium.webdriver.firefox.options import Options
        firefox_options = Options()
        
        # 기본 옵션
        firefox_options.add_argument("--no-sandbox")
        firefox_options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Firefox(options=firefox_options)
        driver.implicitly_wait(10)
        driver.set_page_load_timeout(30)
        
        # 간단한 테스트
        driver.get("https://www.google.com")
        time.sleep(2)
        
        title = driver.title
        logger.info(f"Firefox 테스트 성공 - 페이지 제목: {title}")
        
        driver.quit()
        return True
        
    except Exception as e:
        logger.error(f"Firefox WebDriver 테스트 실패: {e}")
        return False

def test_edent_site():
    """이덴트 사이트 접근 테스트"""
    logger = logging.getLogger(__name__)
    logger.info("=== 이덴트 사이트 접근 테스트 시작 ===")
    
    # 가장 안정적인 브라우저로 테스트
    browsers = [
        ("Chrome", test_chrome_driver),
        ("Edge", test_edge_driver),
        ("Firefox", test_firefox_driver)
    ]
    
    working_driver = None
    working_browser = None
    
    for browser_name, test_func in browsers:
        if test_func():
            logger.info(f"{browser_name} 브라우저로 이덴트 사이트 테스트 시도")
            
            try:
                if browser_name == "Chrome":
                    from selenium.webdriver.chrome.options import Options
                    options = Options()
                elif browser_name == "Edge":
                    from selenium.webdriver.edge.options import Options
                    options = Options()
                else:  # Firefox
                    from selenium.webdriver.firefox.options import Options
                    options = Options()
                
                # 공통 옵션 설정
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--disable-gpu")
                options.add_argument("--window-size=1920,1080")
                options.add_argument("--disable-logging")
                options.add_argument("--log-level=3")
                options.add_argument("--silent")
                
                if browser_name != "Firefox":
                    options.add_experimental_option('excludeSwitches', ['enable-logging'])
                    options.add_experimental_option('useAutomationExtension', False)
                
                if browser_name == "Chrome":
                    driver = webdriver.Chrome(options=options)
                elif browser_name == "Edge":
                    driver = webdriver.Edge(options=options)
                else:
                    driver = webdriver.Firefox(options=options)
                
                driver.implicitly_wait(10)
                driver.set_page_load_timeout(30)
                
                # 이덴트 사이트 접근 테스트
                logger.info("이덴트 메인 페이지 접근 시도...")
                driver.get("https://www.edent.co.kr")
                time.sleep(3)
                
                title = driver.title
                current_url = driver.current_url
                
                logger.info(f"이덴트 사이트 접근 성공!")
                logger.info(f"페이지 제목: {title}")
                logger.info(f"현재 URL: {current_url}")
                
                # 로그인 페이지 접근 테스트
                logger.info("로그인 페이지 접근 시도...")
                driver.get("https://www.edent.co.kr/member/login.php")
                time.sleep(3)
                
                login_title = driver.title
                login_url = driver.current_url
                
                logger.info(f"로그인 페이지 접근 성공!")
                logger.info(f"로그인 페이지 제목: {login_title}")
                logger.info(f"로그인 페이지 URL: {login_url}")
                
                working_driver = driver
                working_browser = browser_name
                break
                
            except Exception as e:
                logger.error(f"{browser_name}로 이덴트 사이트 접근 실패: {e}")
                try:
                    driver.quit()
                except:
                    pass
    
    if working_driver:
        logger.info(f"=== 테스트 완료: {working_browser} 브라우저 사용 가능 ===")
        working_driver.quit()
        return working_browser
    else:
        logger.error("=== 모든 브라우저 테스트 실패 ===")
        return None

def main():
    """메인 함수"""
    logger = setup_logging()
    
    print("WebDriver 설정 및 테스트")
    print("=" * 50)
    
    # 각 브라우저 테스트
    logger.info("각 브라우저 WebDriver 테스트 시작...")
    
    edge_ok = test_edge_driver()
    chrome_ok = test_chrome_driver()
    firefox_ok = test_firefox_driver()
    
    print("\n브라우저 테스트 결과:")
    print(f"Edge: {'✓' if edge_ok else '✗'}")
    print(f"Chrome: {'✓' if chrome_ok else '✗'}")
    print(f"Firefox: {'✓' if firefox_ok else '✗'}")
    
    # 이덴트 사이트 접근 테스트
    print("\n이덴트 사이트 접근 테스트...")
    working_browser = test_edent_site()
    
    if working_browser:
        print(f"\n✅ 추천 브라우저: {working_browser}")
        print(f"이 브라우저를 사용하여 스크래핑을 진행하세요.")
    else:
        print("\n❌ 모든 브라우저에서 문제가 발생했습니다.")
        print("다음을 확인해주세요:")
        print("1. 브라우저가 최신 버전인지 확인")
        print("2. WebDriver가 올바르게 설치되었는지 확인")
        print("3. 방화벽이나 보안 프로그램이 차단하지 않는지 확인")

if __name__ == "__main__":
    main() 