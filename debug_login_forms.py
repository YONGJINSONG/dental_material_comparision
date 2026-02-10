#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
각 사이트의 로그인 페이지를 분석하여 input/button 필드 정보를 출력하는 디버깅 스크립트
"""
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
import logging

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)

def setup_driver():
    try:
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--window-size=1200,800')
        driver = webdriver.Edge(options=options)
        driver.implicitly_wait(10)
        return driver
    except Exception as e:
        print(f"브라우저 초기화 실패: {e}")
        return None

def analyze_login_form(driver, site_name, login_url):
    logger = logging.getLogger(__name__)
    logger.info(f"=== {site_name} 로그인 폼 분석 ===")
    try:
        driver.get(login_url)
        time.sleep(3)
        logger.info(f"현재 URL: {driver.current_url}")
        logger.info(f"페이지 제목: {driver.title}")
        # 모든 input 요소 찾기
        inputs = driver.find_elements(By.TAG_NAME, "input")
        logger.info(f"전체 input 요소 수: {len(inputs)}")
        for i, inp in enumerate(inputs):
            try:
                logger.info(f"Input {i}:")
                logger.info(f"  - type: {inp.get_attribute('type')}")
                logger.info(f"  - name: {inp.get_attribute('name')}")
                logger.info(f"  - id: {inp.get_attribute('id')}")
                logger.info(f"  - class: {inp.get_attribute('class')}")
                logger.info(f"  - placeholder: {inp.get_attribute('placeholder')}")
                logger.info(f"  - displayed: {inp.is_displayed()}")
                logger.info(f"  - enabled: {inp.is_enabled()}")
            except Exception as e:
                logger.warning(f"Input {i} 분석 실패: {e}")
        # 모든 button 요소 찾기
        buttons = driver.find_elements(By.TAG_NAME, "button")
        logger.info(f"전체 button 요소 수: {len(buttons)}")
        for i, btn in enumerate(buttons):
            try:
                logger.info(f"Button {i}:")
                logger.info(f"  - text: {btn.text}")
                logger.info(f"  - type: {btn.get_attribute('type')}")
                logger.info(f"  - class: {btn.get_attribute('class')}")
                logger.info(f"  - displayed: {btn.is_displayed()}")
                logger.info(f"  - enabled: {btn.is_enabled()}")
            except Exception as e:
                logger.warning(f"Button {i} 분석 실패: {e}")
        # 페이지 소스 저장
        with open(f"{site_name}_login_debug.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        logger.info(f"페이지 소스 저장: {site_name}_login_debug.html")
    except Exception as e:
        logger.error(f"{site_name} 로그인 폼 분석 실패: {e}")

def main():
    logger = setup_logging()
    logger.info("로그인 폼 분석 시작")
    driver = setup_driver()
    if not driver:
        logger.error("WebDriver 초기화 실패")
        return
    try:
        sites = [
            ("denall", "https://mall.denall.com/member/login.php"),
            ("bluepharm", "https://bluepharmkorea.co.kr/member/login.php"),
            ("medicommall", "https://www.medicommall.co.kr/member/login.php")
        ]
        for site_name, login_url in sites:
            logger.info(f"\n{'='*50}")
            analyze_login_form(driver, site_name, login_url)
            time.sleep(2)
        logger.info("로그인 폼 분석 완료!")
    except Exception as e:
        logger.error(f"분석 중 오류 발생: {e}")
    finally:
        driver.quit()
        logger.info("브라우저 종료")

if __name__ == "__main__":
    main() 