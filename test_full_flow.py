import os
import time
from modules.tiktok_uploader import upload_video

# ================= CẤU HÌNH TEST =================
# 1. Tên thư mục profile bạn vừa đăng nhập ở Bước 1
TEST_PROFILE_ID = "test_user_01"

# 2. Đường dẫn video (Sửa lại tên file nếu khác)
# Dùng r"..." để tránh lỗi đường dẫn Windows
TEST_VIDEO_PATH = r"assets\User_Uploads\video_test.mp4"

# 3. Caption test
TEST_CAPTION = "Test upload auto python #hello #testing"

# 4. Proxy (Nếu test máy nhà thì để None, nếu có proxy thì điền vào)
# TEST_PROXY = "103.11.xxx.xxx:8000:user:pass"
TEST_PROXY = None

# ================================================

def run_manual_test():
    print("="*50)
    print("🧪 BẮT ĐẦU TEST UPLOAD 1 VIDEO DUY NHẤT")
    print(f"👤 Profile: {TEST_PROFILE_ID}")
    print(f"🎬 Video:   {TEST_VIDEO_PATH}")
    print("="*50)

    # Kiểm tra file video
    if not os.path.exists(TEST_VIDEO_PATH):
        print(f"❌ Lỗi: Không tìm thấy file video tại {TEST_VIDEO_PATH}")
        return

    print("\n🚀 Đang mở Chrome... Đừng chạm chuột vào nhé!")

    # Gọi hàm upload
    # pre_nurture: Thời gian lướt dạo trước khi đăng (giây)
    # post_nurture: Thời gian lướt dạo sau khi đăng (giây)
    link = upload_video(
        video_path=TEST_VIDEO_PATH,
        caption=TEST_CAPTION,
        profile_id=TEST_PROFILE_ID,
        proxy=TEST_PROXY,
        pre_nurture=(10, 20),   # Test nhanh: lướt 10-20s
        post_nurture=(30, 60)   # Test nhanh: lướt 30-60s sau khi đăng
    )

    print("\n" + "="*50)
    if link:
        print(f"✅ THÀNH CÔNG RỰC RỠ!")
        print(f"🔗 Link video của bạn: {link}")
        print("👉 Hãy copy link này mở ở trình duyệt ẩn danh để kiểm tra.")
    else:
        print("❌ THẤT BẠI!")
        print("💡 Hãy kiểm tra lại: Video có hợp lệ không? Profile còn đăng nhập không?")
    print("="*50)

if __name__ == "__main__":
    run_manual_test()