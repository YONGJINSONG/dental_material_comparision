#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import json
from bluepharm_ultra_fast import BluepharmUltraFastScraper

def test_bluepharm_ultra_fast_scraper():
    """BluepharmUltraFastScraper에서 생성되는 링크 테스트"""
    
    print("=== BluepharmUltraFastScraper 링크 테스트 ===")
    
    try:
        # 스크래퍼 초기화
        scraper = BluepharmUltraFastScraper()
        
        # "마스크" 검색 실행
        print("1. '마스크' 검색 실행...")
        results = scraper.search_material("마스크")
        
        print(f"2. 검색 결과 수: {len(results)}")
        
        # 각 결과의 링크 확인
        for i, result in enumerate(results):
            print(f"\n결과 {i+1}:")
            print(f"  사이트: {result.get('site', 'N/A')}")
            print(f"  상품명: {result.get('name', 'N/A')}")
            print(f"  가격: {result.get('price', 'N/A')}")
            print(f"  링크: {result.get('link', 'N/A')}")
            print(f"  노트: {result.get('note', 'N/A')}")
            
            # 링크가 상품 상세 페이지인지 검색 페이지인지 확인
            link = result.get('link', '')
            if link:
                if 'product.view' in link and 'pcode=' in link:
                    print(f"  ✅ 상품 상세 페이지 링크")
                elif 'product.search.list' in link:
                    print(f"  ❌ 검색 결과 페이지 링크")
                else:
                    print(f"  ❓ 기타 링크")
            else:
                print(f"  ❌ 링크 없음")
        
        # 결과를 JSON으로 저장하여 확인
        with open("bluepharm_ultra_fast_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n결과가 bluepharm_ultra_fast_results.json에 저장되었습니다.")
        
        scraper.close()
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")

def test_gui_link_generation():
    """GUI에서 링크 생성 로직 테스트"""
    
    print("\n=== GUI 링크 생성 로직 테스트 ===")
    
    # GUI 코드의 링크 처리 로직을 시뮬레이션
    def simulate_gui_link_processing(results, material_name):
        from urllib.parse import quote
        
        processed_results = []
        
        for result in results:
            site = result.get('site', '')
            link = result.get('link', '')
            
            print(f"\n원본 결과:")
            print(f"  사이트: {site}")
            print(f"  원본 링크: {link}")
            
            # GUI의 링크 처리 로직
            if link and link != "링크 정보 없음":
                link_text = "링크"
                print(f"  ✅ 상품 상세 페이지 링크 사용")
            else:
                # 링크가 없는 경우 사이트별 기본 링크 제공
                if site == '메디컴몰':
                    link = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={quote(material_name)}"
                elif site == '블루팜코리아':
                    # 블루팜코리아의 경우 검색 결과 페이지 (상품 상세 페이지 링크가 없을 때만)
                    link = f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={quote(material_name)}"
                elif site == '덴올':
                    link = "https://mall.denall.com"
                elif site == 'DV몰':
                    link = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
                elif site == '이덴트':
                    link = f"https://www.edent.co.kr/search/search.php?top_search_sca_cookie=&inc_wish=1&top_stx={quote(material_name)}&top_sca=5"
                else:
                    link = ""
                link_text = "링크" if link else ""
                print(f"  ❌ 기본 검색 페이지 링크 사용: {link}")
            
            processed_results.append({
                'site': site,
                'name': result.get('name', ''),
                'price': result.get('price', 0),
                'link': link,
                'link_type': '상품 상세 페이지' if 'product.view' in link and 'pcode=' in link else '검색 페이지'
            })
        
        return processed_results
    
    # 실제 검색 결과로 테스트
    try:
        scraper = BluepharmUltraFastScraper()
        results = scraper.search_material("마스크")
        
        print("GUI 링크 처리 시뮬레이션:")
        processed_results = simulate_gui_link_processing(results, "마스크")
        
        print(f"\n처리된 결과:")
        for i, result in enumerate(processed_results):
            print(f"  {i+1}. {result['site']}: {result['link_type']}")
            print(f"     링크: {result['link']}")
        
        scraper.close()
        
    except Exception as e:
        print(f"GUI 링크 처리 테스트 중 오류: {e}")

if __name__ == "__main__":
    # BluepharmUltraFastScraper 테스트
    test_bluepharm_ultra_fast_scraper()
    
    # GUI 링크 생성 로직 테스트
    test_gui_link_generation() 