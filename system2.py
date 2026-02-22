import time, json, os, requests,random
import undetected_chromedriver as uc
from modules.db_helper import get_waiting_jobs, mark_job_done
from modules.tiktok_uploader import find_link_by_marker, spoof_system_params

SETTINGS_FILE = 'user_settings.json'

def run_scraper_bot():
    print("="*60 + "\n🕵️ HỆ THỐNG 2: SCRAPER BOT (TÌM THEO MARKER)\n" + "="*60)

    with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
        sheet_url = json.load(f).get('sheet_url')

    # 1. HỎI SQL SERVER (Chỉ lấy job đã chờ > 30 phút để tránh lỗi delay của TikTok)
    # Trong lúc test, bạn có thể đổi thành 0 để nó lấy luôn.
    jobs = get_waiting_jobs(delay_minutes=0)

    if not jobs:
        print("💤 SQL Queue rỗng. Tạm nghỉ...")
        return

    print(f"🔥 Phát hiện {len(jobs)} jobs đang chờ. Khởi động Nick Rác (Watcher Account)!")

    # 2. KHỞI ĐỘNG NICK RÁC (Chỉ mở Chrome 1 lần duy nhất cho mọi Jobs)
    driver = None
    try:
        project_root = os.getcwd()
        # "watcher_bot_1" là tên thư mục chứa Cookie của Nick Rác
        profile_path = os.path.join(project_root, "tiktok_data", "watcher_bot_final")

        options = uc.ChromeOptions()
        options.add_argument(f"--user-data-dir={profile_path}")
        options.add_argument("--window-size=1000,800")
        options.add_argument("--mute-audio")
        options.add_argument("--blink-settings=imagesEnabled=false") # Tắt tải ảnh để siêu nhẹ

        driver = uc.Chrome(options=options, use_subprocess=True, version_main=144)
        spoof_system_params(driver)

        # 3. LẦN LƯỢT XỬ LÝ CÁC JOB
        for job in jobs:
            job_id = job['JobId']
            row_idx = job['GoogleSheetRow']
            target_profile = job['TargetProfile']

            # Quét tìm Marker
            link = find_link_by_marker(driver, target_profile, job_id)

            if link:
                # 4. CHỐT ĐƠN! BÁO LẠI GOOGLE SHEET VÀ SQL
                print(f"✅ Gửi link về Google Sheet dòng {row_idx}...")
                requests.post(sheet_url, json={
                    "action": "update_status",
                    "row": row_idx,
                    "status": "Đã Đăng",
                    "link": link
                })
                mark_job_done(job_id, link)
                print(f"✅ SQL Updated: Job {job_id} -> DONE")
            else:
                print(f"⏳ Job {job_id} chưa thấy link. Sẽ tìm lại vào vòng sau.")

            time.sleep(random.uniform(5, 10)) # Trễ ngẫu nhiên giữa các lần soi profile

    except Exception as e:
        print(f"❌ Lỗi hệ thống Scraper: {e}")
    finally:
        if driver: driver.quit()

if __name__ == "__main__":
    run_scraper_bot()