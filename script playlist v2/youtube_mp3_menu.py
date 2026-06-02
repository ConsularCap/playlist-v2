#!/usr/bin/env python3
"""
YouTube & Spotify Downloader - Meniu Interactiv
Compilează cu: pyinstaller --onefile --console youtube_mp3_menu.py
Dependențe: yt-dlp, ffmpeg, spotdl
"""

import subprocess
import sys
import os
import re
import time

# ──────────────────────────────────────────────
#  Culori ANSI
# ──────────────────────────────────────────────
def enable_ansi():
    if sys.platform == "win32":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)

try:
    enable_ansi()
    ANSI = True
except Exception:
    ANSI = False

R    = "\033[91m" if ANSI else ""
G    = "\033[92m" if ANSI else ""
Y    = "\033[93m" if ANSI else ""
B    = "\033[94m" if ANSI else ""
M    = "\033[95m" if ANSI else ""
C    = "\033[96m" if ANSI else ""
W    = "\033[97m" if ANSI else ""
DIM  = "\033[2m"  if ANSI else ""
RST  = "\033[0m"  if ANSI else ""
BOLD = "\033[1m"  if ANSI else ""

LINE  = f"{DIM}{'─' * 60}{RST}"
DLINE = f"{C}{'═' * 60}{RST}"

# ──────────────────────────────────────────────
#  UI Helpers
# ──────────────────────────────────────────────
def clear():
    os.system("cls" if sys.platform == "win32" else "clear")

def header():
    clear()
    print(DLINE)
    print(f"{C}{BOLD}{'  🎵  YouTube & Spotify Downloader':^60}{RST}")
    print(f"{DIM}{'  yt-dlp + ffmpeg + spotdl':^60}{RST}")
    print(DLINE)
    print()

def success(msg): print(f"  {G}✔  {msg}{RST}")
def error(msg):   print(f"  {R}✘  {msg}{RST}")
def info(msg):    print(f"  {C}ℹ  {msg}{RST}")
def warn(msg):    print(f"  {Y}⚠  {msg}{RST}")
def title(msg):   print(f"  {BOLD}{W}{msg}{RST}\n")

def ask(prompt, default=""):
    suffix = f" {DIM}[{default}]{RST}" if default else ""
    val = input(f"  {Y}›{RST} {prompt}{suffix}: ").strip()
    return val if val else default

def pause():
    input(f"\n  {DIM}Apasă Enter pentru a continua...{RST}")

def section(label):
    print()
    print(f"  {M}{BOLD}{label}{RST}")
    print(LINE)

# ──────────────────────────────────────────────
#  Verificare dependențe
# ──────────────────────────────────────────────
def check_dep(name):
    # Locații cunoscute unde pot fi instalate dependențele
    extra_paths = [
        r"C:\ProgramData\chocolatey\bin",
        r"C:\ffmpeg\bin",
        r"C:\Program Files\ffmpeg\bin",
        r"C:\Program Files (x86)\ffmpeg\bin",
        r"C:\Users\Robert\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin",
    ]

    # Adaugă locațiile extra la PATH pentru acest proces
    current_path = os.environ.get("PATH", "")
    for p in extra_paths:
        if p not in current_path and os.path.isdir(p):
            os.environ["PATH"] = current_path + os.pathsep + p
            current_path = os.environ["PATH"]

    # Încearcă să ruleze comanda
    try:
        subprocess.run([name, "--version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

    # Caută manual executabilul în PATH
    import shutil
    if shutil.which(name):
        return True

    return False

def check_dependencies():
    header()
    title("Verificare dependențe...")

    deps = {
        "yt-dlp":  ("pip install yt-dlp",           "YouTube download"),
        "ffmpeg":  ("https://ffmpeg.org/download.html", "Conversie audio/video"),
        "spotdl":  ("pip install spotdl",            "Spotify download"),
    }

    all_ok = True
    for name, (install, role) in deps.items():
        if check_dep(name):
            success(f"{name:<10} {DIM}({role}){RST}")
        else:
            warn(f"{name:<10} {DIM}({role}) — LIPSĂ{RST}")
            print(f"      {DIM}→ {install}{RST}")
            if name in ("yt-dlp", "ffmpeg"):   # critice
                all_ok = False

    print()
    if not all_ok:
        error("yt-dlp și ffmpeg sunt obligatorii. Instalează-le și repornește.")
        pause()
        sys.exit(1)
    else:
        success("Dependențe critice OK! Se încarcă meniul...")
        time.sleep(1)

# ──────────────────────────────────────────────
#  Validare URL-uri
# ──────────────────────────────────────────────
def is_youtube(url):
    return bool(re.match(r"(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+", url))

def is_spotify(url):
    return bool(re.match(r"(https?://)?open\.spotify\.com/.+", url))

# ──────────────────────────────────────────────
#  Descărcare YouTube — Audio MP3
# ──────────────────────────────────────────────
def dl_youtube_audio(url, output_dir, quality):
    os.makedirs(output_dir, exist_ok=True)
    template = os.path.join(output_dir, "%(playlist_index)s - %(title)s.%(ext)s")

    cmd = [
        "yt-dlp",
        "--extract-audio",
        "--audio-format", "mp3",
        "--audio-quality", quality,
        "--output", template,
        "--ignore-errors",
        "--progress",
        "--embed-thumbnail",
        "--add-metadata",
        url,
    ]
    _run_download(cmd, output_dir)

# ──────────────────────────────────────────────
#  Descărcare YouTube — Video MP4
# ──────────────────────────────────────────────
def dl_youtube_video(url, output_dir, resolution):
    os.makedirs(output_dir, exist_ok=True)
    template = os.path.join(output_dir, "%(playlist_index)s - %(title)s.%(ext)s")

    # Alege cel mai bun format ≤ rezoluția aleasă, cu audio inclus
    # bestvideo+bestaudio fuzionat cu ffmpeg, fallback la best
    fmt = (
        f"bestvideo[height<={resolution}][ext=mp4]+bestaudio[ext=m4a]"
        f"/bestvideo[height<={resolution}]+bestaudio"
        f"/best[height<={resolution}]"
        f"/best"
    )

    cmd = [
        "yt-dlp",
        "--format", fmt,
        "--merge-output-format", "mp4",
        "--output", template,
        "--ignore-errors",
        "--progress",
        "--embed-thumbnail",
        "--add-metadata",
        url,
    ]
    _run_download(cmd, output_dir)

# ──────────────────────────────────────────────
#  Descărcare Spotify (via spotdl)
# ──────────────────────────────────────────────
def dl_spotify(url, output_dir, quality):
    if not check_dep("spotdl"):
        error("spotdl nu este instalat.")
        print(f"      {DIM}Rulează: pip install spotdl{RST}")
        pause()
        return

    os.makedirs(output_dir, exist_ok=True)
    # spotdl folosește {artists} - {title} ca template implicit
    output_fmt = os.path.join(output_dir, "{artists} - {title}.{output-ext}")

    cmd = [
        "spotdl",
        "--output", output_fmt,
        "--format", "mp3",
        "--bitrate", f"{quality}k",
        "--threads", "4",
        url,
    ]
    _run_download(cmd, output_dir)

# ──────────────────────────────────────────────
#  Runner comun
# ──────────────────────────────────────────────
def _run_download(cmd, output_dir):
    print()
    print(LINE)
    info(f"Output  : {os.path.abspath(output_dir)}")
    print(LINE)
    print()
    try:
        subprocess.run(cmd, check=True)
        print()
        success("Descărcare finalizată!")
        success(f"Fișiere în: {os.path.abspath(output_dir)}")
    except subprocess.CalledProcessError:
        error("A apărut o eroare. Verifică URL-ul sau conexiunea.")
    except KeyboardInterrupt:
        warn("Descărcare întreruptă.")

# ──────────────────────────────────────────────
#  Sub-meniu alegere calitate video
# ──────────────────────────────────────────────
def pick_resolution(current="1080"):
    opts = [("1", "720p",  "720"),
            ("2", "1080p", "1080")]
    print()
    for key, label, _ in opts:
        marker = f"{G}◆{RST}" if _ == current else f"{DIM}◇{RST}"
        print(f"  {marker} {key}. {label}")
    print()
    choice = ask("Rezoluție (1-2)", "2")
    mapping = {"1": "720", "2": "1080"}
    return mapping.get(choice, current)

# ──────────────────────────────────────────────
#  Sub-meniu alegere calitate audio
# ──────────────────────────────────────────────
def pick_quality(current="192"):
    opts = [("1","128"),("2","192"),("3","256"),("4","320")]
    print()
    for key, q in opts:
        marker = f"{G}◆{RST}" if q == current else f"{DIM}◇{RST}"
        print(f"  {marker} {key}. {q} kbps")
    print()
    choice = ask("Calitate (1-4)", "2")
    mapping = {k: v for k, v in opts}
    return mapping.get(choice, current)

# ──────────────────────────────────────────────
#  Meniu Setări
# ──────────────────────────────────────────────
def menu_settings(s):
    while True:
        header()
        title("⚙  Setări")
        print(f"  {W}1.{RST}  Folder output (YouTube)  {DIM}→{RST} {C}{s['yt_output']}{RST}")
        print(f"  {W}2.{RST}  Folder output (Spotify)  {DIM}→{RST} {C}{s['sp_output']}{RST}")
        print(f"  {W}3.{RST}  Calitate MP3             {DIM}→{RST} {C}{s['quality']} kbps{RST}")
        print(f"  {W}4.{RST}  Rezoluție MP4            {DIM}→{RST} {C}{s['resolution']}p{RST}")
        print(f"\n  {R}0.{RST}  {DIM}Înapoi{RST}")
        print()
        print(LINE)
        c = ask("Opțiunea ta")

        if c == "1":
            s["yt_output"] = ask("Folder YouTube", s["yt_output"])
        elif c == "2":
            s["sp_output"] = ask("Folder Spotify", s["sp_output"])
        elif c == "3":
            section("Calitate MP3")
            s["quality"] = pick_quality(s["quality"])
        elif c == "4":
            section("Rezoluție MP4")
            s["resolution"] = pick_resolution(s["resolution"])
        elif c == "0":
            break
        time.sleep(0.3)

# ──────────────────────────────────────────────
#  Meniu YouTube
# ──────────────────────────────────────────────
def menu_youtube(s):
    while True:
        header()
        title("▶  YouTube")
        print(f"  {G}1.{RST}  Playlist  →  MP3")
        print(f"  {G}2.{RST}  Video single  →  MP3")
        print(f"  {B}3.{RST}  Playlist  →  MP4 (video)")
        print(f"  {B}4.{RST}  Video single  →  MP4 (video)")
        print(f"\n  {R}0.{RST}  {DIM}Înapoi{RST}")
        print()
        print(LINE)
        c = ask("Opțiunea ta")

        if c in ("1", "2", "3", "4"):
            header()
            is_mp4     = c in ("3", "4")
            is_single  = c in ("2", "4")
            fmt_label  = "MP4" if is_mp4 else "MP3"
            src_label  = "Video" if is_single else "Playlist"
            title(f"{'▶' if is_mp4 else '🎵'}  YouTube {src_label} → {fmt_label}")

            url = ask(f"URL YouTube {'video' if is_single else 'playlist'}")
            if not url or not is_youtube(url):
                error("URL YouTube invalid."); pause(); continue

            folder = ask("Folder output", s["yt_output"])

            if is_mp4:
                section("Rezoluție video")
                res = pick_resolution(s["resolution"])
                info(f"Rezoluție: {res}p")
                dl_youtube_video(url, folder, res)
            else:
                section("Calitate audio")
                q = pick_quality(s["quality"])
                info(f"Calitate: {q} kbps")
                dl_youtube_audio(url, folder, q)

            pause()

        elif c == "0":
            break

# ──────────────────────────────────────────────
#  Meniu Spotify
# ──────────────────────────────────────────────
def menu_spotify(s):
    while True:
        header()
        title("🟢  Spotify  →  MP3")
        print(f"  {DIM}spotdl caută piesele pe YouTube și le descarcă automat.{RST}")
        print(f"  {DIM}Ai nevoie de link-ul public din Spotify.{RST}\n")
        print(f"  {G}1.{RST}  Playlist Spotify  →  MP3")
        print(f"  {G}2.{RST}  Piesă single  →  MP3")
        print(f"\n  {R}0.{RST}  {DIM}Înapoi{RST}")
        print()
        print(LINE)
        c = ask("Opțiunea ta")

        if c in ("1", "2"):
            header()
            label = "Playlist" if c == "1" else "Piesă"
            title(f"🟢  Spotify {label} → MP3")
            print(f"  {DIM}Exemplu playlist : https://open.spotify.com/playlist/XXXXX{RST}")
            print(f"  {DIM}Exemplu piesă    : https://open.spotify.com/track/XXXXX{RST}\n")

            url = ask(f"URL Spotify {'playlist' if c == '1' else 'track'}")
            if not url or not is_spotify(url):
                error("URL Spotify invalid."); pause(); continue

            folder  = ask("Folder output", s["sp_output"])
            section("Calitate audio")
            quality = pick_quality(s["quality"])
            info(f"Calitate: {quality} kbps")

            dl_spotify(url, folder, quality)
            pause()

        elif c == "0":
            break

# ──────────────────────────────────────────────
#  Meniu Principal
# ──────────────────────────────────────────────
def main_menu():
    music  = os.path.join(os.path.expanduser("~"), "Music")
    s = {
        "yt_output":  os.path.join(music, "YouTube Downloads"),
        "sp_output":  os.path.join(music, "Spotify Downloads"),
        "quality":    "192",
        "resolution": "1080",
    }

    while True:
        header()
        title("Meniu Principal")
        print(f"  {G}1.{RST}  ▶  YouTube  {DIM}(MP3 / MP4 720p / MP4 1080p){RST}")
        print(f"  {G}2.{RST}  🟢 Spotify  {DIM}(MP3 via spotdl){RST}")
        print(f"  {W}3.{RST}  ⚙  Setări")
        print(f"\n  {R}0.{RST}  Ieșire")
        print()
        print(f"  {DIM}YT output : {s['yt_output']}{RST}")
        print(f"  {DIM}SP output : {s['sp_output']}{RST}")
        print(f"  {DIM}MP3       : {s['quality']} kbps  │  MP4: {s['resolution']}p{RST}")
        print()
        print(LINE)
        c = ask("Opțiunea ta")

        if   c == "1": menu_youtube(s)
        elif c == "2": menu_spotify(s)
        elif c == "3": menu_settings(s)
        elif c == "0":
            header()
            print(f"  {G}La revedere! 👋{RST}\n")
            time.sleep(0.8)
            sys.exit(0)
        else:
            warn("Opțiune invalidă.")
            time.sleep(0.5)

# ──────────────────────────────────────────────
#  Entry Point
# ──────────────────────────────────────────────
if __name__ == "__main__":
    try:
        check_dependencies()
        main_menu()
    except KeyboardInterrupt:
        print(f"\n\n  {Y}Aplicație închisă.{RST}\n")
        sys.exit(0)
