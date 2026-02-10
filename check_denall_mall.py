from denall_price_improved import DenallPriceImprovedScraper

def check_denall_mall():
    scraper = DenallPriceImprovedScraper(headless=False)
    
    try:
        # 드라이버 설정
        if not scraper.setup_driver():
            return
        
        # 로그인
        username = "songynjn8"
        password = "syj@767408"
        
        if scraper.login(username, password):
            print("✅ 로그인 성공!")
            
            # 쇼핑몰으로 이동
            if scraper.navigate_to_mall():
                print("✅ 쇼핑몰 접근 성공!")
                print(f"현재 URL: {scraper.driver.current_url}")
                
                # 메인 페이지 HTML 저장
                with open('denall_mall_main.html', 'w', encoding='utf-8') as f:
                    f.write(scraper.driver.page_source)
                print("덴올 쇼핑몰 메인 페이지 HTML 저장됨")
                
                # 검색 관련 요소 찾기
                search_elements = scraper.driver.find_elements("xpath", "//input[@type='text' or @type='search']")
                print(f"검색 입력 필드 수: {len(search_elements)}")
                
                for i, elem in enumerate(search_elements):
                    try:
                        placeholder = elem.get_attribute('placeholder') or '없음'
                        name = elem.get_attribute('name') or '없음'
                        id_attr = elem.get_attribute('id') or '없음'
                        print(f"  {i+1}. placeholder: {placeholder}, name: {name}, id: {id_attr}")
                    except:
                        continue
                
                # 검색 버튼 찾기
                search_buttons = scraper.driver.find_elements("xpath", "//button[contains(text(), '검색') or contains(@onclick, 'search') or contains(@class, 'search')]")
                print(f"검색 버튼 수: {len(search_buttons)}")
                
                for i, btn in enumerate(search_buttons):
                    try:
                        text = btn.text or '없음'
                        onclick = btn.get_attribute('onclick') or '없음'
                        print(f"  {i+1}. text: {text}, onclick: {onclick}")
                    except:
                        continue
                
            else:
                print("❌ 쇼핑몰 접근 실패")
        else:
            print("❌ 로그인 실패")
    
    except Exception as e:
        print(f"❌ 오류: {e}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    check_denall_mall() 