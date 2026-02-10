#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 로그인 폼 분석 스크립트
로그인 버튼을 클릭하여 실제 로그인 폼을 찾고 분석
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
import time
import logging
from selenium.webdriver.common.keys import Keys

def setup_logging():
    """로깅 설정"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bluepharm_login_form_test.log', encoding='utf-8'),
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

def find_and_click_login_button(driver, logger):
    """로그인 버튼 찾기 및 클릭"""
    logger.info("=== 로그인 버튼 찾기 및 클릭 ===")
    
    # 블루팜코리아 메인 페이지 접근
    logger.info("블루팜코리아 메인 페이지 접근...")
    driver.get("https://bluepharmkorea.co.kr/")
    time.sleep(5)
    
    # 로그인 버튼 찾기
    login_button = None
    
    # 텍스트가 "로그인"인 버튼 찾기
    buttons = driver.find_elements(By.TAG_NAME, "button")
    for button in buttons:
        try:
            if button.text.strip() == "로그인" and button.is_displayed():
                login_button = button
                break
        except:
            continue
    
    if login_button:
        logger.info("✅ 로그인 버튼 발견!")
        logger.info("로그인 버튼 클릭...")
        login_button.click()
        time.sleep(5)
        return True
    else:
        logger.warning("⚠️ 로그인 버튼을 찾을 수 없습니다.")
        return False

def analyze_login_form(driver, logger):
    """로그인 폼 분석"""
    logger.info("=== 로그인 폼 분석 ===")
    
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
            login_keywords = ['login', 'user', 'id', 'password', 'pass', 'pwd', '아이디', '비밀번호', '로그인', 'email']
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

def find_login_submit_button(driver, logger):
    """로그인 제출 버튼 찾기"""
    logger.info("=== 로그인 제출 버튼 찾기 ===")
    
    # input type="submit" 또는 "button"
    submit_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='button']")
    logger.info(f"submit/button input 요소 수: {len(submit_inputs)}")
    
    for i, elem in enumerate(submit_inputs):
        try:
            value = elem.get_attribute('value') or ''
            name = elem.get_attribute('name') or ''
            id_attr = elem.get_attribute('id') or ''
            class_attr = elem.get_attribute('class') or ''
            
            logger.info(f"submit input {i+1}: value='{value}', name='{name}', id='{id_attr}', class='{class_attr}'")
            
            if any(keyword in value.lower() or keyword in name.lower() or keyword in id_attr.lower() or keyword in class_attr.lower() 
                  for keyword in ['login', '로그인', 'submit', '확인', 'btn']):
                logger.info(f"✅ 로그인 제출 버튼 후보 발견: {value}")
                
        except Exception as e:
            logger.warning(f"submit input {i+1} 분석 실패: {e}")
    
    # button 태그들
    buttons = driver.find_elements(By.TAG_NAME, "button")
    logger.info(f"button 태그 요소 수: {len(buttons)}")
    
    for i, elem in enumerate(buttons):
        try:
            text = elem.text or ''
            name = elem.get_attribute('name') or ''
            id_attr = elem.get_attribute('id') or ''
            class_attr = elem.get_attribute('class') or ''
            onclick = elem.get_attribute('onclick') or ''
            
            logger.info(f"button {i+1}: text='{text}', name='{name}', id='{id_attr}', class='{class_attr}'")
            
            if any(keyword in text.lower() or keyword in name.lower() or keyword in id_attr.lower() or keyword in class_attr.lower() or keyword in onclick.lower()
                  for keyword in ['login', '로그인', 'submit', '확인', 'btn']):
                logger.info(f"✅ 로그인 제출 버튼 후보 발견: {text}")
                
        except Exception as e:
            logger.warning(f"button {i+1} 분석 실패: {e}")

def test_login_with_credentials(driver, logger, login_inputs):
    """실제 로그인 정보로 로그인 테스트"""
    logger.info("=== 실제 로그인 정보로 로그인 테스트 ===")
    
    # 로그인 정보
    username = "songynjn"
    password = "Song@1009"
    
    # 아이디 입력 필드 찾기
    id_field = None
    for elem_info in login_inputs:
        if elem_info['type'] == 'text' and elem_info['displayed'] and elem_info['enabled']:
            if any(keyword in elem_info['name'].lower() or keyword in elem_info['id'].lower() or keyword in elem_info['placeholder'].lower()
                  for keyword in ['id', 'user', 'login', '아이디', 'email']):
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
    
    if not id_field or not pw_field:
        logger.warning("❌ 아이디 또는 비밀번호 입력 필드를 찾을 수 없습니다.")
        return False
    
    logger.info(f"아이디 필드: name='{id_field['name']}', id='{id_field['id']}'")
    logger.info(f"비밀번호 필드: name='{pw_field['name']}', id='{pw_field['id']}'")
    
    try:
        # 아이디 입력
        if id_field['name']:
            id_selector = f"input[name='{id_field['name']}']"
        elif id_field['id']:
            id_selector = f"#{id_field['id']}"
        else:
            logger.warning("아이디 필드 선택자를 만들 수 없습니다.")
            return False
        
        id_element = driver.find_element(By.CSS_SELECTOR, id_selector)
        id_element.clear()
        id_element.send_keys(username)
        logger.info("✅ 아이디 입력 완료")
        
        # 비밀번호 입력
        if pw_field['name']:
            pw_selector = f"input[name='{pw_field['name']}']"
        elif pw_field['id']:
            pw_selector = f"#{pw_field['id']}"
        else:
            logger.warning("비밀번호 필드 선택자를 만들 수 없습니다.")
            return False
        
        pw_element = driver.find_element(By.CSS_SELECTOR, pw_selector)
        pw_element.clear()
        pw_element.send_keys(password)
        logger.info("✅ 비밀번호 입력 완료")
        
        # 로그인 버튼 클릭
        time.sleep(2)
        
        # 제출 버튼 찾기 및 클릭
        submit_buttons = driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], button")
        login_clicked = False
        
        for button in submit_buttons:
            try:
                if button.is_displayed() and button.is_enabled():
                    button_text = button.text or button.get_attribute('value') or ''
                    if any(keyword in button_text.lower() for keyword in ['login', '로그인', 'submit', '확인']):
                        logger.info(f"로그인 버튼 클릭: {button_text}")
                        button.click()
                        login_clicked = True
                        break
            except:
                continue
        
        if not login_clicked:
            logger.warning("⚠️ 로그인 버튼을 찾을 수 없어 Enter 키를 시도합니다.")
            pw_element.send_keys(Keys.RETURN)
        
        time.sleep(5)
        
        # 로그인 결과 확인
        current_url = driver.current_url
        title = driver.title
        
        logger.info(f"로그인 후 URL: {current_url}")
        logger.info(f"로그인 후 제목: {title}")
        
        # 로그인 성공 여부 판단
        if 'login' not in current_url.lower() and 'member' not in current_url.lower():
            logger.info("✅ 로그인 성공으로 판단됩니다!")
            return True
        else:
            logger.warning("⚠️ 로그인 실패로 판단됩니다.")
            return False
        
    except Exception as e:
        logger.error(f"로그인 테스트 중 오류 발생: {e}")
        return False

def main():
    """메인 함수"""
    logger = setup_logging()
    logger.info("블루팜코리아 로그인 폼 분석 시작")
    
    driver = setup_driver()
    if not driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 로그인 버튼 찾기 및 클릭
        if find_and_click_login_button(driver, logger):
            logger.info("")
            
            # 로그인 폼 분석
            login_inputs = analyze_login_form(driver, logger)
            logger.info("")
            
            # 로그인 제출 버튼 찾기
            find_login_submit_button(driver, logger)
            logger.info("")
            
            if login_inputs:
                # 실제 로그인 테스트
                login_result = test_login_with_credentials(driver, logger, login_inputs)
                
                if login_result:
                    logger.info("🎉 블루팜코리아 로그인 성공!")
                else:
                    logger.warning("⚠️ 블루팜코리아 로그인 실패")
            else:
                logger.warning("⚠️ 로그인 폼을 찾을 수 없습니다.")
        else:
            logger.warning("⚠️ 로그인 버튼을 찾을 수 없습니다.")
        
    except Exception as e:
        logger.error(f"분석 중 오류 발생: {e}")
    
    finally:
        driver.quit()
        logger.info("분석 완료")

if __name__ == "__main__":
    main() 