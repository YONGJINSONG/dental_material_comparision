#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
import logging
import requests
from scraper import DentalScraper

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('denall_ajax_improved_test.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

def test_denall_ajax_improved():
    """덴올 AJAX API 개선된 검색 테스트"""
    scraper = None
    try:
        print("=== 덴올 AJAX API 개선된 검색 테스트 시작 ===")
        
        # 스크래퍼 초기화
        scraper = DentalScraper(headless=False)  # 브라우저 표시
        scraper.setup_driver()
        
        # 테스트 검색어들
        test_materials = ["마스크", "글러브", "치과용"]
        
        for material in test_materials:
            print(f"\n--- {material} AJAX API 검색 테스트 ---")
            
            # 덴올 메인 페이지로 이동
            scraper.driver.get("https://www.denall.com")
            time.sleep(3)
            
            # AJAX API 직접 호출 시도
            try:
                # 방법 1: 직접 AJAX API 호출
                ajax_url = "https://www.denall.com/search/auto.do"
                ajax_data = {
                    'method': 'searchPrd',
                    'search_word': material,
                    'denallMemChk': ''
                }
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-Requested-With': 'XMLHttpRequest',
                    'Referer': 'https://www.denall.com/'
                }
                
                response = requests.post(ajax_url, data=ajax_data, headers=headers, timeout=10)
                print(f"AJAX API 응답 상태: {response.status_code}")
                
                if response.status_code == 200:
                    try:
                        import json
                        data = response.json()
                        print(f"AJAX API 응답 데이터: {data}")
                        
                        if data and 'searchList' in data and data['searchList']:
                            print(f"✅ {material} AJAX API 검색 성공: {len(data['searchList'])}개 결과")
                            for i, item in enumerate(data['searchList'][:5], 1):
                                name = item.get('productNm', '알 수 없음')
                                price = item.get('salePrice', 0)
                                print(f"  {i}. {name} - {price:,}원")
                        else:
                            print(f"❌ {material} AJAX API 검색 결과 없음")
                    except json.JSONDecodeError:
                        print(f"❌ {material} AJAX API JSON 파싱 실패")
                else:
                    print(f"❌ {material} AJAX API 호출 실패: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ {material} AJAX API 호출 중 오류: {e}")
            
            # 방법 2: JavaScript 실행을 통한 AJAX 호출
            try:
                print(f"\n--- {material} JavaScript AJAX 검색 테스트 ---")
                
                js_script = f"""
                var results = [];
                var success = false;
                
                // jQuery가 로드되었는지 확인
                if (typeof $ !== 'undefined') {{
                    console.log('jQuery 로드됨');
                    
                    $.ajax({{
                        url: "/search/auto.do?method=searchPrd",
                        data: "search_word={material}&denallMemChk=",
                        type: "POST",
                        dataType: "json",
                        async: false,
                        timeout: 10000,
                        success: function(res) {{
                            console.log('AJAX 성공:', res);
                            if (res && res.searchList && res.searchList.length > 0) {{
                                for (var i = 0; i < Math.min(res.searchList.length, 10); i++) {{
                                    var item = res.searchList[i];
                                    if (item && item.productNm) {{
                                        results.push({{
                                            name: item.productNm,
                                            price: item.salePrice || 0,
                                            category: item.categoryCd || '',
                                            productId: item.productCd || ''
                                        }});
                                    }}
                                }}
                                success = true;
                            }}
                        }},
                        error: function(xhr, status, error) {{
                            console.log('AJAX 오류:', status, error);
                        }}
                    }});
                }} else {{
                    console.log('jQuery 로드되지 않음');
                }}
                
                return {{results: results, success: success}};
                """
                
                # JavaScript 실행
                search_response = scraper.driver.execute_script(js_script)
                print(f"JavaScript 실행 결과: {search_response}")
                
                if search_response and search_response.get('success'):
                    search_results = search_response.get('results', [])
                    if search_results:
                        print(f"✅ {material} JavaScript AJAX 검색 성공: {len(search_results)}개 결과")
                        for i, item in enumerate(search_results[:5], 1):
                            name = item.get('name', '알 수 없음')
                            price = item.get('price', 0)
                            print(f"  {i}. {name} - {price:,}원")
                    else:
                        print(f"❌ {material} JavaScript AJAX 검색 결과 없음")
                else:
                    print(f"❌ {material} JavaScript AJAX 검색 실패")
                    
            except Exception as e:
                print(f"❌ {material} JavaScript AJAX 검색 중 오류: {e}")
            
            time.sleep(2)  # 검색 간격
        
        print("\n=== 덴올 AJAX API 개선된 검색 테스트 완료 ===")
        
    except Exception as e:
        print(f"❌ 테스트 중 오류 발생: {e}")
        logging.error(f"테스트 오류: {e}", exc_info=True)
        
    finally:
        if scraper:
            scraper.close()
            print("브라우저 종료됨")

if __name__ == "__main__":
    test_denall_ajax_improved() 