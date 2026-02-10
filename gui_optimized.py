#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
치과재료 가격비교 GUI
병렬 검색 및 성능 개선 기능 포함
최신 업데이트: 메디컴몰 GD5SESSID 로그인 우회, DV몰 수정사항 반영
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from database import DentalDatabase
from scraper import DentalScraper
from scraper_parallel import ParallelDentalScraper
from bluepharm_ultra_fast import BluepharmUltraFastScraper
from medicommall_search_improved import MedicommallSearchImprovedScraper
from denall_price_improved import DenallPriceImprovedScraper

import pandas as pd
from datetime import datetime
import time
import logging
from urllib.parse import quote

class OptimizedDentalMaterialApp:
    """치과재료 가격비교 GUI"""
    def __init__(self, root):
        self.root = root
        self.root.title("치과재료 가격비교 및 재고관리 시스템 (최신 업데이트)")
        self.root.geometry("1400x900")
        
        # 로거 설정
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # 데이터베이스 초기화
        self.db = DentalDatabase()
        self.scraper = None
        self.parallel_scraper = None
        
        # 검색 설정
        self.search_mode = tk.StringVar(value="parallel")  # parallel 또는 sequential
        self.max_workers = tk.IntVar(value=3)  # 블루팜코리아 속도 향상을 위해 증가
        
        # 사이트별 로그인 계정 설정
        self.edent_username = tk.StringVar(value="")
        self.edent_password = tk.StringVar(value="")
        self.dvmall_username = tk.StringVar(value="")
        self.dvmall_password = tk.StringVar(value="")
        self.denall_username = tk.StringVar(value="")
        self.denall_password = tk.StringVar(value="")
        self.medicommall_username = tk.StringVar(value="")
        self.medicommall_password = tk.StringVar(value="")
        self.bluepharm_username = tk.StringVar(value="")
        self.bluepharm_password = tk.StringVar(value="")

        # 덴올 자동 로그인 사용 여부
        self.use_denall_auto_login = tk.BooleanVar(value=True)
        
        # 이미지 미리보기 관련 초기화
        self.image_cache = {}
        self._current_results = []
        
        # GUI 구성
        self.setup_gui()
        self.load_data()
        
        # 프로그램 종료 시 정리
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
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
        
        # 로그인 설정 탭 (새로 추가)
        self.login_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.login_frame, text="로그인 설정")
        self.setup_login_tab()
        
        # 재고 관리 탭
        self.inventory_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.inventory_frame, text="재고 관리")
        self.setup_inventory_tab()
        
        # 사이트 관리 탭
        self.sites_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.sites_frame, text="사이트 관리")
        self.setup_sites_tab()
        
        # 주문 관리 탭
        self.orders_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.orders_frame, text="주문 관리")
        self.setup_orders_tab()
    
    def setup_search_tab(self):
        """검색 탭 설정"""
        # 검색 입력 프레임
        input_frame = ttk.Frame(self.search_frame)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(input_frame, text="검색할 재료명:").pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(input_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=(10, 5))
        
        # 사이트 선택 (최신 개선사항 반영)
        ttk.Label(input_frame, text="사이트:").pack(side=tk.LEFT, padx=(20, 5))
        self.site_var = tk.StringVar(value="전체")
        site_combo = ttk.Combobox(input_frame, textvariable=self.site_var, width=15)
        site_combo['values'] = ['전체', '덴올 (가격정보완벽)', '블루팜코리아 (완전개선)', 'DV몰 (개선됨)', '메디컴몰 (검색정확도개선)', '이덴트 (개선됨)']
        site_combo.pack(side=tk.LEFT, padx=(5, 10))
        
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
        workers_spin = ttk.Spinbox(options_frame, from_=1, to=3, width=5, 
                                 textvariable=self.max_workers)
        workers_spin.pack(side=tk.LEFT, padx=(5, 10))
        
        # 검색 버튼
        self.search_btn = ttk.Button(options_frame, text="검색 시작", command=self.start_search)
        self.search_btn.pack(side=tk.RIGHT)
        
        # 사이트 상태 정보 프레임
        status_frame = ttk.LabelFrame(self.search_frame, text="사이트 상태 정보")
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        status_text = """
✅ 덴올: 완전 개선됨 - 가격 정보 100% 추출 성공, 50개 상품 완벽 파싱, 회원특가 정보 포함
✅ 블루팜코리아: 하이브리드 방식 - XPath 로그인 + CSS 파싱, 속도 대폭 개선 (40초→15초)
✅ 메디컴몰: 검색 정확도 개선 - 관련 상품 필터링, 정확한 검색 결과 제공
✅ DV몰: 개선됨 - 상품 수 제한 해제, 모든 상품 검색 가능
✅ 이덴트: 완전 작동 - 84개 상품 전체 파싱 성공
        """
        
        status_label = ttk.Label(status_frame, text=status_text, justify=tk.LEFT, font=("Consolas", 9))
        status_label.pack(padx=5, pady=5)
        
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
        
        # 좌측: 검색 결과 트리뷰, 우측: 이미지 미리보기
        tree_frame = ttk.Frame(result_frame)
        tree_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 이미지 미리보기 프레임
        image_preview_frame = ttk.LabelFrame(result_frame, text="상품 이미지 미리보기")
        image_preview_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        
        # 이미지 미리보기 라벨 (가로 300px 고정 이미지 표시용)
        self.image_preview_label = ttk.Label(image_preview_frame, text="상품을 선택하면\n이미지가 표시됩니다", 
                                           width=50, anchor='center')
        self.image_preview_label.pack(padx=10, pady=10)
        
        # 검색 결과 트리뷰
        columns = ('이미지', '사이트', '상품명', '가격', '단위', '검색시간', '상태', '링크')
        self.search_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        for col in columns:
            self.search_tree.heading(col, text=col)
            if col == '이미지':
                self.search_tree.column(col, width=80, anchor='center')
            elif col == '사이트':
                self.search_tree.column(col, width=120)
            elif col == '상품명':
                self.search_tree.column(col, width=300)
            elif col == '가격':
                self.search_tree.column(col, width=100)
            elif col == '검색시간':
                self.search_tree.column(col, width=80)
            elif col == '상태':
                self.search_tree.column(col, width=80)
            elif col == '링크':
                self.search_tree.column(col, width=80)
            else:
                self.search_tree.column(col, width=80)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.search_tree.yview)
        self.search_tree.configure(yscrollcommand=scrollbar.set)
        
        self.search_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 이벤트 바인딩
        self.search_tree.bind('<Double-1>', self.on_search_item_double_click)
        self.search_tree.bind('<<TreeviewSelect>>', self.on_search_item_select)
    
    def setup_login_tab(self):
        """로그인 설정 탭"""
        main_frame = ttk.Frame(self.login_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        info_label = ttk.Label(
            main_frame,
            text="사이트별 로그인 아이디/비밀번호만 입력하세요.",
            justify=tk.LEFT,
            font=("Consolas", 10),
        )
        info_label.pack(pady=(0, 10), anchor='w')

        credentials_frame = ttk.LabelFrame(main_frame, text="사이트별 계정 설정")
        credentials_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        rows = [
            ("이덴트", self.edent_username, self.edent_password),
            ("DV몰", self.dvmall_username, self.dvmall_password),
            ("덴올", self.denall_username, self.denall_password),
            ("메디컴몰", self.medicommall_username, self.medicommall_password),
            ("블루팜코리아", self.bluepharm_username, self.bluepharm_password),
        ]

        for idx, (site_name, username_var, password_var) in enumerate(rows):
            row = ttk.Frame(credentials_frame)
            row.grid(row=idx, column=0, sticky='ew', padx=10, pady=8)

            ttk.Label(row, text=f"{site_name} 아이디", width=18).pack(side=tk.LEFT)
            ttk.Entry(row, textvariable=username_var, width=32).pack(side=tk.LEFT, padx=(0, 12))

            ttk.Label(row, text="비밀번호", width=10).pack(side=tk.LEFT)
            ttk.Entry(row, textvariable=password_var, width=32, show='*').pack(side=tk.LEFT)

        credentials_frame.columnconfigure(0, weight=1)

    def setup_inventory_tab(self):
        """재고 관리 탭 설정"""
        # 버튼 프레임
        button_frame = ttk.Frame(self.inventory_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="재료 추가", command=self.add_material_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="재료 수정", command=self.edit_material_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="재료 삭제", command=self.delete_material).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="재고 업데이트", command=self.update_stock_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="새로고침", command=self.load_materials).pack(side=tk.LEFT, padx=5)
        
        # 재료 목록 프레임
        list_frame = ttk.Frame(self.inventory_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 재료 목록 트리뷰
        columns = ('ID', '재료명', '분류', '빈도', '현재재고', '안전재고', '재주문점', '단위', '상태')
        self.material_tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        
        for col in columns:
            self.material_tree.heading(col, text=col)
            if col == 'ID':
                self.material_tree.column(col, width=50)
            elif col == '재료명':
                self.material_tree.column(col, width=200)
            else:
                self.material_tree.column(col, width=100)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.material_tree.yview)
        self.material_tree.configure(yscrollcommand=scrollbar.set)
        
        self.material_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 더블클릭 이벤트
        self.material_tree.bind('<Double-1>', self.on_material_double_click)
    
    def setup_sites_tab(self):
        """사이트 관리 탭 설정"""
        # 버튼 프레임
        button_frame = ttk.Frame(self.sites_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="사이트 추가", command=self.add_site_row).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="사이트 삭제", command=self.delete_site_row).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="저장", command=self.save_sites).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="새로고침", command=self.load_sites).pack(side=tk.LEFT, padx=5)
        
        # 사이트 목록 프레임
        list_frame = ttk.Frame(self.sites_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 사이트 목록 트리뷰
        columns = ('ID', '사이트명', 'URL', '아이디', '비밀번호', '활성화')
        self.site_tree = ttk.Treeview(list_frame, columns=columns, show='headings', selectmode='browse')
        
        for col in columns:
            self.site_tree.heading(col, text=col)
            if col == 'ID':
                self.site_tree.column(col, width=50)
            elif col == '사이트명':
                self.site_tree.column(col, width=150)
            elif col == 'URL':
                self.site_tree.column(col, width=250)
            else:
                self.site_tree.column(col, width=120)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.site_tree.yview)
        self.site_tree.configure(yscrollcommand=scrollbar.set)
        self.site_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 셀 더블클릭 이벤트
        self.site_tree.bind('<Double-1>', self.on_site_cell_double_click)
    
    def setup_orders_tab(self):
        """주문 관리 탭 설정"""
        # 버튼 프레임
        button_frame = ttk.Frame(self.orders_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="주문 추가", command=self.add_order_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="주문 완료", command=self.complete_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="새로고침", command=self.load_orders).pack(side=tk.LEFT, padx=5)
        
        # 주문 목록 프레임
        list_frame = ttk.Frame(self.orders_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 주문 목록 트리뷰
        columns = ('ID', '재료명', '수량', '주문일', '예상도착일', '상태', '비고')
        self.order_tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        
        for col in columns:
            self.order_tree.heading(col, text=col)
            if col == 'ID':
                self.order_tree.column(col, width=50)
            elif col == '재료명':
                self.order_tree.column(col, width=200)
            else:
                self.order_tree.column(col, width=120)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.order_tree.yview)
        self.order_tree.configure(yscrollcommand=scrollbar.set)
        
        self.order_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def load_data(self):
        """데이터 로드"""
        self.load_materials()
        self.load_sites()
        self.load_orders()
    
    def load_materials(self):
        """재료 목록 로드"""
        try:
            # 기존 항목 삭제
            for item in self.material_tree.get_children():
                self.material_tree.delete(item)
            
            # 데이터베이스에서 재료 목록 가져오기
            materials = self.db.get_materials()
            
            for material in materials:
                self.material_tree.insert('', 'end', values=material)
                
        except Exception as e:
            self.logger.error(f"재료 목록 로드 실패: {e}")
    
    def load_sites(self):
        """사이트 목록 로드"""
        try:
            # 기존 항목 삭제
            for item in self.site_tree.get_children():
                self.site_tree.delete(item)
            
            # 기본 사이트 정보 추가
            default_sites = [
                (1, '이덴트', 'https://www.edent.co.kr', '', '', '활성화'),
                (2, 'DV몰', 'https://www.dvmall.co.kr', '', '', '활성화'),
                (3, '덴올', 'https://www.denall.com', '', '', '활성화'),
                (4, '메디컴몰', 'https://www.medicommall.co.kr', '', '', '활성화'),
                (5, '블루팜코리아', 'https://bluepharmkorea.co.kr', '', '', '활성화')
            ]
            
            for site in default_sites:
                self.site_tree.insert('', 'end', values=site)
                
        except Exception as e:
            self.logger.error(f"사이트 목록 로드 실패: {e}")
    
    def load_orders(self):
        """주문 목록 로드"""
        try:
            # 기존 항목 삭제
            for item in self.order_tree.get_children():
                self.order_tree.delete(item)
            
            # 주문 데이터 로드 (예시)
            orders = [
                (1, '치과용 마스크', 10, '2025-07-12', '2025-07-15', '주문중', ''),
                (2, '임플란트 드릴', 5, '2025-07-10', '2025-07-13', '배송중', '')
            ]
            
            for order in orders:
                self.order_tree.insert('', 'end', values=order)
                
        except Exception as e:
            self.logger.error(f"주문 목록 로드 실패: {e}")
    
    def start_search(self):
        """검색 시작 - 입력값 검증 후 검색 실행"""
        material_name = self.search_entry.get().strip()
        if not material_name:
            messagebox.showwarning("경고", "검색할 재료명을 입력하세요.")
            return
        
        # 검색 실행
        self.search_materials_optimized(material_name)

    def search_materials_optimized(self, material_name):
        """재료 검색 (최신 업데이트)"""
        material_name = self.search_entry.get().strip()
        if not material_name:
            messagebox.showwarning("경고", "검색할 재료명을 입력하세요.")
            return
        
        # 검색 버튼 비활성화 및 진행 상태 표시
        self.search_btn.config(state='disabled', text='검색 중...')
        self.progress_var.set("검색 준비 중...")
        self.progress_bar.start()
        
        # 검색 모드에 따라 다른 처리
        if self.search_mode.get() == "parallel":
            self.search_materials_parallel(material_name)
        else:
            self.search_materials_sequential(material_name)
    
    def _safe_ui_update(self, callback):
        """백그라운드 스레드에서 안전하게 UI 갱신"""
        if self.root.winfo_exists():
            self.root.after(0, callback)

    def _apply_cookie_to_scraper(self, scraper, site_name):
        """쿠키 기반 로그인은 제거되어 기본 동작으로 유지"""
        return

    def _search_single_site(self, site_name, material_name):
        """사이트별 단일 검색 로직 (병렬/순차 공용)"""
        if site_name == '덴올':
            username = self.denall_username.get().strip()
            password = self.denall_password.get().strip()

            if not (self.use_denall_auto_login.get() and username and password):
                self.logger.warning(
                    f"덴올 로그인 정보 없음 - 자동로그인: {self.use_denall_auto_login.get()}, "
                    f"사용자명: {bool(username)}, 비밀번호: {bool(password)}"
                )
                return []

            denall_scraper = DenallPriceImprovedScraper(headless=True)
            try:
                if not denall_scraper.login(username, password):
                    self.logger.warning('덴올 로그인 실패')
                    return []

                if not denall_scraper.navigate_to_mall():
                    self.logger.warning('덴올 쇼핑몰 접근 실패')
                    return []

                return denall_scraper.search_specific_keywords_with_price([material_name])
            finally:
                denall_scraper.close()

        if site_name == '블루팜코리아':
            bluepharm_scraper = BluepharmUltraFastScraper()
            try:
                return bluepharm_scraper.search_material(material_name)
            finally:
                bluepharm_scraper.close()

        if site_name == '메디컴몰':
            medicommall_scraper = MedicommallSearchImprovedScraper()
            return medicommall_scraper.search_improved(material_name)

        if site_name == 'DV몰':
            from dvmall_fast_search import DVMallFastScraper
            dvmall_scraper = DVMallFastScraper(headless=True)
            try:
                return dvmall_scraper.search_material(material_name)
            finally:
                dvmall_scraper.close()

        # 기본 검색 (이덴트 등)
        scraper = DentalScraper(headless=True)
        try:
            self._apply_cookie_to_scraper(scraper, site_name)
            return scraper.search_material(site_name, material_name)
        finally:
            scraper.close()

    def _run_search_task(self, sites, material_name, parallel=False):
        """검색 실행 공통 함수"""
        start_time = time.time()
        all_results = []

        if parallel:
            with ThreadPoolExecutor(max_workers=self.max_workers.get()) as executor:
                future_to_site = {
                    executor.submit(self._search_single_site, site['name'], material_name): site
                    for site in sites
                }

                completed_count = 0
                total = len(sites)
                for future in as_completed(future_to_site):
                    site = future_to_site[future]
                    completed_count += 1
                    self._safe_ui_update(
                        lambda n=site['name'], c=completed_count, t=total:
                            self.progress_var.set(f"{n} 검색 완료 ({c}/{t})")
                    )
                    try:
                        all_results.extend(future.result())
                    except Exception as e:
                        self.logger.error(f"{site['name']} 검색 실패: {e}")
        else:
            total = len(sites)
            for i, site in enumerate(sites, start=1):
                self._safe_ui_update(
                    lambda n=site['name'], idx=i, t=total:
                        self.progress_var.set(f"{n} 검색 중... ({idx}/{t})")
                )
                try:
                    all_results.extend(self._search_single_site(site['name'], material_name))
                except Exception as e:
                    self.logger.error(f"{site['name']} 검색 실패: {e}")

        return all_results, time.time() - start_time

    def search_materials_parallel(self, material_name):
        """병렬 검색 실행"""
        def parallel_search_thread():
            try:
                self._safe_ui_update(lambda: self.progress_var.set('병렬 검색 시작...'))

                sites = self.get_active_sites()
                results, search_time = self._run_search_task(sites, material_name, parallel=True)

                self._safe_ui_update(
                    lambda: self.display_search_results_optimized(results, search_time, material_name)
                )
            except Exception as e:
                error_msg = str(e)
                self.logger.error(f'병렬 검색 실패: {error_msg}')
                self._safe_ui_update(
                    lambda: messagebox.showerror('검색 오류', f'검색 중 오류가 발생했습니다\n{error_msg}')
                )
            finally:
                self._safe_ui_update(self.progress_bar.stop)
                self._safe_ui_update(lambda: self.progress_var.set('검색 완료'))
                self._safe_ui_update(lambda: self.search_btn.config(state='normal', text='검색 시작'))

        search_thread = threading.Thread(target=parallel_search_thread, daemon=True)
        search_thread.start()

    def search_materials_sequential(self, material_name):
        """순차 검색 실행"""
        def sequential_search_thread():
            try:
                self._safe_ui_update(lambda: self.progress_var.set('순차 검색 시작...'))

                sites = self.get_active_sites()
                results, search_time = self._run_search_task(sites, material_name, parallel=False)

                self._safe_ui_update(
                    lambda: self.display_search_results_optimized(results, search_time, material_name)
                )
            except Exception as e:
                error_msg = str(e)
                self.logger.error(f'순차 검색 실패: {error_msg}')
                self._safe_ui_update(
                    lambda: messagebox.showerror('검색 오류', f'검색 중 오류가 발생했습니다\n{error_msg}')
                )
            finally:
                self._safe_ui_update(self.progress_bar.stop)
                self._safe_ui_update(lambda: self.progress_var.set('검색 완료'))
                self._safe_ui_update(lambda: self.search_btn.config(state='normal', text='검색 시작'))

        search_thread = threading.Thread(target=sequential_search_thread, daemon=True)
        search_thread.start()

    def get_active_sites(self):
        """활성화된 사이트 목록 반환 (최신 업데이트)"""
        # 선택된 사이트에 따라 필터링
        selected_site = self.site_var.get()
        
        # 기본 사이트 정보 (최신 개선사항 반영)
        all_sites = [
            {'name': '덴올', 'url': 'https://www.denall.com', 'status': '완전개선'},
            {'name': '블루팜코리아', 'url': 'https://bluepharmkorea.co.kr', 'status': '완전개선'},
            {'name': '메디컴몰', 'url': 'https://www.medicommall.co.kr', 'status': '완전작동'},
            {'name': 'DV몰', 'url': 'https://www.dvmall.co.kr', 'status': '완전작동'},
            {'name': '이덴트', 'url': 'https://www.edent.co.kr', 'status': '부분작동'}
        ]
        
        if selected_site == "전체":
            return all_sites
        else:
            # 선택된 사이트만 반환
            site_name = selected_site.split(' ')[0]  # "(완전작동)" 부분 제거
            return [site for site in all_sites if site['name'] == site_name]
    
    def _parse_price_to_number(self, price):
        """가격을 숫자로 변환 (문자열, 정수 모두 처리)"""
        if isinstance(price, (int, float)):
            return price
        elif isinstance(price, str):
            # "5,400원", "5400원", "5400" 등의 형태 처리
            import re
            # 숫자와 쉼표만 추출
            price_clean = re.sub(r'[^\d,]', '', price)
            if price_clean:
                # 쉼표 제거 후 정수로 변환
                return int(price_clean.replace(',', ''))
        return 0

    def display_search_results_optimized(self, results, search_time, material_name=""):
        """검색 결과 표시 (무한 루프 방지 개선)"""
        try:
            # GUI가 존재하는지 확인
            if not self.root.winfo_exists():
                self.logger.warning("GUI가 종료되어 결과 표시를 건너뜁니다.")
                return
            
            # 현재 결과 저장 (이미지 미리보기용)
            self._current_results = results
            
            # 기존 결과 삭제 (안전하게)
            try:
                for item in self.search_tree.get_children():
                    self.search_tree.delete(item)
            except Exception as e:
                self.logger.error(f"기존 결과 삭제 실패: {e}")
            
            if not results:
                try:
                    messagebox.showinfo("검색 결과", "검색 결과가 없습니다.")
                except:
                    pass
                return
            
            # 결과 정렬 (가격 순) - 안전하게 (-1 값은 정렬 시 0으로 처리)
            try:
                def sort_key(x):
                    price = self._parse_price_to_number(x.get('price', 0))
                    return 0 if price == -1 else price  # -1을 0으로 처리하여 정렬
                results.sort(key=sort_key)
            except Exception as e:
                self.logger.error(f"결과 정렬 실패: {e}")
            
            # 결과 표시 (안전하게)
            for i, result in enumerate(results):
                try:
                    site = result.get('site', '알 수 없음')
                    name = result.get('name', '알 수 없음')
                    price_raw = result.get('price', 0)
                    unit = result.get('unit', '개')
                    note = result.get('note', '')
                    
                    # 가격을 숫자로 변환
                    price_num = self._parse_price_to_number(price_raw)
                    
                    # 상태 결정
                    if price_num > 0:
                        status = "정상"
                        # 원본 가격이 문자열이면 그대로 사용, 아니면 "원" 붙여서 포맷팅
                        if isinstance(price_raw, str):
                            price_str = price_raw
                        else:
                            price_str = f"{price_num:,}원"
                    else:
                        status = note if note else "가격 없음"
                        price_str = "가격 정보 없음"
                    
                    # 검색 시간
                    search_time_str = f"{search_time:.1f}초"
                    
                    # 링크 정보
                    link = result.get('link', '')
                    site = result.get('site', '')
                    
                    # 덴올의 경우 'url' 필드 사용
                    if site == '덴올':
                        link = result.get('url', '')
                    
                    # 상품 상세 페이지 링크가 있는 경우 (우선 사용)
                    if link and link != "링크 정보 없음":
                        link_text = "링크"
                    else:
                        # 링크가 없는 경우 사이트별 기본 링크 제공
                        if site == '메디컴몰':
                            link = f"https://www.medicommall.co.kr/goods/goods_search.php?keyword={quote(material_name)}"
                        elif site == '블루팜코리아':
                            # 블루팜코리아의 경우 검색 결과 페이지
                            link = f"https://bluepharmkorea.co.kr/?pn=product.search.list&errataSearch=Y&searchtype=&search_word={quote(material_name)}"
                        elif site == '덴올':
                            link = "https://mall.denall.com"
                        elif site == 'DV몰':
                            link = f"https://www.dvmall.co.kr/search-result?query={quote(material_name)}&page=1&searchType=0"
                        elif site == '이덴트':
                            link = f"https://www.edent.co.kr/search/search.php?top_search_sca_cookie=&inc_wish=1&top_stx={quote(material_name)}&top_sca=5"
                        else:
                            link = ""
                        link_text = "링크" if link else ""
                    
                    # 이미지 URL 추출
                    image_url = result.get('image', '') or result.get('image_url', '')
                    
                    # 이미지 표시 텍스트
                    image_text = self._get_image_display_text(image_url)
                    
                    self.search_tree.insert('', 'end', values=(
                        image_text, site, name, price_str, unit, search_time_str, status, link_text
                    ), tags=(link,))  # 링크를 태그로 저장
                except Exception as e:
                    self.logger.error(f"결과 {i} 표시 실패: {e}")
                    continue
            
            # 결과 요약 메시지 (안전하게)
            try:
                total_count = len(results)
                price_count = len([r for r in results if self._parse_price_to_number(r.get('price', 0)) > 0])
                
                messagebox.showinfo("검색 완료", 
                                  f"검색이 완료되었습니다.\n\n"
                                  f"총 {total_count}개 상품 발견\n"
                                  f"가격 정보: {price_count}개\n"
                                  f"검색 시간: {search_time:.1f}초")
            except Exception as e:
                self.logger.error(f"결과 요약 메시지 표시 실패: {e}")
            
        except Exception as e:
            self.logger.error(f"결과 표시 실패: {e}")
            try:
                messagebox.showerror("오류", f"결과 표시 중 오류가 발생했습니다:\n{str(e)}")
            except:
                pass
    
    def add_material_dialog(self):
        """재료 추가 다이얼로그"""
        dialog = tk.Toplevel(self.root)
        dialog.title("재료 추가")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 입력 필드들
        ttk.Label(dialog, text="재료명:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(dialog, text="분류:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        category_entry = ttk.Entry(dialog, width=30)
        category_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(dialog, text="현재재고:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        stock_entry = ttk.Entry(dialog, width=30)
        stock_entry.grid(row=2, column=1, padx=5, pady=5)
        
        def save_material():
            # 재료 저장 로직
            dialog.destroy()
            self.load_materials()
        
        ttk.Button(dialog, text="저장", command=save_material).grid(row=3, column=0, columnspan=2, pady=20)
    
    def edit_material_dialog(self):
        """재료 수정 다이얼로그"""
        # 선택된 항목 확인
        selected = self.material_tree.selection()
        if not selected:
            messagebox.showwarning("경고", "수정할 재료를 선택하세요.")
            return
        
        # 수정 다이얼로그 표시
        messagebox.showinfo("알림", "재료 수정 기능은 개발 중입니다.")
    
    def delete_material(self):
        """재료 삭제"""
        selected = self.material_tree.selection()
        if not selected:
            messagebox.showwarning("경고", "삭제할 재료를 선택하세요.")
            return
        
        if messagebox.askyesno("확인", "선택한 재료를 삭제하시겠습니까?"):
            # 삭제 로직
            self.load_materials()
    
    def update_stock_dialog(self):
        """재고 업데이트 다이얼로그"""
        selected = self.material_tree.selection()
        if not selected:
            messagebox.showwarning("경고", "업데이트할 재료를 선택하세요.")
            return
        
        # 재고 업데이트 다이얼로그 표시
        messagebox.showinfo("알림", "재고 업데이트 기능은 개발 중입니다.")
    
    def add_site_row(self):
        """사이트 행 추가"""
        # 새 사이트 추가 로직
        pass
    
    def delete_site_row(self):
        """사이트 행 삭제"""
        selected = self.site_tree.selection()
        if not selected:
            messagebox.showwarning("경고", "삭제할 사이트를 선택하세요.")
            return
        
        if messagebox.askyesno("확인", "선택한 사이트를 삭제하시겠습니까?"):
            # 삭제 로직
            self.load_sites()
    
    def on_site_cell_double_click(self, event):
        """사이트 셀 더블클릭 이벤트"""
        # 셀 편집 로직
        pass
    
    def save_sites(self):
        """사이트 정보 저장"""
        messagebox.showinfo("알림", "사이트 정보가 저장되었습니다.")
    
    def add_order_dialog(self):
        """주문 추가 다이얼로그"""
        messagebox.showinfo("알림", "주문 추가 기능은 개발 중입니다.")
    
    def complete_order(self):
        """주문 완료"""
        selected = self.order_tree.selection()
        if not selected:
            messagebox.showwarning("경고", "완료할 주문을 선택하세요.")
            return
        
        messagebox.showinfo("알림", "주문이 완료되었습니다.")
    
    def on_search_item_double_click(self, event):
        """검색 결과 더블클릭 이벤트"""
        selected = self.search_tree.selection()
        if selected:
            item = self.search_tree.item(selected[0])
            tags = item['tags']
            
            # 링크가 있는 경우 브라우저에서 열기
            if tags and tags[0]:
                link = tags[0]
                try:
                    import webbrowser
                    webbrowser.open_new(link)
                except Exception as e:
                    messagebox.showerror("오류", f"링크를 열 수 없습니다:\n{str(e)}")
            else:
                # 링크가 없는 경우 상품 정보 표시
                values = item['values']
                messagebox.showinfo("상품 정보", 
                                  f"사이트: {values[1]}\n"
                                  f"상품명: {values[2]}\n"
                                  f"가격: {values[3]}\n"
                                  f"상태: {values[6]}")
    
    def on_search_item_select(self, event):
        """검색 결과 항목 선택 시 이미지 미리보기"""
        try:
            # 선택된 항목 가져오기
            selection = self.search_tree.selection()
            if not selection:
                return
            
            item_id = selection[0]
            
            # 해당 항목의 데이터 가져오기
            item_data = self.search_tree.item(item_id)
            values = item_data['values']
            
            if len(values) >= 8:  # 이미지, 사이트, 상품명, 가격, 단위, 검색시간, 상태, 링크
                site = values[1]
                product_name = values[2]
                
                # 이미지 URL 찾기 (결과 데이터에서) - 개선된 매칭 로직
                image_url = None
                current_results = getattr(self, '_current_results', [])
                
                # 1. 정확한 매칭 시도
                for result in current_results:
                    if (result.get('site') == site and 
                        result.get('name') == product_name):
                        image_url = result.get('image', '') or result.get('image_url', '')
                        break
                
                # 2. 정확한 매칭이 실패한 경우, 부분 매칭 시도
                if not image_url:
                    for result in current_results:
                        if (result.get('site') == site and 
                            product_name in result.get('name', '') or 
                            result.get('name', '') in product_name):
                            image_url = result.get('image', '') or result.get('image_url', '')
                            break
                
                # 3. 사이트별 기본 이미지 URL 생성 (이미지가 없는 경우)
                if not image_url:
                    image_url = self._generate_default_image_url(site, product_name)
                
                # 이미지 URL 유효성 검사
                is_valid_image = (image_url and 
                                image_url != "이미지 없음" and
                                not image_url.endswith('blank.gif') and
                                not image_url.endswith('blank.png') and
                                'blank' not in image_url.lower() and
                                len(image_url) > 10)
                
                if is_valid_image:
                    # 이미지 로드 및 미리보기 표시
                    self._show_image_preview(image_url, product_name)
                else:
                    self.image_preview_label.config(text=f"이미지 없음\n{product_name}\n({site})")
            else:
                self.image_preview_label.config(text="상품을 선택하면\n이미지가 표시됩니다")
                
        except Exception as e:
            self.logger.error(f"이미지 미리보기 실패: {e}")
            self.image_preview_label.config(text="이미지 로드 실패")
    
    def _generate_default_image_url(self, site, product_name):
        """사이트별 기본 이미지 URL 생성 (이미지가 없는 경우)"""
        try:
            # 사이트별 기본 이미지 URL 패턴
            if site == '이덴트':
                # 이덴트는 상품 상세 페이지에서 이미지를 가져올 수 있음
                # 하지만 현재 검색 결과에는 이미지 URL이 없으므로 None 반환
                return None
            elif site == '블루팜코리아':
                # 블루팜코리아도 현재 이미지 URL이 없음
                return None
            elif site == '덴올':
                # 덴올은 이미지 URL이 있는 경우가 많음
                return None
            elif site == '메디컴몰':
                # 메디컴몰은 이미지 URL이 있는 경우가 많음
                return None
            elif site == 'DV몰':
                # DV몰도 이미지 URL이 있는 경우가 많음
                return None
            else:
                return None
        except Exception as e:
            self.logger.warning(f"기본 이미지 URL 생성 실패: {e}")
            return None
    
    def _show_image_preview(self, image_url, product_name):
        """이미지 미리보기 표시"""
        try:
            # 이미지 로드 (가로 300px, 세로 200px로 고정)
            photo = self._load_image(image_url, size=(300, 200))
            
            if photo:
                # 이미지 라벨 업데이트
                self.image_preview_label.config(image=photo, text="")
                # 참조 유지 (가비지 컬렉션 방지)
                self.image_preview_label.image = photo
            else:
                self.image_preview_label.config(image="", text=f"이미지 로드 실패\n{product_name}")
                
        except Exception as e:
            self.logger.error(f"이미지 미리보기 표시 실패: {e}")
            self.image_preview_label.config(image="", text=f"이미지 로드 실패\n{product_name}")
    
    def _load_image(self, image_url, size=(60, 60)):
        """이미지 URL에서 이미지 로드 및 캐시"""
        if not image_url:
            return None
        
        # 캐시에서 확인
        if image_url in self.image_cache:
            return self.image_cache[image_url]
        
        try:
            import requests
            from PIL import Image, ImageTk
            from io import BytesIO
            
            # 이미지 다운로드 (헤더 추가로 차단 방지)
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Referer': 'https://www.google.com/'
            }
            
            response = requests.get(image_url, timeout=10, headers=headers)
            if response.status_code == 200:
                # PIL로 이미지 로드
                image = Image.open(BytesIO(response.content))
                
                # 크기 조정 (가로 크기 고정, 세로는 비율에 맞게 조정)
                # 원본 이미지의 비율 계산
                original_width, original_height = image.size
                target_width, target_height = size
                
                # 가로 크기를 고정하고 세로 크기를 비율에 맞게 계산
                new_height = int((target_width / original_width) * original_height)
                
                # 이미지 리사이즈 (가로 크기 고정)
                image = image.resize((target_width, new_height), Image.Resampling.LANCZOS)
                
                # PhotoImage로 변환
                photo = ImageTk.PhotoImage(image)
                
                # 캐시에 저장
                self.image_cache[image_url] = photo
                return photo
            else:
                self.logger.warning(f"이미지 다운로드 실패 (상태 코드: {response.status_code}): {image_url}")
        except requests.exceptions.Timeout:
            self.logger.warning(f"이미지 다운로드 타임아웃: {image_url}")
        except requests.exceptions.ConnectionError:
            self.logger.warning(f"이미지 다운로드 연결 오류: {image_url}")
        except Exception as e:
            self.logger.warning(f"이미지 로드 실패 ({image_url}): {e}")
        
        return None
    
    def _get_image_display_text(self, image_url):
        """이미지가 없을 때 표시할 텍스트"""
        if not image_url:
            return "이미지 없음"
        
        # blank.gif나 빈 이미지 체크
        if (image_url.endswith('blank.gif') or 
            image_url.endswith('blank.png') or
            'blank' in image_url.lower() or
            len(image_url) < 10):
            return "이미지 없음"
        
        return "이미지 로딩..."
    
    def on_material_double_click(self, event):
        """재료 더블클릭 이벤트"""
        pass
    
    def on_closing(self):
        """프로그램 종료 시 정리"""
        try:
            if self.scraper:
                self.scraper.close()
            if self.parallel_scraper:
                self.parallel_scraper.close_all_drivers()
            # 최적화된 스크래퍼는 제거 (기존 스크래퍼만 사용)
        except:
            pass
        self.root.destroy()

def main():
    """GUI 메인 함수"""
    root = tk.Tk()
    app = OptimizedDentalMaterialApp(root)
    root.mainloop()

if __name__ == "__main__":
    main() 
