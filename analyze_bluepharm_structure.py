#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 사이트 구조 분석 스크립트
검색창과 관련 요소들의 정확한 선택자를 찾기 위한 분석 도구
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
            logging.FileHandler('bluepharm_analysis.log', encoding='utf-8'),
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

def analyze_search_elements(driver, logger):
    """검색 관련 요소 분석"""
    logger.info("=== 검색 관련 요소 분석 시작 ===")
    
    # 모든 input 요소 찾기
    all_inputs = driver.find_elements(By.TAG_NAME, "input")
    logger.info(f"전체 input 요소 수: {len(all_inputs)}")
    
    # 검색 관련 input 요소들
    search_inputs = []
    for i, input_elem in enumerate(all_inputs):
        try:
            input_type = input_elem.get_attribute('type') or ''
            input_name = input_elem.get_attribute('name') or ''
            input_id = input_elem.get_attribute('id') or ''
            input_class = input_elem.get_attribute('class') or ''
            input_placeholder = input_elem.get_attribute('placeholder') or ''
            input_value = input_elem.get_attribute('value') or ''
            
            # 검색 관련 키워드가 포함된 요소 찾기
            search_keywords = ['search', 'keyword', 'q', 'word', '검색', '키워드']
            is_search_related = any(keyword in input_name.lower() or 
                                  keyword in input_id.lower() or 
                                  keyword in input_class.lower() or 
                                  keyword in input_placeholder.lower() 
                                  for keyword in search_keywords)
            
            if is_search_related or input_type in ['text', 'search']:
                search_inputs.append({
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
    
    logger.info(f"검색 관련 input 요소 수: {len(search_inputs)}")
    
    # 검색 관련 요소들 출력
    for i, elem_info in enumerate(search_inputs):
        logger.info(f"검색 요소 {i+1}:")
        logger.info(f"  - type: {elem_info['type']}")
        logger.info(f"  - name: {elem_info['name']}")
        logger.info(f"  - id: {elem_info['id']}")
        logger.info(f"  - class: {elem_info['class']}")
        logger.info(f"  - placeholder: {elem_info['placeholder']}")
        logger.info(f"  - displayed: {elem_info['displayed']}")
        logger.info(f"  - enabled: {elem_info['enabled']}")
        logger.info("")
    
    return search_inputs

def analyze_search_buttons(driver, logger):
    """검색 버튼 분석"""
    logger.info("=== 검색 버튼 분석 시작 ===")
    
    # 검색 버튼 후보들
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
                  for keyword in ['search', '검색', 'btn']):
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
                  for keyword in ['search', '검색', 'btn']):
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
    
    # a 태그들 (링크 형태의 검색 버튼)
    links = driver.find_elements(By.TAG_NAME, "a")
    for i, elem in enumerate(links):
        try:
            text = elem.text or ''
            href = elem.get_attribute('href') or ''
            onclick = elem.get_attribute('onclick') or ''
            id_attr = elem.get_attribute('id') or ''
            class_attr = elem.get_attribute('class') or ''
            
            if any(keyword in text.lower() or keyword in href.lower() or keyword in onclick.lower() or keyword in id_attr.lower() or keyword in class_attr.lower()
                  for keyword in ['search', '검색', 'btn']):
                button_candidates.append({
                    'type': 'link',
                    'tag': 'a',
                    'text': text,
                    'href': href,
                    'onclick': onclick,
                    'id': id_attr,
                    'class': class_attr,
                    'displayed': elem.is_displayed(),
                    'enabled': elem.is_enabled()
                })
        except:
            continue
    
    logger.info(f"검색 버튼 후보 수: {len(button_candidates)}")
    
    # 검색 버튼 후보들 출력
    for i, btn_info in enumerate(button_candidates):
        logger.info(f"검색 버튼 후보 {i+1}:")
        logger.info(f"  - type: {btn_info['type']}")
        logger.info(f"  - tag: {btn_info['tag']}")
        if 'text' in btn_info:
            logger.info(f"  - text: {btn_info['text']}")
        if 'value' in btn_info:
            logger.info(f"  - value: {btn_info['value']}")
        if 'href' in btn_info:
            logger.info(f"  - href: {btn_info['href']}")
        logger.info(f"  - name: {btn_info['name']}")
        logger.info(f"  - id: {btn_info['id']}")
        logger.info(f"  - class: {btn_info['class']}")
        if 'onclick' in btn_info:
            logger.info(f"  - onclick: {btn_info['onclick']}")
        logger.info(f"  - displayed: {btn_info['displayed']}")
        logger.info(f"  - enabled: {btn_info['enabled']}")
        logger.info("")
    
    return button_candidates

def analyze_form_elements(driver, logger):
    """폼 요소 분석"""
    logger.info("=== 폼 요소 분석 시작 ===")
    
    forms = driver.find_elements(By.TAG_NAME, "form")
    logger.info(f"폼 요소 수: {len(forms)}")
    
    for i, form in enumerate(forms):
        try:
            action = form.get_attribute('action') or ''
            method = form.get_attribute('method') or ''
            id_attr = form.get_attribute('id') or ''
            class_attr = form.get_attribute('class') or ''
            name = form.get_attribute('name') or ''
            
            logger.info(f"폼 {i+1}:")
            logger.info(f"  - action: {action}")
            logger.info(f"  - method: {method}")
            logger.info(f"  - name: {name}")
            logger.info(f"  - id: {id_attr}")
            logger.info(f"  - class: {class_attr}")
            
            # 폼 내부의 input 요소들
            form_inputs = form.find_elements(By.TAG_NAME, "input")
            logger.info(f"  - 내부 input 요소 수: {len(form_inputs)}")
            
            for j, input_elem in enumerate(form_inputs):
                try:
                    input_type = input_elem.get_attribute('type') or ''
                    input_name = input_elem.get_attribute('name') or ''
                    input_id = input_elem.get_attribute('id') or ''
                    logger.info(f"    input {j+1}: type={input_type}, name={input_name}, id={input_id}")
                except:
                    continue
            
            logger.info("")
            
        except Exception as e:
            logger.warning(f"폼 {i+1} 분석 실패: {e}")

def main():
    """메인 함수"""
    logger = setup_logging()
    logger.info("블루팜코리아 사이트 구조 분석 시작")
    
    driver = setup_driver()
    if not driver:
        logger.error("WebDriver 초기화 실패")
        return
    
    try:
        # 블루팜코리아 메인 페이지 접근
        logger.info("블루팜코리아 메인 페이지 접근...")
        driver.get("https://bluepharmkorea.co.kr/")
        time.sleep(5)
        
        # 페이지 정보 출력
        title = driver.title
        current_url = driver.current_url
        logger.info(f"페이지 제목: {title}")
        logger.info(f"현재 URL: {current_url}")
        logger.info("")
        
        # 검색 관련 요소 분석
        search_inputs = analyze_search_elements(driver, logger)
        
        # 검색 버튼 분석
        search_buttons = analyze_search_buttons(driver, logger)
        
        # 폼 요소 분석
        analyze_form_elements(driver, logger)
        
        # 권장 선택자 제안
        logger.info("=== 권장 선택자 제안 ===")
        
        if search_inputs:
            logger.info("검색창 선택자 후보:")
            for i, elem in enumerate(search_inputs[:3]):  # 상위 3개만
                if elem['displayed'] and elem['enabled']:
                    if elem['id']:
                        logger.info(f"  - #{elem['id']}")
                    if elem['name']:
                        logger.info(f"  - input[name='{elem['name']}']")
                    if elem['class']:
                        logger.info(f"  - .{elem['class'].replace(' ', '.')}")
        
        if search_buttons:
            logger.info("검색 버튼 선택자 후보:")
            for i, btn in enumerate(search_buttons[:3]):  # 상위 3개만
                if btn['displayed'] and btn['enabled']:
                    if btn['id']:
                        logger.info(f"  - #{btn['id']}")
                    if btn['class']:
                        logger.info(f"  - .{btn['class'].replace(' ', '.')}")
                    if btn['tag'] == 'input' and btn['value']:
                        logger.info(f"  - input[value='{btn['value']}']")
        
    except Exception as e:
        logger.error(f"분석 중 오류 발생: {e}")
    
    finally:
        driver.quit()
        logger.info("분석 완료")

if __name__ == "__main__":
    main() 