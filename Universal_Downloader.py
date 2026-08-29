#!/usr/bin/env python3
import os
import sys
import subprocess

def auto_update_ytdlp():
    """Automatically update yt-dlp via pip before launching."""
    print("[*] Checking for yt-dlp updates...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "--quiet", "yt-dlp"],
            check=True
        )
        print("[✓] yt-dlp is up to date.\n")
    except Exception as e:
        print(f"[!] Update check failed ({e}). Continuing with installed version...\n")

# Run update check before importing yt_dlp to load the newest version
auto_update_ytdlp()
import yt_dlp

DOWNLOAD_DIR = "/sdcard/Download"

def check_storage():
    if not os.path.exists("/sdcard"):
        print("[!] Error: Shared storage access is missing.")
        print("[!] Run 'termux-setup-storage' in Termux and grant storage access.\n")
        sys.exit(1)

def print_banner():
    print("=" * 52)
    print("      UNIVERSAL_DOWNLOADER - TERMUX MEDIA UTILITY   ")
    print("=" * 52)

def progress_hook(d):
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', 'N/A').strip()
        speed = d.get('_speed_str', 'N/A').strip()
        eta = d.get('_eta_str', 'N/A').strip()
        print(f"\r[*] Progress: {percent} | Speed: {speed} | ETA: {eta}", end="", flush=True)
    elif d['status'] == 'finished':
        print("\n[+] Download finished. Processing file conversion...")

def build_options(format_type, quality_type):
    output_pattern = os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s')

    ydl_opts = {
        'outtmpl': output_pattern,
        'progress_hooks': [progress_hook],
        'quiet': True,
        'no_warnings': True,
        'ignoreerrors': False,
    }

    if format_type == '1':
        if quality_type == '1':
            ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        elif quality_type == '2':
            ydl_opts['format'] = 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best'
        elif quality_type == '3':
            ydl_opts['format'] = 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best'
        else:
            ydl_opts['format'] = 'worstvideo[ext=mp4]+worstaudio[ext=m4a]/worst[ext=mp4]/worst'

        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'mp4',
        }]

    elif format_type == '2':
        bitrate = '320' if quality_type == '1' else ('192' if quality_type == '2' else '128')
        ydl_opts['format'] = 'bestaudio/best'
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': bitrate,
        }]

    return ydl_opts

def main():
    check_storage()
    print_banner()

    url = input("\n[>] Paste URL (Video, Audio, or Playlist): ").strip()
    if not url:
        print("[!] Invalid input: URL cannot be blank.")
        sys.exit(1)

    print("\n--- Select Format ---")
    print("1. MP4 (Video)")
    print("2. MP3 (Audio)")
    fmt_choice = input("Option (1-2) [Default: 1]: ").strip() or "1"

    if fmt_choice not in ['1', '2']:
        print("[!] Invalid selection. Defaulting to MP4 Video.")
        fmt_choice = '1'

    print("\n--- Select Quality Preset ---")
    if fmt_choice == '1':
        print("1. Best Available Resolution")
        print("2. 1080p Maximum")
        print("3. 720p Maximum")
        print("4. Low Quality / Smallest Size")
    else:
        print("1. High Quality (320 kbps)")
        print("2. Medium Quality (192 kbps)")
        print("3. Standard Quality (128 kbps)")

    qual_choice = input("Option (1-4) [Default: 1]: ").strip() or "1"

    print(f"\n[*] Output folder set to: {DOWNLOAD_DIR}")
    print("[*] Contacting server & starting download...\n")

    opts = build_options(fmt_choice, qual_choice)

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        print(f"\n[✓] Completed successfully! File saved in: {DOWNLOAD_DIR}")
    except Exception as err:
        print(f"\n[!] Error during execution: {str(err)}")

if __name__ == "__main__":
    main()
