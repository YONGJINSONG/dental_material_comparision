#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
개별 사이트별 문제 진단 및 해결 테스트
"""

import time
from scraper import DentalScraper

def test_edent_fix():
    """이덴트 로그인 문제 해결 테스트"""
    print("=== 이덴트 로그인 문제 해결 테스트 ===")
    
    scraper = DentalScraper(headless=False)  # 헤드리스 모드 비활성화로 디버깅
    try:
        material_name = "마스크"
        print(f"이덴트 검색: {material_name}")
        
        # 이덴트 메인 페이지로 이동
        scraper.driver.get("https://www.edent.co.kr")
        time.sleep(3)
        
        # 알림창 처리
        try:
            alert = scraper.driver.switch_to.alert
            print(f"알림창 감지: {alert.text}")
            alert.accept()
            time.sleep(2)
        except:
            print("알림창 없음")
        
        # 직접 검색 URL로 이동
        search_url = f"https://www.edent.co.kr/search/search.php?top_search_sca_cookie=&inc_wish=1&top_stx={material_name}&top_sca=5"
        print(f"검색 URL: {search_url}")
        scraper.driver.get(search_url)
        time.sleep(5)
        
        # 페이지 소스 저장
        with open("edent_debug_fix.html", "w", encoding="utf-8") as f:
            f.write(scraper.driver.page_source)
        print("이덴트 디버그 파일 저장: edent_debug_fix.html")
        
        # 검색 결과 확인
        results = scraper.search_material("이덴트", material_name)
        print(f"이덴트 검색 결과: {len(results)}개")
        for product in results[:5]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
    finally:
        scraper.close()

def test_medicommall_fix():
    """메디컴몰 가격 문제 해결 테스트"""
    print("\n=== 메디컴몰 가격 문제 해결 테스트 ===")
    
    scraper = DentalScraper(headless=False)
    try:
        material_name = "마스크"
        print(f"메디컴몰 검색: {material_name}")
        
        # 직접 검색 URL로 이동
        search_url = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={material_name}&recentCount=10"
        print(f"검색 URL: {search_url}")
        scraper.driver.get(search_url)
        time.sleep(5)
        
        # 페이지 소스 저장
        with open("medicommall_debug_fix.html", "w", encoding="utf-8") as f:
            f.write(scraper.driver.page_source)
        print("메디컴몰 디버그 파일 저장: medicommall_debug_fix.html")
        
        # 검색 결과 확인
        results = scraper.search_material("메디컴몰", material_name)
        print(f"메디컴몰 검색 결과: {len(results)}개")
        for product in results[:5]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
    finally:
        scraper.close()

def test_dvmall_fix():
    """DV몰 검색 문제 해결 테스트"""
    print("\n=== DV몰 검색 문제 해결 테스트 ===")
    
    scraper = DentalScraper(headless=False)
    try:
        material_name = "마스크"
        print(f"DV몰 검색: {material_name}")
        
        # DV몰 메인 페이지로 이동
        scraper.driver.get("https://www.dvmall.co.kr")
        time.sleep(3)
        
        # 검색창 찾기
        search_box = scraper.driver.find_element("css selector", "input[name='keyword']")
        search_box.clear()
        search_box.send_keys(material_name)
        
        # 검색 버튼 클릭
        search_btn = scraper.driver.find_element("css selector", "button[type='submit']")
        search_btn.click()
        time.sleep(5)
        
        # 페이지 소스 저장
        with open("dvmall_debug_fix.html", "w", encoding="utf-8") as f:
            f.write(scraper.driver.page_source)
        print("DV몰 디버그 파일 저장: dvmall_debug_fix.html")
        
        # 검색 결과 확인
        results = scraper.search_material("DV몰", material_name)
        print(f"DV몰 검색 결과: {len(results)}개")
        for product in results[:5]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
    finally:
        scraper.close()

def test_denall_fix():
    """덴올 연결 문제 해결 테스트"""
    print("\n=== 덴올 연결 문제 해결 테스트 ===")
    
    scraper = DentalScraper(headless=False)
    try:
        material_name = "마스크"
        print(f"덴올 검색: {material_name}")
        
        # 덴올 메인 페이지로 이동
        scraper.driver.get("https://www.denall.co.kr")
        time.sleep(5)
        
        print(f"현재 URL: {scraper.driver.current_url}")
        print(f"페이지 제목: {scraper.driver.title}")
        
        # 페이지 소스 저장
        with open("denall_debug_fix.html", "w", encoding="utf-8") as f:
            f.write(scraper.driver.page_source)
        print("덴올 디버그 파일 저장: denall_debug_fix.html")
        
        # 검색 결과 확인
        results = scraper.search_material("덴올", material_name)
        print(f"덴올 검색 결과: {len(results)}개")
        for product in results[:5]:
            print(f"  - {product['name']}: {product['price']:,}원")
        
    finally:
        scraper.close()

if __name__ == "__main__":
    # 각 사이트별 테스트 실행
    test_edent_fix()
    test_medicommall_fix()
    test_dvmall_fix()
    test_denall_fix() 