import tkinter as tk
from tkinter import messagebox
import sys
import os

# 현재 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui import DentalMaterialApp

def main():
    """메인 함수"""
    try:
        # 루트 윈도우 생성
        root = tk.Tk()
        
        # 애플리케이션 생성
        app = DentalMaterialApp(root)
        
        # 윈도우 종료 이벤트 처리
        def on_closing():
            if hasattr(app, 'scraper') and app.scraper:
                app.scraper.close()
            root.destroy()
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # GUI 실행
        root.mainloop()
        
    except Exception as e:
        messagebox.showerror("오류", f"프로그램 실행 중 오류가 발생했습니다:\n{e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 