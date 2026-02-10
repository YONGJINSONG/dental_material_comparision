#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 로그인 페이지 분석 스크립트
로그인 폼 필드들의 정확한 선택자를 찾기 위한 분석 도구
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
            logging.FileHandler('bluepharm_login_analysis.log', encoding='utf-8'),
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

def analyze_login_page(driver, logger):
    """로그인 페이지 분석"""
    logger.info("=== 블루팜코리아 로그인 페이지 분석 ===")
    
    # 로그인 페이지로 직접 이동
    login_url = "https://bluepharmkorea.co.kr/member/login.php"
    logger.info(f"로그인 페이지 접근: {login_url}")
    driver.get(login_url)
    time.sleep(5)
    
    # 페이지 정보 출력
    title = driver.title
    current_url = driver.current_url
    logger.info(f"페이지 제목: {title}")
    logger.info(f"현재 URL: {current_url}")
    
    # 모든 input 요소 찾기
    all_inputs = driver.find_elements(By.TAG_NAME, "input")
    logger.info(f"전체 input 요소 수: {len(all_inputs)}")
    
    # 로그인 관련 input 요소들
    login_inputs = []
    for i, input_elem in enumerate(all_inputs):
        try:
            input_type = input_elem.get_attribute('type') or ''
            input_name = input_elem.get_attribute('name') or ''
            input_id = input_elem.get_attribute('id') or ''
            input_class = input_elem.get_attribute('class') or ''
            input_placeholder = input_elem.get_attribute('placeholder') or ''
            input_value = input_elem.get_attribute('value') or ''
            
            # 로그인 관련 키워드가 포함된 요소 찾기
            login_keywords = ['login', 'user', 'id', 'password', 'pass', 'pwd', '아이디', '비밀번호', '로그인']
            is_login_related = any(keyword in input_name.lower() or 
                                 keyword in input_id.lower() or 
                                 keyword in input_class.lower() or 
                                 keyword in input_placeholder.lower() 
                                 for keyword in login_keywords)
            
            if is_login_related or input_type in ['text', 'password', 'email']:
                login_inputs.append({
                    'index': i,
                    'type': input_type,
                    'name': input_name,
                    'id': input_id,
                    'class': input_class,
                    'placeholder': input_placeholder,
                    'value': input_value,
                    'displayed': input_elem.is_displayed(),
                    'enabled': input_elem.is_enabled()
                })
                
        except Exception as e:
            logger.warning(f"input 요소 {i} 분석 실패: {e}")
    
    logger.info(f"로그인 관련 input 요소 수: {len(login_inputs)}")
    
    # 로그인 관련 요소들 출력
    for i, elem_info in enumerate(login_inputs):
        logger.info(f"로그인 요소 {i+1}:")
        logger.info(f"  - type: {elem_info['type']}")
        logger.info(f"  - name: {elem_info['name']}")
        logger.info(f"  - id: {elem_info['id']}")
        logger.info(f"  - class: {elem_info['class']}")
        logger.info(f"  - placeholder: {elem_info['placeholder']}")
        logger.info(f"  - displayed: {elem_info['displayed']}")
        logger.info(f"  - enabled: {elem_info['enabled']}")
        logger.info("")
    
    return login_inputs

def analyze_login_buttons(driver, logger):
    """로그인 버튼 분석"""
    logger.info("=== 로그인 버튼 분석 ===")
    
    # 로그인 버튼 후보들
    button_candidates = []
    
    # input type="submit" 또는 "button"
    submit_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='button']")
    for i, elem in enumerate(submit_inputs):
        try:
            value = elem.get_attribute('value') or ''
            name = elem.get_attribute('name') or ''
            id_attr = elem.get_attribute('id') or ''
            class_attr = elem.get_attribute('class') or ''
            
            if any(keyword in value.lower() or keyword in name.lower() or keyword in id_attr.lower() or keyword in class_attr.lower() 
                  for keyword in ['login', '로그인', 'submit', '확인', 'btn']):
                button_candidates.append({
                    'type': 'input',
                    'tag': 'input',
                    'value': value,
                    'name': name,
                    'id': id_attr,
                    'class': class_attr,
                    'displayed': elem.is_displayed(),
                    'enabled': elem.is_enabled()
                })
        except:
            continue
    
    # button 태그들
    buttons = driver.find_elements(By.TAG_NAME, "button")
    for i, elem in enumerate(buttons):
        try:
            text = elem.text or ''
            name = elem.get_attribute('name') or ''
            id_attr = elem.get_attribute('id') or ''
            class_attr = elem.get_attribute('class') or ''
            onclick = elem.get_attribute('onclick') or ''
            
            if any(keyword in text.lower() or keyword in name.lower() or keyword in id_attr.lower() or keyword in class_attr.lower() or keyword in onclick.lower()
                  for keyword in ['login', '로그인', 'submit', '확인', 'btn']):
                button_candidates.append({
                    'type': 'button',
                    'tag': 'button',
                    'text': text,
                    'name': name,
                    'id': id_attr,
                    'class': class_attr,
                    'onclick': onclick,
                    'displayed': elem.is_displayed(),
                    'enabled': elem.is_enabled()
                })
        except:
            continue
    
    logger.info(f"로그인 버튼 후보 수: {len(button_candidates)}")
    
    # 로그인 버튼 후보들 출력
    for i, btn_info in enumerate(button_candidates):
        logger.info(f"로그인 버튼 후보 {i+1}:")
        logger.info(f"  - type: {btn_info['type']}")
        logger.info(f"  - tag: {btn_info['tag']}")
        if 'text' in btn_info:
            logger.info(f"  - text: {btn_info['text']}")
        if 'value' in btn_info:
            logger.info(f"  - value: {btn_info['value']}")
        logger.info(f"  - name: {btn_info['name']}")
        logger.info(f"  - id: {btn_info['id']}")
        logger.info(f"  - class: {btn_info['class']}")
        if 'onclick' in btn_info:
            logger.info(f"  - onclick: {btn_info['onclick']}")
        logger.info(f"  - displayed: {btn_info['displayed']}")
        logger.info(f"  - enabled: {btn_info['enabled']}")
        logger.info("")
    
    return button_candidates

def test_login_form(driver, logger, login_inputs, button_candidates):
    """로그인 폼 테스트"""
    logger.info("=== 로그인 폼 테스트 ===")
    
    if not login_inputs:
        logger.warning("로그인 입력 필드를 찾을 수 없습니다.")
        return False
    
    # 아이디 입력 필드 찾기
    id_field = None
    for elem_info in login_inputs:
        if elem_info['type'] == 'text' and elem_info['displayed'] and elem_info['enabled']:
            if any(keyword in elem_info['name'].lower() or keyword in elem_info['id'].lower() or keyword in elem_info['placeholder'].lower()
                  for keyword in ['id', 'user', 'login', '아이디']):
                id_field = elem_info
                break
    
    # 비밀번호 입력 필드 찾기
    pw_field = None
    for elem_info in login_inputs:
        if elem_info['type'] == 'password' and elem_info['displayed'] and elem_info['enabled']:
            if any(keyword in elem_info['name'].lower() or keyword in elem_info['id'].lower() or keyword in elem_info['placeholder'].lower()
                  for keyword in ['password', 'pass', 'pwd', '비밀번호']):
                pw_field = elem_info
                break
    
    if id_field and pw_field:
        logger.info("✅ 아이디/비밀번호 입력 필드 발견!")
        logger.info(f"아이디 필드: name='{id_field['name']}', id='{id_field['id']}'")
        logger.info(f"비밀번호 필드: name='{pw_field['name']}', id='{pw_field['id']}'")
        
        # 권장 선택자 제안
        logger.info("=== 권장 선택자 ===")
        if id_field['name']:
            logger.info(f"아이디 선택자: input[name='{id_field['name']}']")
        elif id_field['id']:
            logger.info(f"아이디 선택자: #{id_field['id']}")
        
        if pw_field['name']:
            logger.info(f"비밀번호 선택자: input[name='{pw_field['name']}']")
        elif pw_field['id']:
            logger.info(f"비밀번호 선택자: #{pw_field['id']}")
        
        return True
    else:
        logger.warning("❌ 아이디 또는 비밀번호 입력 필드를 찾을 수 없습니다.")
        return False

def main():
    """메인 함수"""
    logger = setup_logging()
    logger.info("블루팜코리아 로그인 페이지 분석 시작")
    
    driver = setup_driver()
    if not driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 로그인 페이지 분석
        login_inputs = analyze_login_page(driver, logger)
        logger.info("")
        
        # 로그인 버튼 분석
        button_candidates = analyze_login_buttons(driver, logger)
        logger.info("")
        
        # 로그인 폼 테스트
        test_result = test_login_form(driver, logger, login_inputs, button_candidates)
        
        if test_result:
            logger.info("🎉 로그인 폼 분석 완료!")
        else:
            logger.warning("⚠️ 로그인 폼 분석에 문제가 있습니다.")
        
    except Exception as e:
        logger.error(f"분석 중 오류 발생: {e}")
    
    finally:
        driver.quit()
        logger.info("분석 완료")

if __name__ == "__main__":
    main() 