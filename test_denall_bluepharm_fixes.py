#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
덴올과 블루팜코리아 개선사항 테스트 스크립트
- 덴올: 로그인 후 알림 처리 개선
- 블루팜코리아: 검색 속도 개선
"""

import logging
import time
from scraper import DentalScraper

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_denall_bluepharm_fixes.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def test_denall_improvements():
    """덴올 개선사항 테스트"""
    print("\n" + "="*50)
    print("덴올 개선사항 테스트 시작")
    print("="*50)
    
    scraper = DentalScraper(headless=False)  # 브라우저 표시로 테스트
    
    try:
        # 덴올 쿠키 설정 (있는 경우)
        try:
            import json
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                if cookies.get('denall_jsessionid'):
                    scraper.set_denall_cookie(cookies['denall_jsessionid'])
                    print("덴올 쿠키 설정 완료")
        except:
            print("덴올 쿠키 설정 실패 또는 파일 없음")
        
        # 덴올 검색 테스트
        start_time = time.time()
        results = scraper._search_denall_fast("마스크")
        end_time = time.time()
        
        print(f"\n덴올 검색 완료 시간: {end_time - start_time:.2f}초")
        print(f"검색 결과 수: {len(results)}개")
        
        for i, result in enumerate(results[:5], 1):
            print(f"{i}. {result['name']} - {result['price']}원 ({result['note']})")
            
    except Exception as e:
        print(f"덴올 테스트 실패: {e}")
    finally:
        scraper.close()

def test_bluepharm_improvements():
    """블루팜코리아 개선사항 테스트"""
    print("\n" + "="*50)
    print("블루팜코리아 개선사항 테스트 시작")
    print("="*50)
    
    scraper = DentalScraper(headless=False)  # 브라우저 표시로 테스트
    
    try:
        # 블루팜코리아 쿠키 설정 (있는 경우)
        try:
            import json
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                if cookies.get('bluepharm_phpsessid'):
                    scraper.set_bluepharm_cookie(cookies['bluepharm_phpsessid'])
                    print("블루팜코리아 쿠키 설정 완료")
        except:
            print("블루팜코리아 쿠키 설정 실패 또는 파일 없음")
        
        # 블루팜코리아 검색 테스트
        start_time = time.time()
        results = scraper._search_bluepharm_fast("글러브")
        end_time = time.time()
        
        print(f"\n블루팜코리아 검색 완료 시간: {end_time - start_time:.2f}초")
        print(f"검색 결과 수: {len(results)}개")
        
        for i, result in enumerate(results[:5], 1):
            print(f"{i}. {result['name']} - {result['price']}원 ({result['note']})")
            
    except Exception as e:
        print(f"블루팜코리아 테스트 실패: {e}")
    finally:
        scraper.close()

def main():
    """메인 테스트 함수"""
    print("덴올과 블루팜코리아 개선사항 테스트")
    print("1. 덴올: 로그인 후 알림 처리 개선")
    print("2. 블루팜코리아: 검색 속도 개선")
    
    # 덴올 테스트
    test_denall_improvements()
    
    # 잠시 대기
    input("\n덴올 테스트 완료. 블루팜코리아 테스트를 계속하려면 Enter를 누르세요...")
    
    # 블루팜코리아 테스트
    test_bluepharm_improvements()
    
    print("\n" + "="*50)
    print("모든 테스트 완료!")
    print("="*50)

if __name__ == "__main__":
    main() 