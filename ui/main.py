import customtkinter as ctk
import threading
import sys
import os
import importlib.util

# ====================================================
# CẤU HÌNH GIAO DIỆN
# ====================================================
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class PrintRedirector:
    """Điều hướng lệnh print() vào ô Textbox"""
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, str_val):
        try:
            # Dùng after để đảm bảo an toàn luồng (thread-safe) khi cập nhật GUI
            self.text_widget.after(0, self._append_text, str_val)
        except: pass

    def _append_text(self, str_val):
        try:
            self.text_widget.configure(state="normal")
            self.text_widget.insert("end", str_val)
            self.text_widget.see("end")
            self.text_widget.configure(state="disabled")
        except: pass

    def flush(self):
        pass

class TikTokManagerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Xác định đường dẫn gốc dự án (Thư mục cha của thư mục 'ui')
        current_ui_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(current_ui_dir)

        # Setup cửa sổ
        self.title("TikTok Automation Manager 🚀")
        self.geometry("1000x650")

        # Grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- MENU TRÁI ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.logo = ctk.CTkLabel(self.sidebar, text="CONTROL PANEL", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Nút System 1
        self.btn_sys1 = ctk.CTkButton(self.sidebar, text="▶️ Chạy Uploader (Sys 1)", command=self.run_sys1)
        self.btn_sys1.grid(row=1, column=0, padx=20, pady=10)

        # Nút System 2
        self.btn_sys2 = ctk.CTkButton(self.sidebar, text="🕵️ Chạy Scraper (Sys 2)", command=self.run_sys2, fg_color="#E67E22", hover_color="#D35400")
        self.btn_sys2.grid(row=2, column=0, padx=20, pady=10)

        # Nút Kill
        self.btn_kill = ctk.CTkButton(self.sidebar, text="☠️ KILL ALL CHROME", command=self.kill_chrome, fg_color="#C0392B", hover_color="#922B21")
        self.btn_kill.grid(row=4, column=0, padx=20, pady=(40, 10))

        # --- LOG PHẢI ---
        self.log_box = ctk.CTkTextbox(self, font=("Consolas", 12))
        self.log_box.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.log_box.configure(state="disabled")

        # Redirect Print
        sys.stdout = PrintRedirector(self.log_box)
        sys.stderr = PrintRedirector(self.log_box)

        print("✅ Giao diện UI đã tải xong.")
        print(f"📂 Thư mục gốc dự án: {self.project_root}")
        print("-" * 30)
        self.check_files()

    def get_file_path(self, filename):
        """Hàm lấy đường dẫn tuyệt đối của file trong thư mục gốc"""
        return os.path.join(self.project_root, filename)

    def check_files(self):
        """Kiểm tra xem file system1.py và system2.py có tồn tại không"""
        path_sys1 = self.get_file_path("system1.py")
        path_sys2 = self.get_file_path("system2.py")

        if not os.path.exists(path_sys1):
            print(f"❌ LỖI: Không tìm thấy '{path_sys1}'")
        else:
            print("✅ Đã tìm thấy System 1 (system1.py)")

        if not os.path.exists(path_sys2):
            print(f"❌ LỖI: Không tìm thấy '{path_sys2}'")
        else:
            print("✅ Đã tìm thấy System 2 (system2.py)")

    def import_and_run(self, filename, system_name):
        """Hàm nhập khẩu động và chạy file"""
        full_path = self.get_file_path(filename)

        try:
            print(f"\n🚀 Đang khởi động {system_name}...")

            # Load file dynamic từ đường dẫn tuyệt đối
            spec = importlib.util.spec_from_file_location("module.name", full_path)
            if spec is None:
                print(f"❌ Không thể đọc file tại: {full_path}")
                return

            foo = importlib.util.module_from_spec(spec)
            sys.modules["module.name"] = foo
            spec.loader.exec_module(foo)

            # Tìm hàm chạy
            target_func = None
            possible_names = [
                "run_test_system1_sql", "run_uploader",
                "run_test_system2_sql", "run_scraper_bot"
            ]

            for name in dir(foo):
                if name in possible_names:
                    target_func = getattr(foo, name)
                    break

            if not target_func and hasattr(foo, "main"):
                target_func = foo.main

            if target_func:
                # Chuyển thư mục làm việc về gốc để code con chạy đúng
                os.chdir(self.project_root)
                target_func()
                print(f"\n✅ {system_name} đã hoàn thành.")
            else:
                print(f"❌ Không tìm thấy hàm chạy trong {filename}.")

        except Exception as e:
            print(f"❌ Lỗi khi chạy {system_name}: {e}")
            import traceback
            traceback.print_exc()

    def run_sys1(self):
        path = self.get_file_path("system1.py")
        if not os.path.exists(path):
            print("❌ Chưa có file system1.py!")
            return
        threading.Thread(target=self.import_and_run, args=("system1.py", "System 1"), daemon=True).start()

    def run_sys2(self):
        path = self.get_file_path("system2.py")
        if not os.path.exists(path):
            print("❌ Chưa có file system2.py!")
            return
        threading.Thread(target=self.import_and_run, args=("system2.py", "System 2"), daemon=True).start()

    def kill_chrome(self):
        print("\n☠️ ĐANG DIỆT CHROME...")
        os.system("taskkill /F /IM chrome.exe /T")
        os.system("taskkill /F /IM chromedriver.exe /T")
        print("✅ Đã dọn dẹp!")