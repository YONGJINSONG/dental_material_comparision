#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DV몰 검색창 구조 분석
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import time

def analyze_dvmall_search():
    """DV몰 검색창 구조 분석"""
    
    # Edge 옵션 설정
    edge_options = Options()
    edge_options.add_argument("--no-sandbox")
    edge_options.add_argument("--disable-dev-shm-usage")
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Edge(options=edge_options)
    driver.implicitly_wait(10)
    
    try:
        print("=== DV몰 검색창 구조 분석 시작 ===")
        
        # 메인 페이지로 이동
        driver.get("https://www.dvmall.co.kr")
        time.sleep(5)
        
        print(f"페이지 제목: {driver.title}")
        print(f"현재 URL: {driver.current_url}")
        
        # 모달 닫기
        try:
            driver.execute_script("""
                var modals = document.querySelectorAll('[class*="modal"], [class*="Modal"], [class*="popup"], [class*="Popup"]');
                for (var i = 0; i < modals.length; i++) {
                    if (modals[i].style.display !== 'none') {
                        modals[i].style.display = 'none';
                    }
                }
                var overlays = document.querySelectorAll('[class*="overlay"], [class*="backdrop"], [class*="dim"]');
                for (var i = 0; i < overlays.length; i++) {
                    if (overlays[i].style.display !== 'none') {
                        overlays[i].style.display = 'none';
                    }
                }
            """)
            time.sleep(2)
            print("모달 닫기 완료")
        except:
            pass
        
        # 페이지 소스 분석
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # 모든 input 요소 찾기
        inputs = soup.find_all('input')
        print(f"\n총 input 요소 수: {len(inputs)}")
        
        # 검색 관련 input 요소 찾기
        search_inputs = []
        for i, inp in enumerate(inputs):
            input_type = inp.get('type', '')
            input_name = inp.get('name', '')
            input_id = inp.get('id', '')
            input_placeholder = inp.get('placeholder', '')
            input_class = inp.get('class', [])
            
            # 검색 관련 속성이 있는지 확인
            is_search_related = False
            search_keywords = ['search', '검색', 'keyword', 'q', 'word']
            
            for keyword in search_keywords:
                if (keyword in input_name.lower() or 
                    keyword in input_id.lower() or 
                    keyword in input_placeholder.lower() or
                    any(keyword in str(cls).lower() for cls in input_class)):
                    is_search_related = True
                    break
            
            if is_search_related or input_type in ['text', 'search']:
                search_inputs.append({
                    'index': i,
                    'type': input_type,
                    'name': input_name,
                    'id': input_id,
                    'placeholder': input_placeholder,
                    'class': input_class
                })
        
        print(f"\n검색 관련 input 요소 수: {len(search_inputs)}")
        
        for inp in search_inputs:
            print(f"  - 인덱스: {inp['index']}")
            print(f"    타입: {inp['type']}")
            print(f"    name: {inp['name']}")
            print(f"    id: {inp['id']}")
            print(f"    placeholder: {inp['placeholder']}")
            print(f"    class: {inp['class']}")
            print()
        
        # 검색 버튼 찾기
        print("=== 검색 버튼 분석 ===")
        
        # 모든 버튼과 이미지 찾기
        buttons = soup.find_all('button')
        images = soup.find_all('img')
        inputs_submit = soup.find_all('input', {'type': 'submit'})
        
        print(f"버튼 수: {len(buttons)}")
        print(f"이미지 수: {len(images)}")
        print(f"submit input 수: {len(inputs_submit)}")
        
        # 검색 관련 버튼 찾기
        search_buttons = []
        
        # 버튼에서 검색 관련 찾기
        for btn in buttons:
            btn_text = btn.get_text(strip=True)
            btn_onclick = btn.get('onclick', '')
            btn_class = btn.get('class', [])
            
            if any(keyword in btn_text.lower() for keyword in ['검색', 'search']) or \
               any(keyword in btn_onclick.lower() for keyword in ['search', '검색']):
                search_buttons.append({
                    'type': 'button',
                    'text': btn_text,
                    'onclick': btn_onclick,
                    'class': btn_class
                })
        
        # 이미지에서 검색 관련 찾기
        for img in images:
            img_src = img.get('src', '')
            img_alt = img.get('alt', '')
            img_onclick = img.get('onclick', '')
            
            if any(keyword in img_src.lower() for keyword in ['search', '검색']) or \
               any(keyword in img_alt.lower() for keyword in ['검색', 'search']) or \
               any(keyword in img_onclick.lower() for keyword in ['search', '검색']):
                search_buttons.append({
                    'type': 'image',
                    'src': img_src,
                    'alt': img_alt,
                    'onclick': img_onclick
                })
        
        print(f"\n검색 관련 버튼/이미지 수: {len(search_buttons)}")
        
        for btn in search_buttons:
            print(f"  - 타입: {btn['type']}")
            if 'text' in btn:
                print(f"    텍스트: {btn['text']}")
            if 'src' in btn:
                print(f"    src: {btn['src']}")
            if 'alt' in btn:
                print(f"    alt: {btn['alt']}")
            if 'onclick' in btn:
                print(f"    onclick: {btn['onclick']}")
            if 'class' in btn:
                print(f"    class: {btn['class']}")
            print()
        
        # 페이지 소스 저장
        with open("dvmall_analysis.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("페이지 소스 저장: dvmall_analysis.html")
        
        # 실제 검색 시도
        print("\n=== 실제 검색 시도 ===")
        
        # 검색창 찾기 시도
        search_box = None
        
        # 첫 번째 검색 관련 input 사용
        if search_inputs:
            first_input = search_inputs[0]
            selector = f"input[name='{first_input['name']}']" if first_input['name'] else f"input[id='{first_input['id']}']"
            
            try:
                search_box = driver.find_element(By.CSS_SELECTOR, selector)
                print(f"검색창 발견: {selector}")
                
                # 검색어 입력
                search_box.clear()
                search_box.send_keys("마스크")
                print("검색어 입력 완료")
                
                # 검색 버튼 클릭 시도
                if search_buttons:
                    first_button = search_buttons[0]
                    if first_button['type'] == 'button':
                        # 버튼 클릭
                        try:
                            search_btn = driver.find_element(By.XPATH, f"//button[contains(text(), '{first_button['text']}')]")
                            search_btn.click()
                            print("검색 버튼 클릭 완료")
                        except:
                            print("검색 버튼 클릭 실패")
                    elif first_button['type'] == 'image':
                        # 이미지 클릭
                        try:
                            search_btn = driver.find_element(By.CSS_SELECTOR, f"img[src='{first_button['src']}']")
                            search_btn.click()
                            print("검색 이미지 클릭 완료")
                        except:
                            print("검색 이미지 클릭 실패")
                
                time.sleep(3)
                
                # 검색 결과 확인
                print(f"검색 후 URL: {driver.current_url}")
                
                # 검색 결과 페이지 소스 저장
                with open("dvmall_search_result.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                print("검색 결과 페이지 소스 저장: dvmall_search_result.html")
                
            except Exception as e:
                print(f"검색 실행 실패: {e}")
        else:
            print("검색창을 찾을 수 없음")
        
    except Exception as e:
        print(f"분석 중 오류: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    analyze_dvmall_search() 