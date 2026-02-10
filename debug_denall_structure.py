#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올 검색 결과 페이지 구조 분석
"""

import requests
import logging
from bs4 import BeautifulSoup
from urllib.parse import quote

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_denall_structure():
    """덴올 검색 결과 페이지 구조 분석"""
    
    # 세션 설정
    session = requests.Session()
    session.verify = False
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    session.headers.update(headers)
    
    try:
        # 1. 덴올 몰 메인 페이지 접근
        mall_main_url = "https://mall.denall.com/main/main.do?method=main"
        response = session.get(mall_main_url, timeout=30)
        logger.info(f"덴올 몰 메인 접근: {response.status_code}")
        
        if response.status_code != 200:
            logger.error("덴올 몰 메인 접근 실패")
            return
        
        # 2. 검색 페이지 접근
        search_url = "https://mall.denall.com/search/search.do"
        response = session.get(search_url, timeout=30)
        logger.info(f"검색 페이지 접근: {response.status_code}")
        
        if response.status_code != 200:
            logger.error("검색 페이지 접근 실패")
            return
        
        # 3. 검색 요청
        search_data = {
            'search_word': '마스크',
            'search_type': 'all',
            'page': 1
        }
        
        response = session.post(
            search_url,
            data=search_data,
            timeout=30
        )
        logger.info(f"검색 요청: {response.status_code}")
        
        if response.status_code != 200:
            logger.error("검색 요청 실패")
            return
        
        # 4. HTML 구조 분석
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # HTML 파일로 저장
        with open("denall_search_debug.html", "w", encoding="utf-8") as f:
            f.write(response.text)
        logger.info("덴올 검색 결과 HTML 저장: denall_search_debug.html")
        
        # 5. 페이지 구조 분석
        logger.info("=== 덴올 검색 결과 페이지 구조 분석 ===")
        
        # 제목 확인
        title = soup.find('title')
        if title:
            logger.info(f"페이지 제목: {title.get_text(strip=True)}")
        
        # 메타 태그 확인
        meta_tags = soup.find_all('meta')
        logger.info(f"메타 태그 수: {len(meta_tags)}")
        
        # 모든 div 태그의 class 확인
        divs = soup.find_all('div')
        logger.info(f"div 태그 수: {len(divs)}")
        
        # class가 있는 div들 확인
        divs_with_class = [div for div in divs if div.get('class')]
        logger.info(f"class가 있는 div 수: {len(divs_with_class)}")
        
        # 주요 class들 확인
        class_counts = {}
        for div in divs_with_class:
            for cls in div.get('class', []):
                class_counts[cls] = class_counts.get(cls, 0) + 1
        
        # 가장 많이 사용된 class들 출력
        sorted_classes = sorted(class_counts.items(), key=lambda x: x[1], reverse=True)
        logger.info("가장 많이 사용된 class들:")
        for cls, count in sorted_classes[:20]:
            logger.info(f"  {cls}: {count}개")
        
        # 6. 테이블 구조 확인
        tables = soup.find_all('table')
        logger.info(f"테이블 수: {len(tables)}")
        
        for i, table in enumerate(tables):
            logger.info(f"테이블 {i+1}:")
            logger.info(f"  class: {table.get('class', '없음')}")
            logger.info(f"  id: {table.get('id', '없음')}")
            
            # 테이블 내 tr 확인
            trs = table.find_all('tr')
            logger.info(f"  tr 수: {len(trs)}")
            
            # 테이블 내 td 확인
            tds = table.find_all('td')
            logger.info(f"  td 수: {len(tds)}")
        
        # 7. 링크 확인
        links = soup.find_all('a')
        logger.info(f"링크 수: {len(links)}")
        
        # 상품 관련 링크 찾기
        product_links = []
        for link in links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            if any(keyword in href.lower() for keyword in ['product', 'item', 'goods', 'prd']) or \
               any(keyword in text.lower() for keyword in ['상품', '제품', '아이템']):
                product_links.append((href, text))
        
        logger.info(f"상품 관련 링크 수: {len(product_links)}")
        for href, text in product_links[:10]:
            logger.info(f"  {text}: {href}")
        
        # 8. 텍스트 내용 확인
        body_text = soup.get_text()
        logger.info(f"페이지 텍스트 길이: {len(body_text)}")
        
        # 검색 결과 관련 텍스트 찾기
        result_keywords = ['검색결과', '상품', '제품', '아이템', '목록', '리스트']
        for keyword in result_keywords:
            if keyword in body_text:
                logger.info(f"'{keyword}' 키워드 발견")
        
        # 9. JavaScript 확인
        scripts = soup.find_all('script')
        logger.info(f"스크립트 수: {len(scripts)}")
        
        # 검색 관련 스크립트 찾기
        search_scripts = []
        for script in scripts:
            script_content = script.get_text()
            if any(keyword in script_content.lower() for keyword in ['search', '검색', 'product', '상품']):
                search_scripts.append(script_content[:200] + "...")
        
        logger.info(f"검색 관련 스크립트 수: {len(search_scripts)}")
        
        # 10. 폼 확인
        forms = soup.find_all('form')
        logger.info(f"폼 수: {len(forms)}")
        
        for i, form in enumerate(forms):
            logger.info(f"폼 {i+1}:")
            logger.info(f"  action: {form.get('action', '없음')}")
            logger.info(f"  method: {form.get('method', '없음')}")
            
            # 폼 내 input 확인
            inputs = form.find_all('input')
            logger.info(f"  input 수: {len(inputs)}")
            for inp in inputs:
                logger.info(f"    {inp.get('name', '이름없음')}: {inp.get('type', '타입없음')}")
        
    except Exception as e:
        logger.error(f"구조 분석 중 오류 발생: {e}")

if __name__ == "__main__":
    analyze_denall_structure() 