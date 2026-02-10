#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 검색 페이지 찾기 스크립트
검색 기능이 있는 페이지를 찾기 위한 탐색 도구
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
            logging.FileHandler('bluepharm_search_finder.log', encoding='utf-8'),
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

def find_search_links(driver, logger):
    """검색 관련 링크 찾기"""
    logger.info("=== 검색 관련 링크 찾기 ===")
    
    # 검색 관련 키워드가 포함된 링크들 찾기
    search_keywords = ['search', '검색', 'goods', 'product', '상품', '쇼핑', 'mall']
    search_links = []
    
    all_links = driver.find_elements(By.TAG_NAME, "a")
    logger.info(f"전체 링크 수: {len(all_links)}")
    
    for i, link in enumerate(all_links):
        try:
            href = link.get_attribute('href') or ''
            text = link.text or ''
            title = link.get_attribute('title') or ''
            class_attr = link.get_attribute('class') or ''
            id_attr = link.get_attribute('id') or ''
            
            # 검색 관련 키워드가 포함된 링크 찾기
            is_search_related = any(keyword in href.lower() or 
                                  keyword in text.lower() or 
                                  keyword in title.lower() or 
                                  keyword in class_attr.lower() or 
                                  keyword in id_attr.lower() 
                                  for keyword in search_keywords)
            
            if is_search_related and href and href != '#' and 'javascript:' not in href:
                search_links.append({
                    'index': i,
                    'href': href,
                    'text': text,
                    'title': title,
                    'class': class_attr,
                    'id': id_attr,
                    'displayed': link.is_displayed()
                })
                
        except Exception as e:
            continue
    
    logger.info(f"검색 관련 링크 수: {len(search_links)}")
    
    # 검색 관련 링크들 출력
    for i, link_info in enumerate(search_links):
        logger.info(f"검색 링크 {i+1}:")
        logger.info(f"  - href: {link_info['href']}")
        logger.info(f"  - text: {link_info['text']}")
        logger.info(f"  - title: {link_info['title']}")
        logger.info(f"  - class: {link_info['class']}")
        logger.info(f"  - id: {link_info['id']}")
        logger.info(f"  - displayed: {link_info['displayed']}")
        logger.info("")
    
    return search_links

def test_search_pages(driver, logger, search_links):
    """검색 관련 페이지들 테스트"""
    logger.info("=== 검색 페이지 테스트 ===")
    
    # 일반적인 검색 페이지 URL 패턴들
    common_search_urls = [
        "https://bluepharmkorea.co.kr/search/",
        "https://bluepharmkorea.co.kr/goods/",
        "https://bluepharmkorea.co.kr/product/",
        "https://bluepharmkorea.co.kr/shop/",
        "https://bluepharmkorea.co.kr/mall/",
        "https://bluepharmkorea.co.kr/category/",
        "https://bluepharmkorea.co.kr/list/",
        "https://bluepharmkorea.co.kr/items/",
        "https://bluepharmkorea.co.kr/medicine/",
        "https://bluepharmkorea.co.kr/drug/",
        "https://bluepharmkorea.co.kr/medical/",
        "https://bluepharmkorea.co.kr/device/",
        "https://bluepharmkorea.co.kr/equipment/",
        "https://bluepharmkorea.co.kr/supplies/",
        "https://bluepharmkorea.co.kr/consumables/"
    ]
    
    all_urls_to_test = []
    
    # 검색 링크에서 URL 추가
    for link_info in search_links:
        if link_info['href'] and link_info['href'] not in all_urls_to_test:
            all_urls_to_test.append(link_info['href'])
    
    # 일반적인 검색 URL 패턴 추가
    for url in common_search_urls:
        if url not in all_urls_to_test:
            all_urls_to_test.append(url)
    
    logger.info(f"테스트할 URL 수: {len(all_urls_to_test)}")
    
    search_pages = []
    
    for i, url in enumerate(all_urls_to_test[:10]):  # 처음 10개만 테스트
        try:
            logger.info(f"URL 테스트 {i+1}: {url}")
            driver.get(url)
            time.sleep(3)
            
            title = driver.title
            current_url = driver.current_url
            
            # 검색창이 있는지 확인
            search_inputs = driver.find_elements(By.CSS_SELECTOR, 
                "input[type='text'], input[type='search'], input[name*='search'], input[name*='keyword'], input[placeholder*='검색']")
            
            if search_inputs:
                logger.info(f"✅ 검색창 발견: {url}")
                logger.info(f"  - 제목: {title}")
                logger.info(f"  - 현재 URL: {current_url}")
                logger.info(f"  - 검색창 수: {len(search_inputs)}")
                
                # 검색창 정보 출력
                for j, input_elem in enumerate(search_inputs[:3]):  # 처음 3개만
                    try:
                        name = input_elem.get_attribute('name') or ''
                        id_attr = input_elem.get_attribute('id') or ''
                        placeholder = input_elem.get_attribute('placeholder') or ''
                        class_attr = input_elem.get_attribute('class') or ''
                        
                        logger.info(f"    검색창 {j+1}: name='{name}', id='{id_attr}', placeholder='{placeholder}', class='{class_attr}'")
                    except:
                        continue
                
                search_pages.append({
                    'url': url,
                    'title': title,
                    'current_url': current_url,
                    'search_inputs': len(search_inputs)
                })
            else:
                logger.info(f"❌ 검색창 없음: {url}")
            
            logger.info("")
            
        except Exception as e:
            logger.warning(f"URL 테스트 실패 {url}: {e}")
            continue
    
    return search_pages

def analyze_navigation_menu(driver, logger):
    """네비게이션 메뉴 분석"""
    logger.info("=== 네비게이션 메뉴 분석 ===")
    
    # 메뉴 관련 요소들 찾기
    menu_selectors = [
        "nav", ".nav", "#nav", ".menu", "#menu", ".gnb", "#gnb",
        ".navigation", "#navigation", ".header", "#header",
        "ul.menu", "ul.nav", "ul.gnb", "ul.navigation",
        ".main-menu", "#main-menu", ".top-menu", "#top-menu"
    ]
    
    menus = []
    for selector in menu_selectors:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            for element in elements:
                if element.is_displayed():
                    menus.append(element)
        except:
            continue
    
    logger.info(f"메뉴 요소 수: {len(menus)}")
    
    # 메뉴 내 링크들 분석
    for i, menu in enumerate(menus):
        try:
            menu_links = menu.find_elements(By.TAG_NAME, "a")
            logger.info(f"메뉴 {i+1} 링크 수: {len(menu_links)}")
            
            for j, link in enumerate(menu_links[:5]):  # 처음 5개만
                try:
                    href = link.get_attribute('href') or ''
                    text = link.text or ''
                    if href and text:
                        logger.info(f"  링크 {j+1}: {text} -> {href}")
                except:
                    continue
        except:
            continue

def main():
    """메인 함수"""
    logger = setup_logging()
    logger.info("블루팜코리아 검색 페이지 찾기 시작")
    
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
        
        # 네비게이션 메뉴 분석
        analyze_navigation_menu(driver, logger)
        logger.info("")
        
        # 검색 관련 링크 찾기
        search_links = find_search_links(driver, logger)
        logger.info("")
        
        # 검색 페이지들 테스트
        search_pages = test_search_pages(driver, logger, search_links)
        
        # 결과 요약
        logger.info("=== 검색 페이지 찾기 결과 요약 ===")
        if search_pages:
            logger.info(f"검색 기능이 있는 페이지 {len(search_pages)}개 발견:")
            for i, page in enumerate(search_pages):
                logger.info(f"  {i+1}. {page['url']} - {page['title']}")
        else:
            logger.warning("검색 기능이 있는 페이지를 찾을 수 없습니다.")
            logger.info("로그인이 필요하거나 검색 기능이 별도 서비스일 수 있습니다.")
        
    except Exception as e:
        logger.error(f"분석 중 오류 발생: {e}")
    
    finally:
        driver.quit()
        logger.info("분석 완료")

if __name__ == "__main__":
    main() 