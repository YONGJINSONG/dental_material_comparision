#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

def test_gui_responsiveness():
    """GUI 응답성 테스트"""
    root = tk.Tk()
    root.title("GUI 응답성 테스트")
    root.geometry("400x300")
    
    # 상태 변수
    progress_var = tk.StringVar(value="대기 중...")
    button_text = tk.StringVar(value="테스트 시작")
    
    def long_running_task():
        """긴 작업 시뮬레이션"""
        try:
            # 버튼 비활성화
            root.after(0, lambda: test_btn.config(state='disabled', text='작업 중...'))
            root.after(0, lambda: progress_var.set("작업 시작..."))
            
            # 5초 대기 (실제 검색 시뮬레이션)
            for i in range(5):
                time.sleep(1)
                root.after(0, lambda i=i: progress_var.set(f"작업 중... {i+1}/5"))
            
            # 작업 완료
            root.after(0, lambda: progress_var.set("작업 완료!"))
            root.after(0, lambda: test_btn.config(state='normal', text='테스트 시작'))
            root.after(0, lambda: messagebox.showinfo("완료", "테스트 작업이 완료되었습니다!"))
            
        except Exception as e:
            root.after(0, lambda: progress_var.set(f"오류: {e}"))
            root.after(0, lambda: test_btn.config(state='normal', text='테스트 시작'))
    
    def start_test():
        """테스트 시작"""
        # 별도 스레드에서 작업 실행
        thread = threading.Thread(target=long_running_task)
        thread.daemon = True
        thread.start()
        
        # 비동기 타임아웃 체크
        def check_timeout():
            if thread.is_alive():
                progress_var.set("작업 시간 초과!")
                test_btn.config(state='normal', text='테스트 시작')
                messagebox.showwarning("시간 초과", "작업이 10초 후에도 완료되지 않았습니다.")
        
        # 10초 후 타임아웃 체크
        root.after(10000, check_timeout)
    
    # GUI 구성
    frame = ttk.Frame(root, padding="10")
    frame.pack(fill=tk.BOTH, expand=True)
    
    # 설명
    ttk.Label(frame, text="GUI 응답성 테스트", font=("Arial", 14, "bold")).pack(pady=10)
    ttk.Label(frame, text="이 테스트는 검색 버튼 클릭 시 GUI가 멈추지 않는지 확인합니다.").pack(pady=5)
    
    # 진행 상태
    ttk.Label(frame, textvariable=progress_var).pack(pady=10)
    
    # 테스트 버튼
    test_btn = ttk.Button(frame, text="테스트 시작", command=start_test)
    test_btn.pack(pady=10)
    
    # 추가 버튼 (GUI 응답성 확인용)
    ttk.Button(frame, text="응답 테스트", 
               command=lambda: messagebox.showinfo("응답", "GUI가 응답하고 있습니다!")).pack(pady=5)
    
    # 종료 버튼
    ttk.Button(frame, text="종료", command=root.quit).pack(pady=10)
    
    root.mainloop()

if __name__ == "__main__":
    test_gui_responsiveness() 