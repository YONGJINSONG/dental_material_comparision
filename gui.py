import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
from database import DentalDatabase
from scraper import DentalScraper
import pandas as pd
from datetime import datetime
import time
import logging

class DentalMaterialApp:
    def __init__(self, root):
        self.root = root
        self.root.title("치과재료 가격비교 및 재고관리 시스템")
        self.root.geometry("1200x800")
        
        # 로거 설정 (WebDriver 초기화 로그 줄이기)
        logging.basicConfig(level=logging.WARNING, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # 데이터베이스 초기화
        self.db = DentalDatabase()
        self.scraper = None
        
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
        search_frame = ttk.Frame(self.notebook)
        self.notebook.add(search_frame, text="재료 검색")
        
        # 검색 입력 프레임
        input_frame = ttk.Frame(search_frame)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(input_frame, text="검색할 재료명:").pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(input_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=(10, 5))
        
        # 사이트 선택
        ttk.Label(input_frame, text="사이트:").pack(side=tk.LEFT, padx=(20, 5))
        self.site_var = tk.StringVar(value="전체")
        site_combo = ttk.Combobox(input_frame, textvariable=self.site_var, width=15)
        site_combo['values'] = ['전체', '이덴트', 'DV몰', '덴올', '메디컴몰', '블루팜코리아']
        site_combo.pack(side=tk.LEFT, padx=(5, 10))
        
        # 검색 옵션 프레임
        options_frame = ttk.Frame(search_frame)
        options_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 수동 로그인 옵션
        self.manual_login_var = tk.BooleanVar(value=False)
        manual_login_check = ttk.Checkbutton(options_frame, text="수동 로그인 사용", 
                                           variable=self.manual_login_var)
        manual_login_check.pack(side=tk.LEFT)
        
        # 검색 버튼
        search_btn = ttk.Button(options_frame, text="검색", command=self.search_materials)
        search_btn.pack(side=tk.RIGHT)
        
        # 검색 결과 프레임
        result_frame = ttk.Frame(search_frame)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 검색 결과 트리뷰
        columns = ('사이트', '상품명', '가격', '단위')
        self.search_tree = ttk.Treeview(result_frame, columns=columns, show='headings')
        
        for col in columns:
            self.search_tree.heading(col, text=col)
            if col == '사이트':
                self.search_tree.column(col, width=100)
            elif col == '상품명':
                self.search_tree.column(col, width=300)
            elif col == '가격':
                self.search_tree.column(col, width=100)
            else:
                self.search_tree.column(col, width=80)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.search_tree.yview)
        self.search_tree.configure(yscrollcommand=scrollbar.set)
        
        self.search_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 더블클릭 이벤트
        self.search_tree.bind('<Double-1>', self.on_search_item_double_click)
    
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
        """사이트 관리 탭 설정 (표 스타일, 셀 직접 수정, 추가/삭제/저장)"""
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
        
        # 셀 더블클릭 이벤트(수정)
        self.site_tree.bind('<Double-1>', self.on_site_cell_double_click)
        
        # 편집용 Entry 위젯
        self.site_edit_entry = None
        self.site_edit_col = None
        self.site_edit_row = None
    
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
        columns = ('ID', '재료명', '사이트', '수량', '주문일', '상태')
        self.order_tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        
        for col in columns:
            self.order_tree.heading(col, text=col)
            if col == 'ID':
                self.order_tree.column(col, width=50)
            elif col == '재료명':
                self.order_tree.column(col, width=200)
            elif col == '주문일':
                self.order_tree.column(col, width=150)
            else:
                self.order_tree.column(col, width=100)
        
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
        # 기존 항목 삭제
        for item in self.material_tree.get_children():
            self.material_tree.delete(item)
        
        # 데이터베이스에서 재료 목록 가져오기
        materials = self.db.get_materials()
        
        for _, material in materials.iterrows():
            # 재고 상태 확인
            if material['current_stock'] <= material['reorder_point']:
                status = "재주문 필요"
            elif material['current_stock'] <= material['safety_stock']:
                status = "주의"
            else:
                status = "정상"
            
            self.material_tree.insert('', 'end', values=(
                material['id'],
                material['name'],
                material['category'],
                material['frequency'],
                material['current_stock'],
                material['safety_stock'],
                material['reorder_point'],
                material['unit'],
                status
            ))
    
    def load_sites(self):
        """사이트 목록 로드 (표 스타일)"""
        for item in self.site_tree.get_children():
            self.site_tree.delete(item)
        sites = self.db.get_sites()
        for _, site in sites.iterrows():
            self.site_tree.insert('', 'end', values=(
                site['id'],
                site['name'],
                site['url'],
                site['username'] if site['username'] else '',
                site['password'] if site['password'] else '',
                '활성' if site['is_active'] else '비활성'
            ))
    
    def load_orders(self):
        """주문 목록 로드"""
        # 기존 항목 삭제
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        
        # 데이터베이스에서 주문 목록 가져오기
        orders = self.db.get_orders()
        
        for _, order in orders.iterrows():
            status = "완료" if order['is_ordered'] else "대기"
            self.order_tree.insert('', 'end', values=(
                order['id'],
                order['material_name'],
                order['site_name'],
                order['quantity'],
                order['order_date'],
                status
            ))
    
    def search_materials(self):
        """재료 검색 (병렬)"""
        import threading
        import queue
        import json
        material_name = self.search_entry.get().strip()
        if not material_name:
            messagebox.showwarning("경고", "검색할 재료명을 입력하세요.")
            return
        
        # 검색 결과 초기화
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)
        
        sites = self.db.get_sites()
        all_results = []
        result_queue = queue.Queue()
        threads = []
        selected_site = self.site_var.get()
        use_manual_login = self.manual_login_var.get()
        
        # 쿠키 설정 로드
        cookies = {}
        try:
            with open('cookie_settings.json', 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                print("쿠키 설정 로드 완료")
        except Exception as e:
            print(f"쿠키 설정 로드 실패: {e}")
        
        def site_search(site):
            scraper = None
            try:
                scraper = DentalScraper(headless=False)
                print(f"[{site['name']}] 검색 시작")
                
                # 사이트별 쿠키 적용
                if site['name'] == '덴올' and 'denall' in cookies:
                    print(f"[{site['name']}] 덴올 쿠키 적용 시도")
                    if scraper.set_denall_cookie(cookies['denall'].get('access_token', '')):
                        print(f"[{site['name']}] 덴올 쿠키 적용 성공")
                    else:
                        print(f"[{site['name']}] 덴올 쿠키 적용 실패")
                
                elif site['name'] == '블루팜코리아' and 'bluepharm' in cookies:
                    print(f"[{site['name']}] 블루팜코리아 쿠키 적용 시도")
                    if scraper.set_bluepharm_cookie(cookies['bluepharm']):
                        print(f"[{site['name']}] 블루팜코리아 쿠키 적용 성공")
                    else:
                        print(f"[{site['name']}] 블루팜코리아 쿠키 적용 실패")
                
                elif site['name'] == '메디컴몰' and 'medicommall' in cookies:
                    print(f"[{site['name']}] 메디컴몰 쿠키 적용 시도")
                    if scraper.set_medicommall_cookie(cookies['medicommall'].get('gd5sessid', '')):
                        print(f"[{site['name']}] 메디컴몰 쿠키 적용 성공")
                    else:
                        print(f"[{site['name']}] 메디컴몰 쿠키 적용 실패")
                
                # 사이트 접속
                scraper.driver.get(site['url'])
                time.sleep(3)
                
                # 수동 로그인 옵션이 활성화된 경우
                if use_manual_login:
                    scraper.wait_for_manual_login(timeout=30)
                    # 로그인 상태 확인
                    if not scraper.check_login_status():
                        print(f"[{site['name']}] 로그인되지 않음 - 수동 로그인 필요")
                        return
                else:
                    # 자동 로그인 시도 (쿠키 로그인이 실패한 경우에만)
                    if site['username'] and site['password']:
                        # 쿠키 로그인 상태 확인
                        is_logged_in = False
                        if site['name'] == '덴올':
                            is_logged_in = scraper._check_denall_login_status()
                        elif site['name'] == '블루팜코리아':
                            is_logged_in = scraper._check_bluepharm_login_status()
                        elif site['name'] == '메디컴몰':
                            is_logged_in = scraper._check_medicommall_login_status()
                        
                        if not is_logged_in:
                            print(f"[{site['name']}] 쿠키 로그인 실패, 자동 로그인 시도")
                            login_success = scraper.login_to_site(site['name'], site['url'], site['username'], site['password'])
                            if not login_success:
                                print(f"[{site['name']}] 자동 로그인 실패, 비로그인 상태로 검색 진행")
                        else:
                            print(f"[{site['name']}] 쿠키 로그인 상태 확인됨")
                
                # 검색 실행
                results = scraper.search_material(site['name'], material_name)
                for r in results:
                    result_queue.put(r)
                    
                print(f"[{site['name']}] 검색 완료: {len(results)}개 결과")
                
            except Exception as e:
                print(f"[{site['name']}] 검색 오류: {e}")
            finally:
                if scraper:
                    try:
                        scraper.close()
                    except:
                        pass
        
        # 활성화된 사이트만 검색
        active_sites = []
        for _, site in sites.iterrows():
            if not site['is_active']:
                continue
            if selected_site != '전체' and site['name'] != selected_site:
                continue
            active_sites.append(site)
        
        if not active_sites:
            messagebox.showwarning("경고", "검색할 활성화된 사이트가 없습니다.")
            return
        
        # WebDriver 초기화 로그 줄이기 위해 순차 처리로 변경
        print("사이트를 순차적으로 처리합니다 (WebDriver 초기화 최적화).")
        for site in active_sites:
            site_search(site)
        
        # 결과 수집
        while not result_queue.empty():
            all_results.append(result_queue.get())
        
        # 결과 표시
        self.root.after(0, lambda: self.display_search_results(all_results))
    
    def display_search_results(self, results):
        """검색 결과 표시"""
        print(f"검색 결과 표시 시작: {len(results)}개 결과")
        
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)
        
        if not results:
            print("검색 결과가 없습니다.")
            messagebox.showinfo("검색 결과", "검색 결과가 없습니다.\n\n가능한 원인:\n1. 검색어가 정확하지 않음\n2. 사이트에서 해당 상품을 찾을 수 없음\n3. 사이트 구조 변경으로 인한 검색 실패\n4. 인터넷 연결 문제")
            return
        
        for result in results:
            print(f"결과 추가: {result}")
            self.search_tree.insert('', 'end', values=(
                result['site'],
                result['name'],
                f"{result['price']:,}원",
                '개'
            ))
        
        print(f"검색 결과 표시 완료: {len(results)}개 결과")
    

    
    def add_material_dialog(self):
        """재료 추가 다이얼로그"""
        dialog = tk.Toplevel(self.root)
        dialog.title("재료 추가")
        dialog.geometry("400x500")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 입력 필드
        ttk.Label(dialog, text="재료명:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="분류:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        category_entry = ttk.Entry(dialog, width=30)
        category_entry.grid(row=1, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="관리 빈도:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        frequency_var = tk.StringVar(value="중빈도")
        frequency_combo = ttk.Combobox(dialog, textvariable=frequency_var, state="readonly")
        frequency_combo['values'] = ['고빈도', '중빈도', '저빈도']
        frequency_combo.grid(row=2, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="평균 간격(일):").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        interval_entry = ttk.Entry(dialog, width=30)
        interval_entry.insert(0, "30")
        interval_entry.grid(row=3, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="안전재고:").grid(row=4, column=0, sticky=tk.W, padx=10, pady=5)
        safety_entry = ttk.Entry(dialog, width=30)
        safety_entry.insert(0, "10")
        safety_entry.grid(row=4, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="재주문점:").grid(row=5, column=0, sticky=tk.W, padx=10, pady=5)
        reorder_entry = ttk.Entry(dialog, width=30)
        reorder_entry.insert(0, "5")
        reorder_entry.grid(row=5, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="현재재고:").grid(row=6, column=0, sticky=tk.W, padx=10, pady=5)
        current_entry = ttk.Entry(dialog, width=30)
        current_entry.insert(0, "0")
        current_entry.grid(row=6, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="단위:").grid(row=7, column=0, sticky=tk.W, padx=10, pady=5)
        unit_entry = ttk.Entry(dialog, width=30)
        unit_entry.insert(0, "개")
        unit_entry.grid(row=7, column=1, padx=10, pady=5)
        
        # 버튼
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=8, column=0, columnspan=2, pady=20)
        
        def save_material():
            try:
                self.db.add_material(
                    name=name_entry.get().strip(),
                    category=category_entry.get().strip(),
                    frequency=frequency_var.get(),
                    avg_interval=int(interval_entry.get()),
                    safety_stock=int(safety_entry.get()),
                    reorder_point=int(reorder_entry.get()),
                    current_stock=int(current_entry.get()),
                    unit=unit_entry.get().strip()
                )
                self.load_materials()
                dialog.destroy()
                messagebox.showinfo("성공", "재료가 추가되었습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"재료 추가 실패: {e}")
        
        ttk.Button(button_frame, text="저장", command=save_material).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="취소", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def edit_material_dialog(self):
        """재료 수정 다이얼로그"""
        selection = self.material_tree.selection()
        if not selection:
            messagebox.showwarning("경고", "수정할 재료를 선택하세요.")
            return
        
        material_id = self.material_tree.item(selection[0])['values'][0]
        materials = self.db.get_materials()
        material = materials[materials['id'] == material_id].iloc[0]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("재료 수정")
        dialog.geometry("400x500")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 입력 필드 (기존 값으로 초기화)
        ttk.Label(dialog, text="재료명:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.insert(0, material['name'])
        name_entry.grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="분류:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        category_entry = ttk.Entry(dialog, width=30)
        category_entry.insert(0, material['category'])
        category_entry.grid(row=1, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="관리 빈도:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        frequency_var = tk.StringVar(value=material['frequency'])
        frequency_combo = ttk.Combobox(dialog, textvariable=frequency_var, state="readonly")
        frequency_combo['values'] = ['고빈도', '중빈도', '저빈도']
        frequency_combo.grid(row=2, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="평균 간격(일):").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        interval_entry = ttk.Entry(dialog, width=30)
        interval_entry.insert(0, str(material['avg_interval']))
        interval_entry.grid(row=3, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="안전재고:").grid(row=4, column=0, sticky=tk.W, padx=10, pady=5)
        safety_entry = ttk.Entry(dialog, width=30)
        safety_entry.insert(0, str(material['safety_stock']))
        safety_entry.grid(row=4, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="재주문점:").grid(row=5, column=0, sticky=tk.W, padx=10, pady=5)
        reorder_entry = ttk.Entry(dialog, width=30)
        reorder_entry.insert(0, str(material['reorder_point']))
        reorder_entry.grid(row=5, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="현재재고:").grid(row=6, column=0, sticky=tk.W, padx=10, pady=5)
        current_entry = ttk.Entry(dialog, width=30)
        current_entry.insert(0, str(material['current_stock']))
        current_entry.grid(row=6, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="단위:").grid(row=7, column=0, sticky=tk.W, padx=10, pady=5)
        unit_entry = ttk.Entry(dialog, width=30)
        unit_entry.insert(0, material['unit'])
        unit_entry.grid(row=7, column=1, padx=10, pady=5)
        
        # 버튼
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=8, column=0, columnspan=2, pady=20)
        
        def save_material():
            try:
                self.db.update_material(
                    material_id,
                    name=name_entry.get().strip(),
                    category=category_entry.get().strip(),
                    frequency=frequency_var.get(),
                    avg_interval=int(interval_entry.get()),
                    safety_stock=int(safety_entry.get()),
                    reorder_point=int(reorder_entry.get()),
                    current_stock=int(current_entry.get()),
                    unit=unit_entry.get().strip()
                )
                self.load_materials()
                dialog.destroy()
                messagebox.showinfo("성공", "재료가 수정되었습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"재료 수정 실패: {e}")
        
        ttk.Button(button_frame, text="저장", command=save_material).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="취소", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def delete_material(self):
        """재료 삭제"""
        selection = self.material_tree.selection()
        if not selection:
            messagebox.showwarning("경고", "삭제할 재료를 선택하세요.")
            return
        
        material_id = self.material_tree.item(selection[0])['values'][0]
        
        if messagebox.askyesno("확인", "선택한 재료를 삭제하시겠습니까?"):
            try:
                self.db.delete_material(material_id)
                self.load_materials()
                messagebox.showinfo("성공", "재료가 삭제되었습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"재료 삭제 실패: {e}")
    
    def update_stock_dialog(self):
        """재고 업데이트 다이얼로그"""
        selection = self.material_tree.selection()
        if not selection:
            messagebox.showwarning("경고", "업데이트할 재료를 선택하세요.")
            return
        
        material_id = self.material_tree.item(selection[0])['values'][0]
        materials = self.db.get_materials()
        material = materials[materials['id'] == material_id].iloc[0]
        
        new_stock = simpledialog.askinteger("재고 업데이트", 
                                          f"'{material['name']}'의 현재 재고를 입력하세요:",
                                          initialvalue=material['current_stock'])
        
        if new_stock is not None:
            try:
                self.db.update_material(material_id, current_stock=new_stock)
                self.load_materials()
                messagebox.showinfo("성공", "재고가 업데이트되었습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"재고 업데이트 실패: {e}")
    
    def add_site_row(self):
        """새 사이트 행 추가: DB에 저장 후 ID 포함하여 트리뷰에 반영"""
        # 임시로 빈 값으로 추가 후, 저장 시 DB에 반영
        new_id = self.db.add_site('새 사이트', 'https://', '', '')
        self.site_tree.insert('', 'end', values=(new_id, '새 사이트', 'https://', '', '', '활성'))
    
    def delete_site_row(self):
        """선택한 사이트 행 삭제"""
        selection = self.site_tree.selection()
        if not selection:
            messagebox.showwarning("경고", "삭제할 사이트를 선택하세요.")
            return
        self.site_tree.delete(selection[0])
    
    def on_site_cell_double_click(self, event):
        """사이트 트리뷰 셀 더블클릭 시 편집 Entry 표시"""
        region = self.site_tree.identify("region", event.x, event.y)
        if region != "cell":
            return
        row_id = self.site_tree.identify_row(event.y)
        col = self.site_tree.identify_column(event.x)
        col_index = int(col.replace('#', '')) - 1
        if col_index == 0:
            return  # ID는 수정 불가
        bbox = self.site_tree.bbox(row_id, col)
        if not bbox:
            return
        x, y, width, height = bbox
        value = self.site_tree.set(row_id, self.site_tree['columns'][col_index])
        self.site_edit_entry = tk.Entry(self.site_tree)
        self.site_edit_entry.place(x=x, y=y, width=width, height=height)
        self.site_edit_entry.insert(0, value)
        self.site_edit_entry.focus()
        self.site_edit_col = col_index
        self.site_edit_row = row_id
        self.site_edit_entry.bind('<Return>', self.save_site_edit)
        self.site_edit_entry.bind('<FocusOut>', self.save_site_edit)
    
    def save_site_edit(self, event=None):
        """Entry에서 편집한 값 저장"""
        if self.site_edit_entry and self.site_edit_row and self.site_edit_col is not None:
            new_value = self.site_edit_entry.get()
            col_name = self.site_tree['columns'][self.site_edit_col]
            self.site_tree.set(self.site_edit_row, col_name, new_value)
            self.site_edit_entry.destroy()
            self.site_edit_entry = None
            self.site_edit_col = None
            self.site_edit_row = None
    
    def save_sites(self):
        """트리뷰의 모든 사이트 정보를 DB에 저장"""
        for item in self.site_tree.get_children():
            values = self.site_tree.item(item)['values']
            site_id = values[0]
            name = str(values[1]).strip()
            url = str(values[2]).strip()
            username = str(values[3]).strip()
            password = str(values[4]).strip()
            is_active = 1 if str(values[5]) == '활성' else 0
            if not name or not url:
                continue  # 필수값
            if site_id:
                self.db.update_site(site_id, name=name, url=url, username=username, password=password, is_active=is_active)
            else:
                self.db.add_site(name, url, username, password)
        self.load_sites()
        messagebox.showinfo("성공", "사이트 정보가 저장되었습니다.")
    
    def add_order_dialog(self):
        """주문 추가 다이얼로그 (사이트명 명확히 보이도록 개선)"""
        dialog = tk.Toplevel(self.root)
        dialog.title("주문 추가")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        # 재료 선택
        ttk.Label(dialog, text="재료:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        materials = self.db.get_materials()
        material_var = tk.StringVar()
        material_combo = ttk.Combobox(dialog, textvariable=material_var, state="readonly")
        material_combo['values'] = [f"{m['id']}: {m['name']}" for _, m in materials.iterrows()]
        material_combo.grid(row=0, column=1, padx=10, pady=5)
        # 사이트 선택 (사이트명 명확히)
        ttk.Label(dialog, text="사이트:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        sites = self.db.get_sites()
        site_var = tk.StringVar()
        site_combo = ttk.Combobox(dialog, textvariable=site_var, state="readonly")
        site_combo['values'] = [f"{s['id']}: {s['name']} ({s['url']})" for _, s in sites.iterrows()]
        site_combo.grid(row=1, column=1, padx=10, pady=5)
        # 수량 입력
        ttk.Label(dialog, text="수량:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        quantity_entry = ttk.Entry(dialog, width=30)
        quantity_entry.insert(0, "1")
        quantity_entry.grid(row=2, column=1, padx=10, pady=5)
        # 버튼
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        def save_order():
            try:
                material_id = int(material_var.get().split(':')[0])
                site_id = int(site_var.get().split(':')[0])
                quantity = int(quantity_entry.get())
                self.db.add_order(material_id, site_id, quantity)
                self.load_orders()
                dialog.destroy()
                messagebox.showinfo("성공", "주문이 추가되었습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"주문 추가 실패: {e}")
        ttk.Button(button_frame, text="저장", command=save_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="취소", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def complete_order(self):
        """주문 완료 처리"""
        selection = self.order_tree.selection()
        if not selection:
            messagebox.showwarning("경고", "완료할 주문을 선택하세요.")
            return
        
        order_id = self.order_tree.item(selection[0])['values'][0]
        
        if messagebox.askyesno("확인", "선택한 주문을 완료 처리하시겠습니까?"):
            try:
                self.db.update_order_status(order_id, True)
                self.load_orders()
                messagebox.showinfo("성공", "주문이 완료 처리되었습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"주문 완료 처리 실패: {e}")
    
    def on_search_item_double_click(self, event):
        """검색 결과 더블클릭 이벤트"""
        selection = self.search_tree.selection()
        if selection:
            item = self.search_tree.item(selection[0])
            values = item['values']
            
            # 재료명과 가격 정보 표시
            messagebox.showinfo("상품 정보", 
                              f"사이트: {values[0]}\n"
                              f"재료명: {values[1]}\n"
                              f"가격: {values[2]}")
    
    def on_material_double_click(self, event):
        """재료 더블클릭 이벤트"""
        self.edit_material_dialog()
    
    def on_site_double_click(self, event):
        """사이트 더블클릭 이벤트"""
        self.edit_site_dialog()
    
    def __del__(self):
        """소멸자 - 스크래퍼 정리"""
        try:
            if hasattr(self, 'scraper') and self.scraper:
                self.scraper.close()
        except:
            pass
    
    def on_closing(self):
        """프로그램 종료 시 정리"""
        try:
            if hasattr(self, 'scraper') and self.scraper:
                self.scraper.close()
        except:
            pass
        self.root.destroy()

def main():
    """메인 함수"""
    root = tk.Tk()
    app = DentalMaterialApp(root)
    root.mainloop()

if __name__ == "__main__":
    main() 