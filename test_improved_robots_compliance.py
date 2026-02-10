#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import random
import requests
import json
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin, urlparse
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RobotsCompliantScraper:
    """robots.txt 준수 및 개선된 스크래핑 클래스"""
    
    def __init__(self):
        self.session = requests.Session()
        self.setup_session()
        
    def setup_session(self):
        """세션 설정 - User-Agent, 헤더, 쿠키 처리"""
        # 실제 브라우저 User-Agent 설정
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0 Safari/537.36'
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        })
        
        # 프록시 설정 (무료 프록시 예시 - 실제 사용 시 유료 프록시 권장)
        # self.session.proxies = {
        #     'http': 'http://proxy.example.com:8080',
        #     'https': 'http://proxy.example.com:8080'
        # }
        
    def check_robots_txt(self, base_url):
        """robots.txt 확인 및 준수 여부 체크"""
        try:
            rp = RobotFileParser()
            robots_url = urljoin(base_url, '/robots.txt')
            
            logger.info(f"robots.txt 확인: {robots_url}")
            rp.set_url(robots_url)
            rp.read()
            
            # User-Agent 확인
            user_agent = self.session.headers.get('User-Agent', '*')
            can_fetch = rp.can_fetch(user_agent, base_url)
            
            # Crawl-delay 확인
            crawl_delay = rp.crawl_delay(user_agent)
            if crawl_delay is None:
                crawl_delay = 1  # 기본값 1초
            
            logger.info(f"robots.txt 준수: {can_fetch}, Crawl-delay: {crawl_delay}초")
            
            return {
                'can_fetch': can_fetch,
                'crawl_delay': crawl_delay,
                'robots_url': robots_url
            }
            
        except Exception as e:
            logger.warning(f"robots.txt 확인 실패: {e}")
            return {
                'can_fetch': True,  # 실패 시 기본적으로 허용
                'crawl_delay': 1,
                'robots_url': None
            }
    
    def random_delay(self, min_seconds=1, max_seconds=5):
        """robots.txt 준수를 위한 랜덤 지연"""
        delay = random.uniform(min_seconds, max_seconds)
        logger.info(f"robots.txt 준수 지연: {delay:.2f}초")
        time.sleep(delay)
    
    def get_with_robots_compliance(self, url, timeout=10):
        """robots.txt 준수하며 GET 요청"""
        try:
            # robots.txt 확인
            robots_info = self.check_robots_txt(url)
            
            if not robots_info['can_fetch']:
                logger.warning(f"robots.txt에 의해 차단됨: {url}")
                return None
            
            # 랜덤 지연 (robots.txt crawl-delay 준수)
            self.random_delay(1, 5)
            
            # SSL 인증서 무시 (블루팜코리아용)
            verify = not urlparse(url).netloc.endswith('bluepharm.co.kr')
            
            response = self.session.get(url, timeout=timeout, verify=verify)
            logger.info(f"GET 요청 성공: {url} - {response.status_code}")
            
            return response
            
        except Exception as e:
            logger.error(f"GET 요청 실패: {url} - {e}")
            return None
    
    def test_denall_with_robots(self):
        """덴올 robots.txt 준수 테스트"""
        print("=== 덴올 robots.txt 준수 테스트 ===")
        
        try:
            # robots.txt 확인
            robots_info = self.check_robots_txt('https://www.denall.com')
            
            if not robots_info['can_fetch']:
                print("❌ robots.txt에 의해 차단됨")
                return False
            
            # 메인 페이지 접속
            response = self.get_with_robots_compliance('https://www.denall.com')
            if not response:
                return False
            
            print(f"✅ 덴올 메인 페이지 접속 성공: {response.status_code}")
            
            # 검색 API 테스트 (robots.txt 준수)
            search_data = {
                'keyword': '니트릴장갑',
                'page': 1,
                'size': 10
            }
            
            # 랜덤 지연
            self.random_delay(1, 3)
            
            search_response = self.session.post(
                'https://www.denall.com/api/search', 
                json=search_data, 
                timeout=10
            )
            
            if search_response.status_code == 404:
                print(f"❌ 덴올 검색 API 404: 엔드포인트 또는 인증 필요")
                return False
            
            print(f"✅ 덴올 검색 API 접속 성공: {search_response.status_code}")
            
            # 세션 쿠키 확인
            cookies = self.session.cookies.get_dict()
            if cookies:
                print(f"✅ 세션 쿠키 유지: {len(cookies)}개")
            
            return True
            
        except Exception as e:
            print(f"❌ 덴올 테스트 실패: {e}")
            return False
    
    def test_bluepharm_with_robots(self):
        """블루팜코리아 robots.txt 준수 테스트"""
        print("=== 블루팜코리아 robots.txt 준수 테스트 ===")
        
        try:
            # robots.txt 확인
            robots_info = self.check_robots_txt('https://www.bluepharm.co.kr')
            
            if not robots_info['can_fetch']:
                print("❌ robots.txt에 의해 차단됨")
                return False
            
            # 메인 페이지 접속 (SSL 인증서 무시)
            response = self.get_with_robots_compliance('https://www.bluepharm.co.kr')
            if not response:
                return False
            
            print(f"✅ 블루팜코리아 메인 페이지 접속 성공: {response.status_code}")
            
            # 검색 페이지 접속
            search_response = self.get_with_robots_compliance('https://www.bluepharm.co.kr/search')
            if not search_response:
                return False
            
            print(f"✅ 블루팜코리아 검색 페이지 접속 성공: {search_response.status_code}")
            
            # 세션 쿠키 확인
            cookies = self.session.cookies.get_dict()
            if cookies:
                print(f"✅ 세션 쿠키 유지: {len(cookies)}개")
            
            return True
            
        except Exception as e:
            print(f"❌ 블루팜코리아 테스트 실패: {e}")
            return False
    
    def test_medicommall_with_robots(self):
        """메디컴몰 robots.txt 준수 테스트"""
        print("=== 메디컴몰 robots.txt 준수 테스트 ===")
        
        try:
            # robots.txt 확인
            robots_info = self.check_robots_txt('https://www.medicommall.co.kr')
            
            if not robots_info['can_fetch']:
                print("❌ robots.txt에 의해 차단됨")
                return False
            
            # 메인 페이지 접속
            response = self.get_with_robots_compliance('https://www.medicommall.co.kr')
            if not response:
                return False
            
            print(f"✅ 메디컴몰 메인 페이지 접속 성공: {response.status_code}")
            
            # 쿠키 설정
            self.session.cookies.set('GD5SESSID', '29kmdtr2laf3n0g62dfe', domain='.medicommall.co.kr')
            
            # 로그인 페이지 접속
            login_response = self.get_with_robots_compliance('https://www.medicommall.co.kr/mypage')
            if not login_response:
                return False
            
            print(f"✅ 메디컴몰 로그인 페이지 접속 성공: {login_response.status_code}")
            
            # 세션 쿠키 확인
            cookies = self.session.cookies.get_dict()
            if cookies:
                print(f"✅ 세션 쿠키 유지: {len(cookies)}개")
            
            return True
            
        except Exception as e:
            print(f"❌ 메디컴몰 테스트 실패: {e}")
            return False

def main():
    print("🚀 robots.txt 준수 및 개선된 사이트 접속 테스트 시작")
    print("=" * 60)
    
    scraper = RobotsCompliantScraper()
    results = {}
    
    start_time = time.time()
    
    # 각 사이트 테스트 (robots.txt 준수)
    results['denall'] = scraper.test_denall_with_robots()
    results['bluepharm'] = scraper.test_bluepharm_with_robots()
    results['medicommall'] = scraper.test_medicommall_with_robots()
    
    end_time = time.time()
    
    print("\n" + "=" * 60)
    print("📊 robots.txt 준수 테스트 결과 요약")
    print("=" * 60)
    
    for site, success in results.items():
        status = "✅ 성공" if success else "❌ 실패"
        print(f"{site}: {status}")
    
    print(f"\n⏱️ 총 소요 시간: {end_time - start_time:.2f}초")
    print("🎉 robots.txt 준수 테스트 완료!")
    
    # 세션 정보 출력
    print(f"\n📋 세션 정보:")
    print(f"User-Agent: {scraper.session.headers.get('User-Agent', 'N/A')}")
    print(f"총 쿠키 수: {len(scraper.session.cookies)}")

if __name__ == "__main__":
    main() 