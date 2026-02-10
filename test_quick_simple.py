#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import requests
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_bluepharm_simple():
    """블루팜코리아 간단 테스트 (SSL 인증서 무시)"""
    print("=== 블루팜코리아 간단 테스트 ===")
    try:
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        # SSL 인증서 무시
        response = session.get('https://www.bluepharm.co.kr/', timeout=10, verify=False)
        print(f"✅ 블루팜코리아 메인 페이지 접속 성공: {response.status_code}")
        search_response = session.get('https://www.bluepharm.co.kr/search', timeout=10, verify=False)
        print(f"✅ 블루팜코리아 검색 페이지 접속 성공: {search_response.status_code}")
        return True
    except requests.exceptions.SSLError as e:
        print(f"❌ 블루팜코리아 SSL 인증서 오류: {e}")
        return False
    except Exception as e:
        print(f"❌ 블루팜코리아 테스트 실패: {e}")
        return False

def test_denall_simple():
    """덴올 간단 테스트"""
    print("=== 덴올 간단 테스트 ===")
    try:
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        response = session.get('https://www.denall.com/', timeout=10)
        print(f"✅ 덴올 메인 페이지 접속 성공: {response.status_code}")
        search_data = {
            'keyword': '니트릴장갑',
            'page': 1,
            'size': 10
        }
        search_response = session.post('https://www.denall.com/api/search', json=search_data, timeout=10)
        if search_response.status_code == 404:
            print(f"❌ 덴올 검색 API 404: 엔드포인트 또는 인증 필요")
            return False
        print(f"✅ 덴올 검색 API 접속 성공: {search_response.status_code}")
        return True
    except Exception as e:
        print(f"❌ 덴올 테스트 실패: {e}")
        return False

def test_medicommall_simple():
    """메디컴몰 간단 테스트 (팝업 닫기 시도 제한 예시)"""
    print("=== 메디컴몰 간단 테스트 ===")
    try:
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        response = session.get('https://www.medicommall.co.kr/', timeout=10)
        print(f"✅ 메디컴몰 메인 페이지 접속 성공: {response.status_code}")
        session.cookies.set('GD5SESSID', '29kmdtr2laf3n0g62dfe', domain='.medicommall.co.kr')
        login_response = session.get('https://www.medicommall.co.kr/mypage', timeout=10)
        print(f"✅ 메디컴몰 로그인 페이지 접속 성공: {login_response.status_code}")
        # 팝업 닫기 루프 예시 (실제 Selenium 코드에서는 아래와 같이 제한)
        max_popup_close = 5
        popup_count = 0
        while popup_count < max_popup_close:
            # 실제 Selenium에서는 팝업 감지 및 닫기 시도
            # 예시: if popup_detected(): close_popup(); popup_count += 1
            popup_count += 1
        if popup_count == max_popup_close:
            print(f"⚠️ 팝업 닫기 {max_popup_close}회 시도 후 중단 (무한루프 방지)")
        return True
    except Exception as e:
        print(f"❌ 메디컴몰 테스트 실패: {e}")
        return False

def main():
    print("🚀 간단한 사이트 접속 테스트 시작")
    print("=" * 50)
    results = {}
    start_time = time.time()
    results['bluepharm'] = test_bluepharm_simple()
    results['denall'] = test_denall_simple()
    results['medicommall'] = test_medicommall_simple()
    end_time = time.time()
    print("\n" + "=" * 50)
    print("📊 테스트 결과 요약")
    print("=" * 50)
    for site, success in results.items():
        status = "✅ 성공" if success else "❌ 실패"
        print(f"{site}: {status}")
    print(f"\n⏱️ 총 소요 시간: {end_time - start_time:.2f}초")
    print("🎉 간단 테스트 완료!")

if __name__ == "__main__":
    main() 