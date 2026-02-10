#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 로그인 페이지 찾기 스크립트
메인 페이지에서 로그인 버튼을 찾아 실제 로그인 페이지로 이동
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
import time
import logging

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bluepharm_login_finder.log', encoding='utf-8'),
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

def find_login_button(driver, logger):
    """메인 페이지에서 로그인 버튼 찾기"""
    logger.info("=== 메인 페이지에서 로그인 버튼 찾기 ===")
    
    # 블루팜코리아 메인 페이지 접근
    logger.info("블루팜코리아 메인 페이지 접근...")
    driver.get("https://bluepharmkorea.co.kr/")
    time.sleep(5)
    
    # 페이지 정보 출력
    title = driver.title
    current_url = driver.current_url
    logger.info(f"페이지 제목: {title}")
    logger.info(f"현재 URL: {current_url}")
    
    # 로그인 관련 링크/버튼 찾기
    login_elements = []
    
    # 모든 링크에서 로그인 관련 찾기
    all_links = driver.find_elements(By.TAG_NAME, "a")
    logger.info(f"전체 링크 수: {len(all_links)}")
    
    for i, link in enumerate(all_links):
        try:
            href = link.get_attribute('href') or ''
            text = link.text or ''
            title_attr = link.get_attribute('title') or ''
            class_attr = link.get_attribute('class') or ''
            id_attr = link.get_attribute('id') or ''
            
            # 로그인 관련 키워드가 포함된 링크 찾기
            login_keywords = ['login', '로그인', 'member', '회원', 'signin', 'sign-in']
            is_login_related = any(keyword in href.lower() or 
                                 keyword in text.lower() or 
                                 keyword in title_attr.lower() or 
                                 keyword in class_attr.lower() or 
                                 keyword in id_attr.lower() 
                                 for keyword in login_keywords)
            
            if is_login_related and href and href != '#' and 'javascript:' not in href:
                login_elements.append({
                    'type': 'link',
                    'href': href,
                    'text': text,
                    'title': title_attr,
                    'class': class_attr,
                    'id': id_attr,
                    'element': link,
                    'displayed': link.is_displayed()
                })
                
        except Exception as e:
            continue
    
    # 모든 버튼에서 로그인 관련 찾기
    all_buttons = driver.find_elements(By.TAG_NAME, "button")
    logger.info(f"전체 버튼 수: {len(all_buttons)}")
    
    for i, button in enumerate(all_buttons):
        try:
            text = button.text or ''
            onclick = button.get_attribute('onclick') or ''
            class_attr = button.get_attribute('class') or ''
            id_attr = button.get_attribute('id') or ''
            
            # 로그인 관련 키워드가 포함된 버튼 찾기
            login_keywords = ['login', '로그인', 'member', '회원', 'signin', 'sign-in']
            is_login_related = any(keyword in text.lower() or 
                                 keyword in onclick.lower() or 
                                 keyword in class_attr.lower() or 
                                 keyword in id_attr.lower() 
                                 for keyword in login_keywords)
            
            if is_login_related and button.is_displayed():
                login_elements.append({
                    'type': 'button',
                    'text': text,
                    'onclick': onclick,
                    'class': class_attr,
                    'id': id_attr,
                    'element': button,
                    'displayed': button.is_displayed()
                })
                
        except Exception as e:
            continue
    
    logger.info(f"로그인 관련 요소 수: {len(login_elements)}")
    
    # 로그인 관련 요소들 출력
    for i, elem_info in enumerate(login_elements):
        logger.info(f"로그인 요소 {i+1}:")
        logger.info(f"  - type: {elem_info['type']}")
        if 'href' in elem_info:
            logger.info(f"  - href: {elem_info['href']}")
        if 'text' in elem_info:
            logger.info(f"  - text: {elem_info['text']}")
        if 'onclick' in elem_info:
            logger.info(f"  - onclick: {elem_info['onclick']}")
        logger.info(f"  - class: {elem_info['class']}")
        logger.info(f"  - id: {elem_info['id']}")
        logger.info(f"  - displayed: {elem_info['displayed']}")
        logger.info("")
    
    return login_elements

def test_login_page_access(driver, logger, login_elements):
    """로그인 페이지 접근 테스트"""
    logger.info("=== 로그인 페이지 접근 테스트 ===")
    
    if not login_elements:
        logger.warning("로그인 관련 요소를 찾을 수 없습니다.")
        return False
    
    # 첫 번째 로그인 요소로 테스트
    test_element = login_elements[0]
    logger.info(f"첫 번째 로그인 요소 테스트: {test_element['type']}")
    
    try:
        if test_element['type'] == 'link':
            href = test_element['href']
            logger.info(f"링크 클릭: {href}")
            test_element['element'].click()
        elif test_element['type'] == 'button':
            logger.info("버튼 클릭")
            test_element['element'].click()
        
        time.sleep(5)
        
        # 페이지 정보 확인
        title = driver.title
        current_url = driver.current_url
        
        logger.info(f"클릭 후 페이지 제목: {title}")
        logger.info(f"클릭 후 현재 URL: {current_url}")
        
        # 로그인 폼 확인
        login_inputs = driver.find_elements(By.CSS_SELECTOR, 
            "input[type='text'], input[type='password'], input[type='email']")
        
        logger.info(f"로그인 관련 input 요소 수: {len(login_inputs)}")
        
        if login_inputs:
            logger.info("✅ 로그인 폼 발견!")
            for i, elem in enumerate(login_inputs[:3]):
                try:
                    input_type = elem.get_attribute('type') or ''
                    input_name = elem.get_attribute('name') or ''
                    input_id = elem.get_attribute('id') or ''
                    input_placeholder = elem.get_attribute('placeholder') or ''
                    logger.info(f"  input {i+1}: type='{input_type}', name='{input_name}', id='{input_id}', placeholder='{input_placeholder}'")
                except:
                    continue
            return True
        else:
            logger.warning("⚠️ 로그인 폼을 찾을 수 없습니다.")
            return False
            
    except Exception as e:
        logger.error(f"로그인 페이지 접근 테스트 실패: {e}")
        return False

def main():
    """메인 함수"""
    logger = setup_logging()
    logger.info("블루팜코리아 로그인 페이지 찾기 시작")
    
    driver = setup_driver()
    if not driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 로그인 버튼 찾기
        login_elements = find_login_button(driver, logger)
        logger.info("")
        
        if login_elements:
            # 로그인 페이지 접근 테스트
            test_result = test_login_page_access(driver, logger, login_elements)
            
            if test_result:
                logger.info("🎉 로그인 페이지 찾기 성공!")
            else:
                logger.warning("⚠️ 로그인 페이지 접근에 문제가 있습니다.")
        else:
            logger.warning("⚠️ 로그인 관련 요소를 찾을 수 없습니다.")
        
    except Exception as e:
        logger.error(f"분석 중 오류 발생: {e}")
    
    finally:
        driver.quit()
        logger.info("분석 완료")

if __name__ == "__main__":
    main() 