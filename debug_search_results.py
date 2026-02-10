#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
검색 결과 디버깅 스크립트
실제 사이트의 검색 결과 구조를 분석하여 올바른 선택자를 찾습니다.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def analyze_site_structure(site_name, url, search_selector, search_button_selector, material_name="마스크"):
    """사이트 구조 분석"""
    logger.info(f"=== {site_name} 구조 분석 시작 ===")
    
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
        # 메인 페이지로 이동
        driver.get(url)
        time.sleep(3)
        
        # DV몰의 경우 모달 닫기
        if site_name == "DV몰":
            try:
                # 모달 닫기 버튼 찾기
                modal_close_buttons = driver.find_elements(By.CSS_SELECTOR, "[class*='modal'] .close, [class*='Modal'] .close, button[class*='close']")
                for button in modal_close_buttons:
                    if button.is_displayed():
                        button.click()
                        time.sleep(1)
                        break
                
                # JavaScript로 모달 닫기
                driver.execute_script("""
                    var modals = document.querySelectorAll('[class*="modal"], [class*="Modal"]');
                    for (var i = 0; i < modals.length; i++) {
                        if (modals[i].style.display !== 'none') {
                            modals[i].style.display = 'none';
                        }
                    }
                """)
                time.sleep(2)
                
                # ESC 키로 모달 닫기
                from selenium.webdriver.common.keys import Keys
                driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                time.sleep(1)
                
            except:
                pass
        
        # 검색 실행
        try:
            search_box = driver.find_element(By.CSS_SELECTOR, search_selector)
            search_box.clear()
            search_box.send_keys(material_name)
            
            search_btn = driver.find_element(By.CSS_SELECTOR, search_button_selector)
            search_btn.click()
            time.sleep(5)
            
            # 페이지 소스 분석
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            logger.info(f"페이지 제목: {driver.title}")
            logger.info(f"현재 URL: {driver.current_url}")
            logger.info(f"페이지 소스 길이: {len(driver.page_source)}")
            
            # 상품 컨테이너 찾기
            possible_selectors = [
                '[class*="product"]',
                '[class*="item"]',
                '[class*="goods"]',
                'div.product',
                'div.item',
                'li.product',
                'div.goods'
            ]
            
            for selector in possible_selectors:
                products = soup.select(selector)
                if products:
                    logger.info(f"선택자 '{selector}'로 {len(products)}개 상품 발견")
                    
                    # 첫 번째 상품의 구조 분석
                    if products:
                        first_product = products[0]
                        logger.info(f"첫 번째 상품 HTML 구조:")
                        logger.info(str(first_product)[:500] + "...")
                        
                        # 상품명과 가격 요소 찾기
                        name_selectors = ['[class*="name"]', 'h3', 'h4', 'a', 'strong']
                        price_selectors = ['[class*="price"]', '[class*="cost"]', 'strong', 'em', 'span']
                        
                        for name_sel in name_selectors:
                            name_elem = first_product.select_one(name_sel)
                            if name_elem:
                                logger.info(f"상품명 선택자 '{name_sel}': {name_elem.get_text(strip=True)}")
                                break
                        
                        for price_sel in price_selectors:
                            price_elem = first_product.select_one(price_sel)
                            if price_elem:
                                logger.info(f"가격 선택자 '{price_sel}': {price_elem.get_text(strip=True)}")
                                break
                        
                        break
                else:
                    logger.info(f"선택자 '{selector}'로 상품을 찾을 수 없음")
            
            # 페이지 소스 저장
            with open(f"{site_name}_debug_{int(time.time())}.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            logger.info(f"페이지 소스가 {site_name}_debug_{int(time.time())}.html에 저장됨")
            
        except Exception as e:
            logger.error(f"검색 중 오류: {e}")
            
    except Exception as e:
        logger.error(f"{site_name} 분석 실패: {e}")
        
    finally:
        driver.quit()

def main():
    """메인 함수"""
    sites = [
        {
            "name": "DV몰",
            "url": "https://www.dvmall.co.kr",
            "search_selector": "input[name='searchWord']",
            "search_button_selector": "img[src='/Assets/img/ico/search-red.png']"
        },
        {
            "name": "메디컴몰",
            "url": "https://www.medicommall.co.kr",
            "search_selector": "input[name='keyword']",
            "search_button_selector": "input#btnSearchTop"
        },
        {
            "name": "이덴트",
            "url": "https://www.edent.co.kr",
            "search_selector": "input[name='top_stx']",
            "search_button_selector": "img[src='/images/btn_sch_down.gif']"
        },
        {
            "name": "덴올",
            "url": "https://www.denall.com",
            "search_selector": "input[name='search_word']",
            "search_button_selector": "input[type='submit']"
        },
        {
            "name": "블루팜코리아",
            "url": "https://bluepharmkorea.co.kr",
            "search_selector": "input[name='search_word']",
            "search_button_selector": "input#btnSearchTop"
        }
    ]
    
    for site in sites:
        analyze_site_structure(
            site["name"],
            site["url"],
            site["search_selector"],
            site["search_button_selector"]
        )
        time.sleep(2)

if __name__ == "__main__":
    main() 