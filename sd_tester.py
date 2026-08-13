#!/usr/bin/env python3
import os
import sys
import time
import subprocess

# ANSI 顏色與畫面控制
GREEN = "\033[1;32m"
RED = "\033[1;31m"
YELLOW = "\033[1;33m"
CYAN = "\033[1;36m"
WHITE = "\033[1;37m"
RESET = "\033[0m"
CLEAR = "\033[H\033[J"

def clear_screen():
    print(CLEAR, end="")

def get_usb_sd_info():
    """尋找 USB 讀卡機中的待測記憶卡（排除樹莓派系統碟）"""
    for dev in os.listdir('/sys/block'):
        if dev.startswith('sd'):
            dev_path = f"/dev/{dev}"
            try:
                res = subprocess.run(['blockdev', '--getsize64', dev_path], 
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                if res.returncode == 0:
                    bytes_size = int(res.stdout.strip())
                    if bytes_size > 0:
                        gb_size = round(bytes_size / (1024**3), 2)
                        return dev_path, gb_size
            except Exception:
                pass
    return None, 0

def draw_header():
    clear_screen()
    print(f"{CYAN}============================================================={RESET}")
    print(f"{CYAN}      樹莓派 SD 卡批次自動化快速檢測系統 (USB 讀卡機專用)     {RESET}")
    print(f"{CYAN}============================================================={RESET}\n")

def main():
    try:
        while True:
            draw_header()
            print(f"{YELLOW}  ⏳ [STATUS: 等待中] 請將待測 SD 卡插進 USB 讀卡機...{RESET}\n")
            print(f"{WHITE}  提示：系統裝於板載卡槽，本測試不會影響樹莓派系統。{RESET}\n")

            # 等待插入記憶卡
            dev_path, size_gb = get_usb_sd_info()
            while not dev_path:
                time.sleep(0.5)
                dev_path, size_gb = get_usb_sd_info()

            # 偵測到記憶卡
            draw_header()
            print(f"{WHITE}  🔍 [STATUS: 已偵測到記憶卡]{RESET}")
            print(f"     └─ 裝置代號: {CYAN}{dev_path}{RESET}")
            print(f"     └─ 卡片容量: {CYAN}{size_gb} GB{RESET}\n")
            print(f"{YELLOW}  ⚡ 正在進行全區塊讀取與壞軌掃描，請勿拔出記憶卡...{RESET}\n")

            # 開始測試
            start_time = time.time()
            cmd = f"sudo dd if={dev_path} of=/dev/null bs=4M status=none"
            result = subprocess.run(cmd, shell=True)
            elapsed = round(time.time() - start_time, 1)

            draw_header()
            if result.returncode == 0 and elapsed > 0:
                speed = round((size_gb * 1024) / elapsed, 1)
                print(f"{GREEN}============================================================={RESET}")
                print(f"{GREEN}   ✅  [ PASS ]  測試通過！這是一張正常的好卡！{RESET}")
                print(f"{GREEN}============================================================={RESET}")
                print(f"  • 檢測容量 : {size_gb} GB")
                print(f"  • 測試總耗時 : {elapsed} 秒")
                print(f"  • 平均讀取速度 : {speed} MB/s\n")
            else:
                print(f"{RED}============================================================={RESET}")
                print(f"{RED}   ❌  [ FAIL ]  壞卡警告！檢測到物理壞軌或 I/O 讀取錯誤！{RESET}")
                print(f"{RED}============================================================={RESET}\n")

            print(f"{YELLOW}  👉 請拔出記憶卡，將自動重置並等待下一張...{RESET}")

            # 等待卡片拔出
            current_dev, _ = get_usb_sd_info()
            while current_dev == dev_path:
                time.sleep(0.5)
                current_dev, _ = get_usb_sd_info()

    except KeyboardInterrupt:
        print(f"\n{WHITE}程式已手動中止。{RESET}")

if __name__ == "__main__":
    main()