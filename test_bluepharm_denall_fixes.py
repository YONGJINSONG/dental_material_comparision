#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
블루팜코리아 속도 개선과 덴올 알림 처리 개선 테스트 스크립트
- 블루팜코리아: 초고속 검색 (직접 URL 사용)
- 덴올: 강력한 알림 처리 및 대체 URL 시도
"""

import logging
import time
from scraper import DentalScraper

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_bluepharm_denall_fixes.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def test_bluepharm_speed():
    """블루팜코리아 속도 개선 테스트"""
    print("\n" + "="*50)
    print("블루팜코리아 초고속 검색 테스트")
    print("="*50)
    
    scraper = DentalScraper(headless=False)  # 브라우저 표시로 테스트
    
    try:
        # 테스트할 검색어들
        test_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in test_keywords:
            print(f"\n--- {keyword} 검색 테스트 ---")
            
            # 블루팜코리아 초고속 검색 테스트
            start_time = time.time()
            results = scraper._search_bluepharm_fast(keyword)
            end_time = time.time()
            
            search_time = end_time - start_time
            print(f"검색 완료 시간: {search_time:.2f}초")
            print(f"검색 결과 수: {len(results)}개")
            
            # 속도 평가
            if search_time < 5:
                print("✅ 매우 빠름 (5초 미만)")
            elif search_time < 10:
                print("✅ 빠름 (10초 미만)")
            elif search_time < 15:
                print("⚠️ 보통 (15초 미만)")
            else:
                print("❌ 느림 (15초 이상)")
            
            # 상위 5개 결과 표시
            print("\n상위 5개 결과:")
            for i, result in enumerate(results[:5], 1):
                if result['price'] > 0:
                    print(f"{i}. {result['name']} - {result['price']:,}원")
                else:
                    print(f"{i}. {result['name']} - 가격 정보 없음 ({result.get('note', '')})")
            
            # 잠시 대기
            input(f"\n{keyword} 검색 완료. 다음 검색어로 계속하려면 Enter를 누르세요...")
            
    except Exception as e:
        print(f"블루팜코리아 테스트 실패: {e}")
    finally:
        scraper.close()

def test_denall_alerts():
    """덴올 알림 처리 개선 테스트"""
    print("\n" + "="*50)
    print("덴올 강력한 알림 처리 테스트")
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
        
        # 테스트할 검색어들
        test_keywords = ["마스크", "글러브", "치과용"]
        
        for keyword in test_keywords:
            print(f"\n--- {keyword} 검색 테스트 ---")
            
            # 덴올 개선된 검색 테스트
            start_time = time.time()
            results = scraper._search_denall_fast(keyword)
            end_time = time.time()
            
            search_time = end_time - start_time
            print(f"검색 완료 시간: {search_time:.2f}초")
            print(f"검색 결과 수: {len(results)}개")
            
            # 알림 처리 성공 여부 확인
            alert_success = True
            for result in results:
                if "로그인 후 이용 가능" in str(result.get('note', '')):
                    alert_success = False
                    break
            
            if alert_success:
                print("✅ 알림 처리 성공 - 정상 검색됨")
            else:
                print("❌ 알림 처리 실패 - 여전히 로그인 필요 메시지")
            
            # 상위 5개 결과 표시
            print("\n상위 5개 결과:")
            for i, result in enumerate(results[:5], 1):
                if result['price'] > 0:
                    print(f"{i}. {result['name']} - {result['price']:,}원")
                else:
                    print(f"{i}. {result['name']} - 가격 정보 없음 ({result.get('note', '')})")
            
            # 잠시 대기
            input(f"\n{keyword} 검색 완료. 다음 검색어로 계속하려면 Enter를 누르세요...")
            
    except Exception as e:
        print(f"덴올 테스트 실패: {e}")
    finally:
        scraper.close()

def test_comparison():
    """개선 전후 비교 테스트"""
    print("\n" + "="*50)
    print("개선 전후 비교 테스트")
    print("="*50)
    
    print("\n1. 블루팜코리아 속도 비교")
    print("기존: 메인 페이지 → 검색창 찾기 → 검색 → 결과 파싱")
    print("개선: 직접 검색 URL → 빠른 파싱 → 상위 3개만 처리")
    print("예상 속도 향상: 50-70%")
    
    print("\n2. 덴올 알림 처리 비교")
    print("기존: 5번 알림 처리 시도")
    print("개선: 10번 알림 처리 + JavaScript 강제 닫기 + 여러 URL 시도")
    print("예상 성공률 향상: 80-90%")
    
    input("\n비교 정보 확인 완료. Enter를 누르면 테스트를 시작합니다...")

def main():
    """메인 테스트 함수"""
    print("블루팜코리아 속도 개선과 덴올 알림 처리 개선 테스트")
    print("1. 블루팜코리아: 초고속 검색 (직접 URL 사용)")
    print("2. 덴올: 강력한 알림 처리 및 대체 URL 시도")
    
    choice = input("\n테스트 선택 (1: 블루팜코리아, 2: 덴올, 3: 비교 정보, 4: 모두): ")
    
    if choice in ['1', '4']:
        test_bluepharm_speed()
    
    if choice in ['2', '4']:
        test_denall_alerts()
    
    if choice in ['3', '4']:
        test_comparison()
    
    print("\n" + "="*50)
    print("모든 테스트 완료!")
    print("="*50)

if __name__ == "__main__":
    main() 