import string, random, time, os, requests, json, gdown
from modules.tiktok_uploader import upload_video
from modules.db_helper import insert_job

SETTINGS_FILE = 'user_settings.json'
TEMP_DIR = os.path.join("assets", "Sheet_Downloads")

def generate_marker():
    """Tạo mã Job ẩn dạng hashtag, vd: #tk_a8f29k3d"""
    chars = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return f"tk_{chars}"

def run_uploader():
    print("="*60 + "\n🚀 HỆ THỐNG 1: UPLOADER (TẠO MARKER & LƯU SQL)\n" + "="*60)
    with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
        sheet_url = json.load(f).get('sheet_url')

    res = requests.post(sheet_url, json={"action": "read_pending"}).json()
    tasks = res.get("tasks", [])

    for task in tasks:
        if str(task.get("status", "")).strip() in ["", "Chưa Đăng"]:
            row_idx = task.get("row")
            tiktok_id = task.get("tiktok_id")
            drive_link = task.get("file_path")
            original_caption = task.get("title_tiktok")

            # 1. TẠO MARKER VÀ GẮN VÀO CAPTION
            job_id = generate_marker()
            final_caption = f"{original_caption}\n\n#{job_id}" # Gắn mã ẩn

            print(f"🎬 Đang xử lý dòng {row_idx} - ID: {tiktok_id} | Marker: {job_id}")

            file_name = f"vid_{tiktok_id}_{int(time.time())}.mp4"
            local_path = gdown.download(drive_link, os.path.join(TEMP_DIR, file_name), quiet=True, fuzzy=True)

            if local_path:
                # 2. UPLOAD VIDEO
                success = upload_video(
                    video_path=local_path,
                    caption=final_caption,
                    profile_id=tiktok_id,
                    pre_nurture=(5, 10),
                    post_nurture=(10, 20)
                )

                if success:
                    # 3. LƯU VÀO SQL SERVER (QUEUE) - Cực kỳ nhanh, không lag!
                    insert_job(job_id=job_id, row_idx=row_idx, target_profile=tiktok_id)
                    print("✅ Đã đẩy Job vào SQL Server thành công!")

                    # (Tùy chọn) Báo cho Sheet biết là đã đẩy lên hàng đợi
                    requests.post(sheet_url, json={"action": "update_status", "row": row_idx, "status": "Chờ lấy link"})
                else:
                    print("❌ Lỗi Upload.")

                try: os.remove(local_path)
                except: pass

            # (Test 1 luồng thì break)
            return

if __name__ == "__main__":
    run_uploader()