#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 로그인 및 검색 디버깅 스크립트
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import time
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def debug_denall():
    """덴올 디버깅"""
    logger.info("=== 덴올 디버깅 시작 ===")
    
    # WebDriver 설정
    edge_options = Options()
    edge_options.add_argument("--headless")
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(5)
    
    try:
        # 1. 메인 페이지로 이동
        logger.info("1. 메인 페이지로 이동")
        driver.get("https://www.denall.com")
        time.sleep(3)
        
        logger.info(f"현재 URL: {driver.current_url}")
        logger.info(f"페이지 제목: {driver.title}")
        
        # 2. 로그인 버튼 찾기
        logger.info("2. 로그인 버튼 찾기")
        login_buttons = driver.find_elements(By.CSS_SELECTOR, "a[href*='login'], button[class*='login'], input[value*='로그인'], a[href*='member']")
        logger.info(f"찾은 로그인 버튼 수: {len(login_buttons)}")
        
        for i, button in enumerate(login_buttons):
            logger.info(f"로그인 버튼 {i+1}: {button.text} - 표시됨: {button.is_displayed()}")
        
        # 3. 로그인 버튼 클릭
        if login_buttons:
            logger.info("3. 로그인 버튼 클릭")
            driver.execute_script("arguments[0].click();", login_buttons[0])
            time.sleep(3)
            
            logger.info(f"클릭 후 URL: {driver.current_url}")
            logger.info(f"클릭 후 제목: {driver.title}")
            logger.info(f"창 핸들 수: {len(driver.window_handles)}")
            
            # 4. 새 창이 열렸는지 확인
            if len(driver.window_handles) > 1:
                logger.info("4. 새 창으로 전환")
                driver.switch_to.window(driver.window_handles[-1])
                time.sleep(2)
                
                logger.info(f"새 창 URL: {driver.current_url}")
                logger.info(f"새 창 제목: {driver.title}")
                
                # 5. 로그인 폼 찾기
                logger.info("5. 로그인 폼 찾기")
                username_fields = driver.find_elements(By.CSS_SELECTOR, "input[name='id'], input[name='user_id'], input[name='username'], input[name='login_id']")
                password_fields = driver.find_elements(By.CSS_SELECTOR, "input[name='pw'], input[name='password'], input[type='password'], input[name='login_password']")
                
                logger.info(f"사용자명 필드 수: {len(username_fields)}")
                logger.info(f"비밀번호 필드 수: {len(password_fields)}")
                
                # 6. 로그인 시도
                if username_fields and password_fields:
                    logger.info("6. 로그인 시도")
                    username_fields[0].clear()
                    username_fields[0].send_keys("songynjn")
                    password_fields[0].clear()
                    password_fields[0].send_keys("Song@1009")
                    
                    # 로그인 제출
                    submit_buttons = driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], button[type='submit']")
                    logger.info(f"제출 버튼 수: {len(submit_buttons)}")
                    
                    if submit_buttons:
                        driver.execute_script("arguments[0].click();", submit_buttons[0])
                        time.sleep(3)
                        
                        logger.info(f"로그인 후 URL: {driver.current_url}")
                        logger.info(f"로그인 후 제목: {driver.title}")
                
                # 7. 원래 창으로 돌아가기
                logger.info("7. 원래 창으로 돌아가기")
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                time.sleep(2)
                
                logger.info(f"원래 창 URL: {driver.current_url}")
                logger.info(f"원래 창 제목: {driver.title}")
        
        # 8. 검색창 찾기
        logger.info("8. 검색창 찾기")
        search_selectors = [
            "input[name='search_word']",
            "input[id='search_word']",
            "input[class*='search']",
            "input[placeholder*='검색']"
        ]
        
        for selector in search_selectors:
            try:
                search_box = driver.find_element(By.CSS_SELECTOR, selector)
                logger.info(f"검색창 찾음: {selector}")
                logger.info(f"검색창 표시됨: {search_box.is_displayed()}")
                logger.info(f"검색창 활성화됨: {search_box.is_enabled()}")
                break
            except:
                logger.info(f"검색창 없음: {selector}")
        
        # 9. 페이지 소스 저장
        logger.info("9. 페이지 소스 저장")
        with open("denall_debug.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        logger.info("페이지 소스가 denall_debug.html에 저장됨")
        
    except Exception as e:
        logger.error(f"덴올 디버깅 실패: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    debug_denall() 