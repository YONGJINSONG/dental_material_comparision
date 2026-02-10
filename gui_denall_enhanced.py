#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
치과재료 가격비교 GUI (덴올/블루팜코리아 개선 버전)
쿠키 로그인 문제 해결
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from database import DentalDatabase
from scraper import DentalScraper
import json
import time
import logging

class EnhancedDentalMaterialApp:
    """치과재료 가격비교 GUI (개선 버전)"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("치과재료 가격비교 시스템 (덴올/블루팜코리아 개선)")
        self.root.geometry("1400x900")
        
        # 로거 설정
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # 데이터베이스 초기화
        self.db = DentalDatabase()
        
        # 검색 설정
        self.search_mode = tk.StringVar(value="parallel")
        self.max_workers = tk.IntVar(value=3)
        
        # 쿠키 설정 (자동 로드)
        self.cookies = self._load_cookies()
        self.logger.info(f"로드된 쿠키: {list(self.cookies.keys()) if self.cookies else '없음'}")
        
        # GUI 구성
        self.setup_gui()
        
        # 프로그램 종료 시 정리
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _load_cookies(self):
        """쿠키 설정 자동 로드"""
        try:
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                self.logger.info("쿠키 설정 자동 로드 성공")
                return cookies
        except Exception as e:
            self.logger.warning(f"쿠키 설정 로드 실패: {e}")
            return {}
    
    def setup_gui(self):
        """GUI 구성"""
        # 메인 프레임
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 노트북 (탭) 생성
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 재료 검색 탭
        self.search_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.search_frame, text="재료 검색")
        self.setup_search_tab()
        
        # 로그인 상태 탭
        self.login_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.login_frame, text="로그인 상태")
        self.setup_login_tab()
    
    def setup_search_tab(self):
        """검색 탭 설정"""
        # 검색 입력 프레임
        input_frame = ttk.Frame(self.search_frame)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(input_frame, text="검색할 재료명:").pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(input_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=(10, 5))
        
        # 사이트 선택
        ttk.Label(input_frame, text="사이트:").pack(side=tk.LEFT, padx=(20, 5))
        self.site_var = tk.StringVar(value="전체")
        site_combo = ttk.Combobox(input_frame, textvariable=self.site_var, width=15)
        site_combo['values'] = ['전체', '덴올 (개선됨)', '블루팜코리아 (개선됨)', '메디컴몰', '이덴트', 'DV몰']
        site_combo.pack(side=tk.LEFT, padx=(5, 10))
        
        # 검색 버튼
        search_btn = ttk.Button(input_frame, text="검색 시작", command=self.search_materials)
        search_btn.pack(side=tk.RIGHT)
        
        # 현재 쿠키 상태 표시
        status_frame = ttk.LabelFrame(self.search_frame, text="현재 로그인 상태")
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        cookie_status = []
        if self.cookies.get('denall_jsessionid'):
            cookie_status.append("✅ 덴올: 로그인됨")
        else:
            cookie_status.append("❌ 덴올: 로그인 필요")
            
        if self.cookies.get('bluepharm_phpsessid'):
            cookie_status.append("✅ 블루팜코리아: 로그인됨")
        else:
            cookie_status.append("❌ 블루팜코리아: 로그인 필요")
            
        if self.cookies.get('medicommall_gd5sessid'):
            cookie_status.append("✅ 메디컴몰: 로그인됨")
        else:
            cookie_status.append("❌ 메디컴몰: 로그인 필요")
        
        status_text = "\n".join(cookie_status)
        status_label = ttk.Label(status_frame, text=status_text, justify=tk.LEFT, font=("Consolas", 9))
        status_label.pack(padx=5, pady=5)
        
        # 검색 옵션 프레임
        options_frame = ttk.Frame(self.search_frame)
        options_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 검색 모드 선택
        ttk.Label(options_frame, text="검색 모드:").pack(side=tk.LEFT)
        parallel_radio = ttk.Radiobutton(options_frame, text="병렬 검색 (빠름)", 
                                       variable=self.search_mode, value="parallel")
        parallel_radio.pack(side=tk.LEFT, padx=(5, 10))
        
        sequential_radio = ttk.Radiobutton(options_frame, text="순차 검색 (안정적)", 
                                         variable=self.search_mode, value="sequential")
        sequential_radio.pack(side=tk.LEFT, padx=(5, 10))
        
        # 병렬 처리 설정
        ttk.Label(options_frame, text="최대 스레드:").pack(side=tk.LEFT, padx=(20, 5))
        workers_spin = ttk.Spinbox(options_frame, from_=1, to=5, width=5, 
                                 textvariable=self.max_workers)
        workers_spin.pack(side=tk.LEFT, padx=(5, 10))
        
        # 진행 상황 표시
        progress_frame = ttk.Frame(self.search_frame)
        progress_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.progress_var = tk.StringVar(value="대기 중...")
        ttk.Label(progress_frame, textvariable=self.progress_var).pack(side=tk.LEFT)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))
        
        # 검색 결과 프레임
        result_frame = ttk.Frame(self.search_frame)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 검색 결과 트리뷰
        columns = ('사이트', '상품명', '가격', '비고', '검색시간')
        self.search_tree = ttk.Treeview(result_frame, columns=columns, show='headings')
        
        for col in columns:
            self.search_tree.heading(col, text=col)
            if col == '사이트':
                self.search_tree.column(col, width=120)
            elif col == '상품명':
                self.search_tree.column(col, width=400)
            elif col == '가격':
                self.search_tree.column(col, width=100)
            elif col == '비고':
                self.search_tree.column(col, width=200)
            else:
                self.search_tree.column(col, width=100)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.search_tree.yview)
        self.search_tree.configure(yscrollcommand=scrollbar.set)
        
        self.search_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def setup_login_tab(self):
        """로그인 상태 탭 설정"""
        # 메인 프레임
        main_frame = ttk.Frame(self.login_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 현재 쿠키 정보 표시
        cookie_frame = ttk.LabelFrame(main_frame, text="현재 쿠키 정보")
        cookie_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.cookie_info_text = tk.Text(cookie_frame, height=10, width=80)
        self.cookie_info_text.pack(padx=5, pady=5)
        
        # 버튼 프레임
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="로그인 상태 확인", command=self.check_login_status).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="쿠키 추출 도구 실행", command=self.run_cookie_extractor).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="쿠키 새로고침", command=self.refresh_cookies).pack(side=tk.LEFT, padx=5)
        
        # 초기 쿠키 정보 표시
        self.update_cookie_info_display()
    
    def search_materials(self):
        """재료 검색 실행"""
        material_name = self.search_entry.get().strip()
        if not material_name:
            messagebox.showwarning("경고", "검색할 재료명을 입력하세요.")
            return
        
        # 검색 모드에 따라 다른 처리
        if self.search_mode.get() == "parallel":
            self.search_materials_parallel(material_name)
        else:
            self.search_materials_sequential(material_name)
    
    def search_materials_parallel(self, material_name):
        """병렬 검색 실행"""
        def parallel_search_thread():
            try:
                self.progress_var.set("병렬 검색 시작...")
                self.progress_bar.start()
                
                # 활성화된 사이트 목록 가져오기
                sites = self.get_active_sites()
                
                start_time = time.time()
                all_results = []
                
                def search_site(site_name):
                    """개별 사이트 검색 함수 (쿠키 적용 개선)"""
                    try:
                        # 각 스레드마다 별도의 스크래퍼 인스턴스 생성
                        thread_scraper = DentalScraper(headless=True)
                        
                        # 쿠키 적용 (개선된 버전)
                        self.logger.info(f"{site_name} 검색 시작 - 쿠키 적용 중...")
                        
                        # 덴올 쿠키 적용
                        if site_name == '덴올' and self.cookies.get('denall_jsessionid'):
                            thread_scraper.set_denall_cookie(self.cookies['denall_jsessionid'])
                            self.logger.info(f"덴올 쿠키 적용: {self.cookies['denall_jsessionid'][:20]}...")
                        
                        # 블루팜코리아 쿠키 적용
                        elif site_name == '블루팜코리아' and self.cookies.get('bluepharm_phpsessid'):
                            thread_scraper.set_bluepharm_cookie(self.cookies['bluepharm_phpsessid'])
                            self.logger.info(f"블루팜코리아 쿠키 적용: {self.cookies['bluepharm_phpsessid'][:20]}...")
                        
                        # 메디컴몰 쿠키 적용
                        elif site_name == '메디컴몰' and self.cookies.get('medicommall_gd5sessid'):
                            thread_scraper.set_medicommall_cookie(self.cookies['medicommall_gd5sessid'])
                            self.logger.info(f"메디컴몰 쿠키 적용: {self.cookies['medicommall_gd5sessid'][:20]}...")
                        
                        # 연결 풀 충돌 방지를 위한 짧은 지연
                        import random
                        time.sleep(random.uniform(0.1, 0.5))
                        
                        # 검색 실행
                        results = thread_scraper.search_material(site_name, material_name)
                        thread_scraper.close()
                        
                        self.logger.info(f"{site_name} 검색 완료: {len(results)}개 결과")
                        return results
                        
                    except Exception as e:
                        self.logger.error(f"{site_name} 검색 실패: {e}")
                        return []
                
                with ThreadPoolExecutor(max_workers=self.max_workers.get()) as executor:
                    # 각 사이트별 검색 작업 제출
                    future_to_site = {
                        executor.submit(search_site, site): site
                        for site in sites
                    }
                    
                    # 완료된 작업들 처리
                    completed_count = 0
                    for future in as_completed(future_to_site):
                        site = future_to_site[future]
                        completed_count += 1
                        try:
                            self.progress_var.set(f"{site} 검색 완료 ({completed_count}/{len(sites)})")
                            results = future.result()
                            all_results.extend(results)
                        except Exception as e:
                            self.logger.error(f"{site} 검색 실패: {e}")
                
                end_time = time.time()
                search_time = end_time - start_time
                
                # 결과 표시
                self.root.after(0, lambda: self.display_search_results(all_results, search_time))
                
            except Exception as e:
                error_msg = str(e)
                self.logger.error(f"병렬 검색 실패: {error_msg}")
                self.root.after(0, lambda: messagebox.showerror("검색 오류", f"검색 중 오류가 발생했습니다:\n{error_msg}"))
            finally:
                self.root.after(0, lambda: self.progress_bar.stop())
                self.root.after(0, lambda: self.progress_var.set("검색 완료"))
        
        # 별도 스레드에서 검색 실행
        search_thread = threading.Thread(target=parallel_search_thread)
        search_thread.daemon = True
        search_thread.start()
    
    def search_materials_sequential(self, material_name):
        """순차 검색 실행"""
        def sequential_search_thread():
            try:
                self.progress_var.set("순차 검색 시작...")
                self.progress_bar.start()
                
                # 활성화된 사이트 목록 가져오기
                sites = self.get_active_sites()
                
                start_time = time.time()
                all_results = []
                
                # 순차적으로 각 사이트 검색
                for i, site in enumerate(sites):
                    try:
                        self.progress_var.set(f"{site} 검색 중... ({i+1}/{len(sites)})")
                        
                        # 스크래퍼 인스턴스 생성
                        scraper = DentalScraper(headless=True)
                        
                        # 쿠키 적용
                        if site == '덴올' and self.cookies.get('denall_jsessionid'):
                            scraper.set_denall_cookie(self.cookies['denall_jsessionid'])
                        elif site == '블루팜코리아' and self.cookies.get('bluepharm_phpsessid'):
                            scraper.set_bluepharm_cookie(self.cookies['bluepharm_phpsessid'])
                        elif site == '메디컴몰' and self.cookies.get('medicommall_gd5sessid'):
                            scraper.set_medicommall_cookie(self.cookies['medicommall_gd5sessid'])
                        
                        # 검색 실행
                        results = scraper.search_material(site, material_name)
                        all_results.extend(results)
                        
                        scraper.close()
                        
                    except Exception as e:
                        self.logger.error(f"{site} 검색 실패: {e}")
                        continue
                
                end_time = time.time()
                search_time = end_time - start_time
                
                # 결과 표시
                self.root.after(0, lambda: self.display_search_results(all_results, search_time))
                
            except Exception as e:
                error_msg = str(e)
                self.logger.error(f"순차 검색 실패: {error_msg}")
                self.root.after(0, lambda: messagebox.showerror("검색 오류", f"검색 중 오류가 발생했습니다:\n{error_msg}"))
            finally:
                self.root.after(0, lambda: self.progress_bar.stop())
                self.root.after(0, lambda: self.progress_var.set("검색 완료"))
        
        # 별도 스레드에서 검색 실행
        search_thread = threading.Thread(target=sequential_search_thread)
        search_thread.daemon = True
        search_thread.start()
    
    def get_active_sites(self):
        """활성화된 사이트 목록 반환"""
        # 선택된 사이트에 따라 필터링
        selected_site = self.site_var.get()
        
        # 기본 사이트 정보
        all_sites = ['덴올', '블루팜코리아', '메디컴몰', '이덴트', 'DV몰']
        
        if selected_site == "전체":
            return all_sites
        else:
            # 선택된 사이트만 반환
            site_name = selected_site.split(' ')[0]  # "(개선됨)" 부분 제거
            return [site_name]
    
    def display_search_results(self, results, search_time):
        """검색 결과 표시"""
        try:
            # 기존 결과 삭제
            for item in self.search_tree.get_children():
                self.search_tree.delete(item)
            
            if not results:
                messagebox.showinfo("검색 결과", "검색 결과가 없습니다.")
                return
            
            # 결과 정렬 (가격 순)
            results.sort(key=lambda x: x.get('price', 0) if x.get('price', 0) > 0 else float('inf'))
            
            # 결과 표시
            for result in results:
                site = result.get('site', '알 수 없음')
                name = result.get('name', '알 수 없음')
                price = result.get('price', 0)
                note = result.get('note', '')
                
                # 가격 표시 형식
                if price > 0:
                    price_str = f"{price:,}원"
                else:
                    price_str = "가격 정보 없음"
                
                self.search_tree.insert('', 'end', values=(
                    site, name, price_str, note, f"{search_time:.1f}초"
                ))
            
            # 결과 요약 메시지
            total_count = len(results)
            valid_price_count = len([r for r in results if r.get('price', 0) > 0])
            
            summary = f"검색 완료: 총 {total_count}개 상품 ({valid_price_count}개 가격 정보 포함)"
            self.progress_var.set(summary)
            
        except Exception as e:
            self.logger.error(f"검색 결과 표시 실패: {e}")
            messagebox.showerror("오류", f"검색 결과 표시 중 오류가 발생했습니다:\n{e}")
    
    def check_login_status(self):
        """로그인 상태 확인"""
        def check_status_thread():
            try:
                self.cookie_info_text.delete(1.0, tk.END)
                self.cookie_info_text.insert(tk.END, "로그인 상태 확인 중...\n")
                
                # check_login_status.py 실행
                import subprocess
                result = subprocess.run(['python', 'check_login_status.py'], 
                                      capture_output=True, text=True, encoding='utf-8')
                
                if result.returncode == 0:
                    self.cookie_info_text.delete(1.0, tk.END)
                    self.cookie_info_text.insert(tk.END, result.stdout)
                else:
                    self.cookie_info_text.delete(1.0, tk.END)
                    self.cookie_info_text.insert(tk.END, f"오류 발생:\n{result.stderr}")
                    
            except Exception as e:
                self.cookie_info_text.delete(1.0, tk.END)
                self.cookie_info_text.insert(tk.END, f"로그인 상태 확인 실패: {e}")
        
        # 별도 스레드에서 실행
        check_thread = threading.Thread(target=check_status_thread)
        check_thread.daemon = True
        check_thread.start()
    
    def run_cookie_extractor(self):
        """쿠키 추출 도구 실행"""
        try:
            import subprocess
            subprocess.Popen(['python', 'cookie_extractor.py'])
            messagebox.showinfo("정보", "쿠키 추출 도구가 실행되었습니다.")
        except Exception as e:
            messagebox.showerror("오류", f"쿠키 추출 도구 실행 실패: {e}")
    
    def refresh_cookies(self):
        """쿠키 새로고침"""
        self.cookies = self._load_cookies()
        self.update_cookie_info_display()
        messagebox.showinfo("정보", "쿠키 설정이 새로고침되었습니다.")
    
    def update_cookie_info_display(self):
        """쿠키 정보 표시 업데이트"""
        cookie_text = "현재 쿠키 정보:\n\n"
        
        if self.cookies:
            for key, value in self.cookies.items():
                cookie_text += f"{key}: {value[:20]}... (길이: {len(value)})\n"
            
            cookie_text += "\n로그인 상태:\n"
            if self.cookies.get('denall_jsessionid'):
                cookie_text += "✅ 덴올: 로그인됨\n"
            else:
                cookie_text += "❌ 덴올: 로그인 필요\n"
                
            if self.cookies.get('bluepharm_phpsessid'):
                cookie_text += "✅ 블루팜코리아: 로그인됨\n"
            else:
                cookie_text += "❌ 블루팜코리아: 로그인 필요\n"
                
            if self.cookies.get('medicommall_gd5sessid'):
                cookie_text += "✅ 메디컴몰: 로그인됨\n"
            else:
                cookie_text += "❌ 메디컴몰: 로그인 필요\n"
        else:
            cookie_text += "설정된 쿠키가 없습니다.\n"
            cookie_text += "쿠키 추출 도구를 사용하여 로그인 정보를 설정하세요."
        
        self.cookie_info_text.delete(1.0, tk.END)
        self.cookie_info_text.insert(tk.END, cookie_text)
    
    def on_closing(self):
        """프로그램 종료 시 정리"""
        try:
            self.root.destroy()
        except Exception as e:
            self.logger.error(f"프로그램 종료 중 오류: {e}")

def main():
    """메인 함수"""
    root = tk.Tk()
    app = EnhancedDentalMaterialApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()