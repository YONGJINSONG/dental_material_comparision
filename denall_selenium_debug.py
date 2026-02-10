#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 Selenium 로그인 디버깅
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def debug_denall_login():
    """덴올 로그인 페이지 구조 디버깅"""
    
    driver = None
    try:
        # Chrome 드라이버 설정
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        driver = webdriver.Chrome(options=chrome_options)
        logger.info("✅ Chrome 드라이버 설정 완료")
        
        # 1. 덴올 쇼핑몰 접속
        logger.info("덴올 쇼핑몰 접속 중...")
        driver.get("https://mall.denall.com/")
        
        # 페이지 로딩 대기
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        logger.info("✅ 덴올 쇼핑몰 접속 성공")
        
        # 2. 메인 페이지 HTML 저장
        with open("denall_main_debug.html", 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        logger.info("메인 페이지 HTML 저장: denall_main_debug.html")
        
        # 3. 로그인 관련 요소들 찾기
        logger.info("\n=== 로그인 관련 요소들 찾기 ===")
        
        # 로그인 링크들 찾기
        login_links = driver.find_elements(By.XPATH, "//a[contains(text(), '로그인')]")
        logger.info(f"로그인 링크 개수: {len(login_links)}")
        
        for i, link in enumerate(login_links):
            try:
                text = link.text
                href = link.get_attribute('href')
                logger.info(f"로그인 링크 {i+1}: 텍스트='{text}', href='{href}'")
            except Exception as e:
                logger.warning(f"로그인 링크 {i+1} 정보 추출 실패: {e}")
        
        # 4. 첫 번째 로그인 링크 클릭
        if login_links:
            logger.info("첫 번째 로그인 링크 클릭...")
            login_links[0].click()
            time.sleep(3)
            
            # 로그인 팝업/페이지 HTML 저장
            with open("denall_login_popup_debug.html", 'w', encoding='utf-8') as f:
                f.write(driver.page_source)
            logger.info("로그인 팝업 HTML 저장: denall_login_popup_debug.html")
            
            # 5. 로그인 폼 요소들 찾기
            logger.info("\n=== 로그인 폼 요소들 찾기 ===")
            
            # 모든 input 요소들 찾기
            inputs = driver.find_elements(By.TAG_NAME, "input")
            logger.info(f"전체 input 요소 개수: {len(inputs)}")
            
            for i, inp in enumerate(inputs):
                try:
                    input_type = inp.get_attribute('type')
                    input_id = inp.get_attribute('id')
                    input_name = inp.get_attribute('name')
                    input_class = inp.get_attribute('class')
                    input_placeholder = inp.get_attribute('placeholder')
                    
                    logger.info(f"Input {i+1}: type='{input_type}', id='{input_id}', name='{input_name}', class='{input_class}', placeholder='{input_placeholder}'")
                    
                    # XPath 출력
                    xpath = driver.execute_script("""
                        function getXPath(element) {
                            if (element.id !== '') {
                                return 'id("' + element.id + '")';
                            }
                            if (element === document.body) {
                                return element.tagName;
                            }
                            var ix = 0;
                            var siblings = element.parentNode.childNodes;
                            for (var i = 0; i < siblings.length; i++) {
                                var sibling = siblings[i];
                                if (sibling === element) {
                                    return getXPath(element.parentNode) + '/' + element.tagName.toLowerCase() + '[' + (ix + 1) + ']';
                                }
                                if (sibling.nodeType === 1 && sibling.tagName === element.tagName) {
                                    ix++;
                                }
                            }
                        }
                        return getXPath(arguments[0]);
                    """, inp)
                    
                    logger.info(f"  XPath: {xpath}")
                    
                except Exception as e:
                    logger.warning(f"Input {i+1} 정보 추출 실패: {e}")
            
            # 6. 버튼 요소들 찾기
            logger.info("\n=== 버튼 요소들 찾기 ===")
            
            buttons = driver.find_elements(By.TAG_NAME, "button")
            logger.info(f"전체 button 요소 개수: {len(buttons)}")
            
            for i, btn in enumerate(buttons):
                try:
                    button_text = btn.text
                    button_id = btn.get_attribute('id')
                    button_class = btn.get_attribute('class')
                    button_type = btn.get_attribute('type')
                    
                    logger.info(f"Button {i+1}: text='{button_text}', id='{button_id}', class='{button_class}', type='{button_type}'")
                    
                    # XPath 출력
                    xpath = driver.execute_script("""
                        function getXPath(element) {
                            if (element.id !== '') {
                                return 'id("' + element.id + '")';
                            }
                            if (element === document.body) {
                                return element.tagName;
                            }
                            var ix = 0;
                            var siblings = element.parentNode.childNodes;
                            for (var i = 0; i < siblings.length; i++) {
                                var sibling = siblings[i];
                                if (sibling === element) {
                                    return getXPath(element.parentNode) + '/' + element.tagName.toLowerCase() + '[' + (ix + 1) + ']';
                                }
                                if (sibling.nodeType === 1 && sibling.tagName === element.tagName) {
                                    ix++;
                                }
                            }
                        }
                        return getXPath(arguments[0]);
                    """, btn)
                    
                    logger.info(f"  XPath: {xpath}")
                    
                except Exception as e:
                    logger.warning(f"Button {i+1} 정보 추출 실패: {e}")
            
            # 7. 제공된 XPath로 요소 찾기 시도
            logger.info("\n=== 제공된 XPath로 요소 찾기 시도 ===")
            
            xpath_tests = [
                ("아이디 입력창", "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[1]/input[1]"),
                ("비밀번호 입력창", "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[1]/input[2]"),
                ("로그인 버튼", "/html/body/div/div[1]/div[2]/div[3]/div/div[2]/div[4]/button[1]")
            ]
            
            for name, xpath in xpath_tests:
                try:
                    element = driver.find_element(By.XPATH, xpath)
                    logger.info(f"✅ {name} 찾기 성공: {xpath}")
                    
                    # 요소 정보 출력
                    if element.tag_name == "input":
                        input_type = element.get_attribute('type')
                        input_id = element.get_attribute('id')
                        input_name = element.get_attribute('name')
                        input_placeholder = element.get_attribute('placeholder')
                        logger.info(f"  - type='{input_type}', id='{input_id}', name='{input_name}', placeholder='{input_placeholder}'")
                    elif element.tag_name == "button":
                        button_text = element.text
                        button_id = element.get_attribute('id')
                        button_class = element.get_attribute('class')
                        logger.info(f"  - text='{button_text}', id='{button_id}', class='{button_class}'")
                        
                except NoSuchElementException:
                    logger.error(f"❌ {name} 찾기 실패: {xpath}")
                except Exception as e:
                    logger.error(f"❌ {name} 찾기 오류: {e}")
            
            # 8. 대안 XPath 시도
            logger.info("\n=== 대안 XPath 시도 ===")
            
            alternative_xpaths = [
                ("아이디 입력창 (대안1)", "//input[@type='text' and @placeholder='아이디']"),
                ("아이디 입력창 (대안2)", "//input[@name='username']"),
                ("아이디 입력창 (대안3)", "//input[@id='username']"),
                ("비밀번호 입력창 (대안1)", "//input[@type='password' and @placeholder='비밀번호']"),
                ("비밀번호 입력창 (대안2)", "//input[@name='password']"),
                ("비밀번호 입력창 (대안3)", "//input[@id='password']"),
                ("로그인 버튼 (대안1)", "//button[contains(text(), '로그인')]"),
                ("로그인 버튼 (대안2)", "//button[@type='submit']"),
                ("로그인 버튼 (대안3)", "//input[@type='submit']")
            ]
            
            for name, xpath in alternative_xpaths:
                try:
                    elements = driver.find_elements(By.XPATH, xpath)
                    if elements:
                        logger.info(f"✅ {name} 찾기 성공: {xpath} (개수: {len(elements)})")
                        for i, element in enumerate(elements):
                            if element.tag_name == "input":
                                input_type = element.get_attribute('type')
                                input_id = element.get_attribute('id')
                                input_name = element.get_attribute('name')
                                input_placeholder = element.get_attribute('placeholder')
                                logger.info(f"  - {i+1}: type='{input_type}', id='{input_id}', name='{input_name}', placeholder='{input_placeholder}'")
                            elif element.tag_name == "button":
                                button_text = element.text
                                button_id = element.get_attribute('id')
                                button_class = element.get_attribute('class')
                                logger.info(f"  - {i+1}: text='{button_text}', id='{button_id}', class='{button_class}'")
                    else:
                        logger.warning(f"⚠️ {name} 찾기 실패: {xpath}")
                        
                except Exception as e:
                    logger.error(f"❌ {name} 찾기 오류: {e}")
        
        else:
            logger.warning("로그인 링크를 찾을 수 없습니다")
        
        # 9. 현재 URL 출력
        logger.info(f"\n현재 URL: {driver.current_url}")
        
        # 10. 페이지 제목 출력
        logger.info(f"페이지 제목: {driver.title}")
        
    except Exception as e:
        logger.error(f"❌ 전체 디버깅 오류: {e}")
    
    finally:
        if driver:
            # 잠시 대기 후 종료 (결과 확인용)
            input("엔터를 누르면 브라우저가 종료됩니다...")
            driver.quit()
            logger.info("드라이버 종료 완료")

if __name__ == "__main__":
    debug_denall_login() 