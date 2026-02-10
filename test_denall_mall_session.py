import requests
import json
import time
from bs4port BeautifulSoup
import re

def test_denall_mall_search():
    print("덴올 API 로그인 시도: songynjn8")
    
    # 1. API 로그인
    login_url = "https://member.denall.com/idp/api/auth/login   login_data = {
       username": "songynjn8",
       password:syj@76748}
    
    session = requests.Session()
    
    try:
        response = session.post(login_url, json=login_data)
        response.raise_for_status()
        
        login_result = response.json()
        if login_result.get("access_token"):
            print(f✅ 로그인 성공! 액세스 토큰: {login_result['access_token'][:50]}...")
        else:
            print("❌ 로그인 실패")
            return
    except Exception as e:
        print(f"❌ 로그인 오류: {e}")
        return
    
    print(undefinedn=== 로그인 성공! 쇼핑몰 검색 테스트 시작 ===)
    
    # 2. 쇼핑몰 메인 페이지 방문 (세션 확립)
    mall_main_url =https://mall.denall.com/main/main.do?method=maintry:
        print("쇼핑몰 메인 페이지 방문 중...")
        main_response = session.get(mall_main_url)
        print(f"쇼핑몰 메인 페이지 응답: {main_response.status_code}")
        
        if main_response.status_code == 200:
            print(✅ 쇼핑몰 메인 페이지 접근 성공)
            # 잠시 대기
            time.sleep(2)
        else:
            print(f❌ 쇼핑몰 메인 페이지 접근 실패: {main_response.status_code}")
            return
    except Exception as e:
        print(f"❌ 쇼핑몰 메인 페이지 오류: {e}")
        return
    
    # 3. 검색 테스트
    search_keywords = 마스크", "글러브, 치과용"]
    
    for keyword in search_keywords:
        print(f\n--- {keyword} 검색 ---)
        print(f"덴올 쇼핑몰 검색 시작: {keyword}")
        
        # 검색 URL
        search_url = f"https://mall.denall.com/search/search.do?re_search_word={keyword}"
        try:
            search_response = session.get(search_url)
            print(f"검색 페이지 응답: {search_response.status_code}")
            print(f"검색 URL: {search_url}")
            
            if search_response.status_code == 200
                # 검색 결과 HTML 저장
                filename = f"덴올_쇼핑몰_search_{keyword}.html"
                with open(filename, w, encoding='utf-8') as f:
                    f.write(search_response.text)
                print(f"검색 결과 HTML 저장: {filename}")
                
                # 검색 결과 파싱
                soup = BeautifulSoup(search_response.text, 'html.parser')
                
                # 상품 목록 찾기 (여러 가능한 선택자 시도)
                product_selectors = [
                  .product_list', '.item_list',.goods_list,.search_result                 .product-item,.item', table tr', '.list_item'
                ]
                
                products_found = False
                for selector in product_selectors:
                    products = soup.select(selector)
                    if products:
                        print(f"상품 목록 발견 (선택자: {selector}): {len(products)}개")
                        products_found = True
                        break
                
                if not products_found:
                    print("상품 목록을 찾을 수 없습니다")
                    print("검색 결과 없음)              else:
                    print("✅ 검색 결과 발견!")
                    
            else:
                print(f"❌ 검색 실패: {search_response.status_code}")
                
        except Exception as e:
            print(f"❌ 검색 오류: {e})if __name__ == "__main__:
    test_denall_mall_search() 