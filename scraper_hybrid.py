#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from scraper_lightning_fast import LightningFastDentalScraper
from scraper import DentalScraper

class HybridDentalScraper:
    def __init__(self, max_workers=3):
        self.logger = logging.getLogger(__name__)
        self.max_workers = max_workers
        
        # 로깅 설정
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # HTTP 기반 스크래퍼 (빠른 검색용)
        self.http_scraper = LightningFastDentalScraper(max_workers=5)
        
        # Selenium 기반 스크래퍼 (로그인 필요 사이트용)
        self.selenium_scraper = None
    
    def search_all_sites_hybrid(self, material_name):
        """하이브리드 검색: HTTP + Selenium 조합"""
        results = {}
        
        start_time = time.time()
        self.logger.info(f"하이브리드 검색 시작: {material_name}")
        
        # 1단계: HTTP 기반 빠른 검색 (이덴트, DV몰 시도)
        http_results = self.http_scraper.search_all_sites_lightning_fast(material_name)
        
        # 이덴트는 HTTP로 성공하면 사용
        if http_results.get("이덴트"):
            results["이덴트"] = http_results["이덴트"]
            self.logger.info(f"이덴트 HTTP 검색 성공: {len(http_results['이덴트'])}개")
        
        # 2단계: Selenium 기반 검색 (로그인 필요 사이트들)
        selenium_sites = []
        if not http_results.get("DV몰"):
            selenium_sites.append("DV몰")
        if not http_results.get("메디컴몰"):
            selenium_sites.append("메디컴몰")
        if not http_results.get("덴올"):
            selenium_sites.append("덴올")
        if not http_results.get("블루팜코리아"):
            selenium_sites.append("블루팜코리아")
        
        if selenium_sites:
            self.logger.info(f"Selenium 검색 대상: {selenium_sites}")
            selenium_results = self._search_selenium_sites(material_name, selenium_sites)
            results.update(selenium_results)
        
        end_time = time.time()
        total_time = end_time - start_time
        self.logger.info(f"하이브리드 검색 완료: {total_time:.2f}초 소요")
        
        return results
    
    def _search_selenium_sites(self, material_name, sites):
        """Selenium 기반 사이트 검색"""
        results = {}
        
        if not self.selenium_scraper:
            self.selenium_scraper = DentalScraper(headless=True)
        
        for site in sites:
            try:
                self.logger.info(f"Selenium 검색 시작: {site}")
                site_results = self.selenium_scraper.search_material(site, material_name)
                results[site] = site_results
                self.logger.info(f"{site} Selenium 검색 완료: {len(site_results)}개")
            except Exception as e:
                self.logger.error(f"{site} Selenium 검색 실패: {e}")
                results[site] = []
        
        return results
    
    def set_login_cookies(self, medicommall_cookie=None, denall_cookie=None, bluepharm_cookie=None):
        """로그인 쿠키 설정"""
        if self.selenium_scraper:
            if medicommall_cookie:
                self.selenium_scraper.set_medicommall_cookie(medicommall_cookie)
            if denall_cookie:
                self.selenium_scraper.set_denall_cookie(denall_cookie)
            if bluepharm_cookie:
                self.selenium_scraper.set_bluepharm_cookie(bluepharm_cookie)
    
    def close(self):
        """리소스 정리"""
        if self.selenium_scraper:
            self.selenium_scraper.close()

# 테스트 함수
def test_hybrid_scraper():
    print("=== 하이브리드 치과재료 검색 테스트 ===")
    
    scraper = HybridDentalScraper(max_workers=3)
    
    try:
        # 로그인 쿠키 설정 (필요시)
        # scraper.set_login_cookies(
        #     medicommall_cookie="your_cookie_here",
        #     denall_cookie="your_cookie_here",
        #     bluepharm_cookie="your_cookie_here"
        # )
        
        results = scraper.search_all_sites_hybrid("마스크")
        
        print(f"\n검색 결과 요약:")
        for site, site_results in results.items():
            print(f"  {site}: {len(site_results)}개 상품")
            if site_results:
                for i, item in enumerate(site_results[:3]):
                    print(f"    {i+1}. {item['name'][:50]}... - {item['price']:,}원")
                if len(site_results) > 3:
                    print(f"    ... 외 {len(site_results)-3}개")
            print()
            
    except Exception as e:
        print(f"테스트 실패: {e}")
    finally:
        scraper.close()

if __name__ == "__main__":
    test_hybrid_scraper() 