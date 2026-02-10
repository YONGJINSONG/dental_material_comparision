#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 로그인 후 검색 기능 테스트 스크립트
로그인 후 검색창의 정확한 선택자를 찾기 위한 테스트 도구
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import logging

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bluepharm_login_search_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def setup_driver():
    """WebDriver 설정"""
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    edge_options.add_argument("--disable-features=EdgeLLM")
    edge_options.add_argument("--disable-features=OnDeviceModel")
    edge_options.add_argument("--disable-logging")
    edge_options.add_argument("--log-level=3")
    edge_options.add_argument("--silent")
    edge_options.add_experimental_option('excludeSwitches', ['enable-logging'])
    edge_options.add_experimental_option('useAutomationExtension', False)
    
    try:
        driver = webdriver.Edge(options=edge_options)
        driver.implicitly_wait(10)
        driver.set_page_load_timeout(30)
        return driver
    except Exception as e:
        print(f"Edge WebDriver 초기화 실패: {e}")
        return None

def wait_for_manual_login(driver, logger, timeout=60):
    """수동 로그인 대기"""
    logger.info(f"수동 로그인을 위해 {timeout}초 대기 중...")
    logger.info("브라우저에서 직접 로그인을 완료해주세요.")
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            # 로그인 완료 확인 (로그인 후 나타나는 요소들)
            login_indicators = [
                "a[href*='logout']", "a:contains('로그아웃')", ".logout", "#logout",
                ".user-info", ".member-info", ".login-user", ".user-name",
                "a[href*='mypage']", "a[href*='member']", ".mypage", "#mypage"
            ]
            
            for selector in login_indicators:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed():
                            logger.info("✅ 로그인 완료 감지!")
                            return True
                except:
                    continue
            
            time.sleep(2)
            
        except Exception as e:
            logger.warning(f"로그인 상태 확인 중 오류: {e}")
            time.sleep(2)
    
    logger.warning("로그인 대기 시간 초과")
    return False

def find_search_after_login(driver, logger):
    """로그인 후 검색 기능 찾기"""
    logger.info("=== 로그인 후 검색 기능 찾기 ===")
    
    # 검색 관련 요소들 찾기
    search_inputs = driver.find_elements(By.CSS_SELECTOR, 
        "input[type='text'], input[type='search'], input[name*='search'], input[name*='keyword'], input[placeholder*='검색']")
    
    logger.info(f"검색 관련 input 요소 수: {len(search_inputs)}")
    
    search_candidates = []
    for i, input_elem in enumerate(search_inputs):
        try:
            input_type = input_elem.get_attribute('type') or ''
            input_name = input_elem.get_attribute('name') or ''
            input_id = input_elem.get_attribute('id') or ''
            input_class = input_elem.get_attribute('class') or ''
            input_placeholder = input_elem.get_attribute('placeholder') or ''
            
            if input_elem.is_displayed() and input_elem.is_enabled():
                search_candidates.append({
                    'index': i,
                    'type': input_type,
                    'name': input_name,
                    'id': input_id,
                    'class': input_class,
                    'placeholder': input_placeholder,
                    'element': input_elem
                })
                logger.info(f"검색 후보 {i+1}: type='{input_type}', name='{input_name}', id='{input_id}', placeholder='{input_placeholder}'")
        except Exception as e:
            logger.warning(f"검색 요소 {i} 분석 실패: {e}")
    
    # 검색 버튼 찾기
    search_buttons = driver.find_elements(By.CSS_SELECTOR,
        "input[type='submit'], button[type='submit'], input[value*='검색'], button:contains('검색'), .btn_search, #btn_search")
    
    logger.info(f"검색 버튼 후보 수: {len(search_buttons)}")
    
    button_candidates = []
    for i, btn_elem in enumerate(search_buttons):
        try:
            if btn_elem.is_displayed() and btn_elem.is_enabled():
                btn_type = btn_elem.tag_name
                btn_value = btn_elem.get_attribute('value') or ''
                btn_text = btn_elem.text or ''
                btn_id = btn_elem.get_attribute('id') or ''
                btn_class = btn_elem.get_attribute('class') or ''
                
                button_candidates.append({
                    'index': i,
                    'type': btn_type,
                    'value': btn_value,
                    'text': btn_text,
                    'id': btn_id,
                    'class': btn_class,
                    'element': btn_elem
                })
                logger.info(f"검색 버튼 후보 {i+1}: type='{btn_type}', value='{btn_value}', text='{btn_text}', id='{btn_id}'")
        except Exception as e:
            logger.warning(f"검색 버튼 {i} 분석 실패: {e}")
    
    return search_candidates, button_candidates

def test_search_functionality(driver, logger, search_candidates, button_candidates):
    """검색 기능 테스트"""
    logger.info("=== 검색 기능 테스트 ===")
    
    if not search_candidates:
        logger.warning("검색창 후보가 없습니다.")
        return False
    
    # 첫 번째 검색창 후보로 테스트
    search_elem = search_candidates[0]['element']
    search_selector = f"input[name='{search_candidates[0]['name']}']" if search_candidates[0]['name'] else f"#{search_candidates[0]['id']}"
    
    try:
        logger.info(f"검색창 테스트: {search_selector}")
        
        # 검색어 입력
        search_elem.clear()
        search_elem.send_keys("임플란트")
        logger.info("검색어 '임플란트' 입력 완료")
        
        # 검색 버튼 클릭 또는 Enter 키
        if button_candidates:
            button_elem = button_candidates[0]['element']
            button_elem.click()
            logger.info("검색 버튼 클릭 완료")
        else:
            # Enter 키로 검색
            from selenium.webdriver.common.keys import Keys
            search_elem.send_keys(Keys.RETURN)
            logger.info("Enter 키로 검색 실행")
        
        time.sleep(3)
        
        # 검색 결과 확인
        current_url = driver.current_url
        page_title = driver.title
        
        logger.info(f"검색 후 URL: {current_url}")
        logger.info(f"검색 후 제목: {page_title}")
        
        # 검색 결과 페이지에서 상품 목록 확인
        product_elements = driver.find_elements(By.CSS_SELECTOR, 
            "div.product, div.item, div.goods, li.product, .product-item, .item-box, .goods-item")
        
        if product_elements:
            logger.info(f"✅ 검색 성공! 상품 {len(product_elements)}개 발견")
            return True
        else:
            logger.warning("검색 결과에서 상품을 찾을 수 없습니다.")
            return False
            
    except Exception as e:
        logger.error(f"검색 기능 테스트 실패: {e}")
        return False

def main():
    """메인 함수"""
    logger = setup_logging()
    logger.info("블루팜코리아 로그인 후 검색 기능 테스트 시작")
    
    driver = setup_driver()
    if not driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 블루팜코리아 메인 페이지 접근
        logger.info("블루팜코리아 메인 페이지 접근...")
        driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(3)
        
        # 수동 로그인 대기
        if not wait_for_manual_login(driver, logger):
            logger.error("로그인 실패 또는 시간 초과")
            return
        
        logger.info("로그인 완료! 검색 기능 분석 시작...")
        time.sleep(2)
        
        # 로그인 후 검색 기능 찾기
        search_candidates, button_candidates = find_search_after_login(driver, logger)
        
        if search_candidates:
            logger.info(f"검색창 후보 {len(search_candidates)}개 발견")
            
            # 검색 기능 테스트
            test_result = test_search_functionality(driver, logger, search_candidates, button_candidates)
            
            if test_result:
                logger.info("🎉 검색 기능 테스트 성공!")
                
                # 권장 선택자 제안
                logger.info("=== 권장 선택자 ===")
                for i, candidate in enumerate(search_candidates[:3]):
                    if candidate['name']:
                        logger.info(f"검색창 선택자 {i+1}: input[name='{candidate['name']}']")
                    elif candidate['id']:
                        logger.info(f"검색창 선택자 {i+1}: #{candidate['id']}")
                    elif candidate['class']:
                        logger.info(f"검색창 선택자 {i+1}: .{candidate['class'].replace(' ', '.')}")
                
                for i, candidate in enumerate(button_candidates[:3]):
                    if candidate['id']:
                        logger.info(f"검색 버튼 선택자 {i+1}: #{candidate['id']}")
                    elif candidate['class']:
                        logger.info(f"검색 버튼 선택자 {i+1}: .{candidate['class'].replace(' ', '.')}")
                    elif candidate['value']:
                        logger.info(f"검색 버튼 선택자 {i+1}: input[value='{candidate['value']}']")
            else:
                logger.warning("검색 기능 테스트 실패")
        else:
            logger.warning("로그인 후에도 검색창을 찾을 수 없습니다.")
        
    except Exception as e:
        logger.error(f"테스트 중 오류 발생: {e}")
    
    finally:
        logger.info("테스트 완료. 브라우저는 수동으로 닫아주세요.")
        # driver.quit()  # 수동 확인을 위해 브라우저 유지

if __name__ == "__main__":
    main() 