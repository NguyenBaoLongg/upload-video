import customtkinter as ctk
import threading
import sys
import os
from tkinter import messagebox

# Cấu hình giao diện
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

class PrintRedirector:
    """Điều hướng lệnh print() vào ô Textbox"""
    def __init__(self, text_widget):
        self.text_widget = text_widget
    def write(self, str_val):
        try: self.text_widget.after(0, self._append_text, str_val)
        except: pass
    def _append_text(self, str_val):
        try:
            self.text_widget.configure(state="normal")
            self.text_widget.insert("end", str_val)
            self.text_widget.see("end")
            self.text_widget.configure(state="disabled")
        except: pass
    def flush(self): pass

class LoginManagerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Setup đường dẫn dự án
        current_ui_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(current_ui_dir)
        if self.project_root not in sys.path: sys.path.append(self.project_root)

        self.title("TikTok Login Manager 🔑")
        self.geometry("900x550")

        # Chia cột
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR (CONTROL PANEL) ---
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(self.sidebar, text="LOGIN CONTROL", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, padx=20, pady=20)

        # 1. Nhập Profile
        ctk.CTkLabel(self.sidebar, text="Tên Profile (Folder Name):", anchor="w").grid(row=1, column=0, padx=20, sticky="w")
        self.entry_profile = ctk.CTkEntry(self.sidebar, placeholder_text="VD: taichinh24h...")
        self.entry_profile.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")

        # 2. Nhập Proxy
        ctk.CTkLabel(self.sidebar, text="Proxy (IP:Port:User:Pass):", anchor="w").grid(row=3, column=0, padx=20, sticky="w")
        self.entry_proxy = ctk.CTkEntry(self.sidebar, placeholder_text="Để trống nếu không dùng")
        self.entry_proxy.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")

        # 3. Nút Mở Trình Duyệt
        self.btn_login = ctk.CTkButton(self.sidebar, text="🚀 Mở Chrome Login", command=self.start_login_thread, height=40, fg_color="#2ECC71", hover_color="#27AE60")
        self.btn_login.grid(row=5, column=0, padx=20, pady=10, sticky="ew")

        # 4. Danh sách Profile hiện có
        ctk.CTkLabel(self.sidebar, text="Danh sách Profile đã tạo:", anchor="w", font=ctk.CTkFont(weight="bold")).grid(row=6, column=0, padx=20, pady=(20, 5), sticky="w")
        self.scroll_frame = ctk.CTkScrollableFrame(self.sidebar, height=150)
        self.scroll_frame.grid(row=7, column=0, padx=20, pady=5, sticky="ew")

        self.refresh_profiles() # Load danh sách

        # --- LOG BOX ---
        self.log_box = ctk.CTkTextbox(self, font=("Consolas", 12))
        self.log_box.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.log_box.configure(state="disabled")

        # Redirect Print
        sys.stdout = PrintRedirector(self.log_box)
        sys.stderr = PrintRedirector(self.log_box)

        print("✅ Login Manager đã khởi động.")
        print(f"📂 Thư mục data: {os.path.join(self.project_root, 'tiktok_data')}")

    def refresh_profiles(self):
        """Quét và hiển thị danh sách profile"""
        for widget in self.scroll_frame.winfo_children(): widget.destroy()

        data_path = os.path.join(self.project_root, "tiktok_data")
        if os.path.exists(data_path):
            profiles = [d for d in os.listdir(data_path) if os.path.isdir(os.path.join(data_path, d))]
            for p in profiles:
                btn = ctk.CTkButton(self.scroll_frame, text=f"📂 {p}", fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"), command=lambda name=p: self.fill_profile(name))
                btn.pack(fill="x", pady=2)

        # Nút làm mới
        ctk.CTkButton(self.sidebar, text="🔄 Làm mới danh sách", command=self.refresh_profiles, fg_color="#34495E", height=25).grid(row=8, column=0, padx=20, pady=10)

    def fill_profile(self, name):
        self.entry_profile.delete(0, "end")
        self.entry_profile.insert(0, name)

    def start_login_thread(self):
        profile_id = self.entry_profile.get().strip()
        proxy = self.entry_proxy.get().strip()

        if not profile_id:
            messagebox.showerror("Lỗi", "Vui lòng nhập tên Profile!")
            return

        if not proxy: proxy = None

        self.btn_login.configure(state="disabled", text="⏳ Chrome đang chạy...")

        # Chạy trong luồng riêng để không đơ UI
        threading.Thread(target=self._run_browser, args=(profile_id, proxy), daemon=True).start()

    def _run_browser(self, profile_id, proxy):
        try:
            from modules.login_tiktok import open_browser_for_login
            open_browser_for_login(profile_id, proxy)
        except Exception as e:
            print(f"❌ Lỗi: {e}")
        finally:
            self.btn_login.configure(state="normal", text="🚀 Mở Chrome Login")
            self.refresh_profiles() # Cập nhật lại danh sách nếu có tạo mới

if __name__ == "__main__":
    app = LoginManagerApp()
    app.mainloop()