#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import os
import sys
import argparse
from scraper import DentalScraper
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_denall_auto_login_final(username=None, password=None, headless=False):
    """덴올 자동 로그인 최종 테스트"""
    print("=== 덴올 자동 로그인 최종 테스트 ===")
    
    # 자격 증명 확인
    if not username:
        username = os.getenv('DENALL_USERNAME')
    if not password:
        password = os.getenv('DENALL_PASSWORD')
    
    if not username or not password:
        print("⚠️ 덴올 계정 정보가 필요합니다!")
        print("다음 중 하나의 방법으로 제공하세요:")
        print("1. 명령줄 인수: python test_denall_auto_login_final.py --username YOUR_ID --password YOUR_PW")
        print("2. 환경 변수: DENALL_USERNAME=YOUR_ID DENALL_PASSWORD=YOUR_PW python test_denall_auto_login_final.py")
        print("3. 스크립트 내 직접 설정 (보안상 권장하지 않음)")
        return False
    
    scraper = None
    try:
        # 스크래퍼 초기화
        print(f"브라우저 초기화 중... (headless: {headless})")
        scraper = DentalScraper(headless=headless)
        
        # 덴올 로그인 정보 설정
        scraper.set_denall_credentials(username, password)
        print(f"덴올 로그인 정보 설정 완료: {username}")
        
        # 검색어 목록
        search_keywords = ["니트릴장갑", "라텍스장갑", "치과용장갑", "치과용마스크"]
        
        total_results = 0
        successful_searches = 0
        
        for keyword in search_keywords:
            print(f"\n--- {keyword} 자동 로그인 검색 테스트 ---")
            
            # 덴올 고속 검색 (자동 로그인 포함)
            results = scraper._search_denall_fast(keyword)
            
            if results:
                print(f"✅ {keyword} 검색 성공: {len(results)}개 결과")
                successful_searches += 1
                total_results += len(results)
                
                for i, result in enumerate(results[:5], 1):  # 상위 5개만 출력
                    print(f"  {i}. {result['name']} - {result['price']}원 ({result['note']})")
            else:
                print(f"❌ {keyword} 검색 실패")
            
            time.sleep(2)  # 검색 간격
        
        print(f"\n=== 덴올 자동 로그인 최종 테스트 완료 ===")
        print(f"성공한 검색: {successful_searches}/{len(search_keywords)}")
        print(f"총 결과 수: {total_results}")
        
        return successful_searches > 0
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        if scraper:
            print("브라우저 종료 중...")
            scraper.close()

def main():
    parser = argparse.ArgumentParser(description='덴올 자동 로그인 테스트')
    parser.add_argument('--username', '-u', help='덴올 아이디')
    parser.add_argument('--password', '-p', help='덴올 비밀번호')
    parser.add_argument('--headless', action='store_true', help='브라우저 숨김 모드')
    parser.add_argument('--debug', action='store_true', help='디버그 모드')
    
    args = parser.parse_args()
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    success = test_denall_auto_login_final(
        username=args.username,
        password=args.password,
        headless=args.headless
    )
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main() 