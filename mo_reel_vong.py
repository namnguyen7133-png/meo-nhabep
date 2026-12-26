import os, shutil, subprocess, sys, re, json, tkinter, webbrowser, time
from pathlib import Path
from datetime import datetime

# -*- coding: utf-8 -*-
"""mo_reel_vong.py - Mo Reel vong tron 45 phut/lan (co lock chong chay chong).
Lenh:
  nap   : nap link tu lich_su_reel.json + clipboard
  mo    : mo 1 link ke tiep (Task Scheduler goi)
  list  : xem danh sach + vi tri hien tai
"""

ROOT  = Path(r"D:\meo_nhabep")
VONG  = ROOT / "reel_vong.txt"
STATE = ROOT / "reel_vong_state.json"
HIST  = ROOT / "lich_su_reel.json"
LOG   = ROOT / "nhat_ky_loi.txt"
LOCK  = ROOT / "reel_vong.lock"

def _open_url_profile3(url: str) -> None:
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not shutil.which(chrome) and not os.path.exists(chrome):
        webbrowser.open(url, new=2)
        return
    subprocess.Popen([chrome, "--profile-directory=Profile 3", url])

def ghi_log(m):
    try:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {m}\n")
    except Exception:
        pass

def bi_khoa():
    if not LOCK.exists(): return False
    try:
        return (time.time() - LOCK.stat().st_mtime) < 300
    except Exception:
        return False

def dat_khoa():
    try:
        LOCK.write_text(str(datetime.now()), encoding="utf-8")
    except Exception:
        pass

def nha_khoa():
    try:
        LOCK.unlink(missing_ok=True)
    except Exception:
        pass

def chuan_hoa(u):
    m = re.search(r"/reel/(\d+)", u or "")
    return f"https://www.facebook.com/reel/{m.group(1)}/" if m else ""

def clip_text():
    try:
        r = tkinter.Tk(); r.withdraw()
        t = r.clipboard_get(); r.destroy()
        return t or ""
    except Exception:
        return ""

def doc_vong():
    if not VONG.exists(): return []
    return [x.strip() for x in VONG.read_text(encoding="utf-8-sig").splitlines() if x.strip()]

def ghi_vong(arr):
    VONG.write_text("\r\n".join(arr) + ("\r\n" if arr else ""), encoding="utf-8")

def doc_state():
    if not STATE.exists(): return {"vi_tri": 0}
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        return {"vi_tri": 0}

def ghi_state(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")

def cmd_nap():
    nguon = []
    if HIST.exists():
        try:
            data = json.loads(HIST.read_text(encoding="utf-8-sig"))
            for x in data:
                u = chuan_hoa(x.get("url") or "")
                if u: nguon.append(u)
        except Exception as e:
            ghi_log(f"loi doc lich_su_reel.json: {e}")
    clip = clip_text()
    for line in clip.splitlines():
        u = chuan_hoa(line)
        if u: nguon.append(u)

    hien = doc_vong()
    da_co = set(hien)
    moi = []
    for u in nguon:
        if u in da_co: continue
        da_co.add(u); moi.append(u)
    if not moi:
        print(f"Khong co link moi. Tong: {len(hien)}")
        return
    ghi_vong(hien + moi)
    ghi_log(f"Nap {len(moi)} link vao reel_vong.txt (tong {len(hien)+len(moi)})")
    print(f"Da nap {len(moi)} link moi. Tong: {len(hien) + len(moi)}")

def cmd_mo():
    if bi_khoa():
        print("Bo qua: dang bi khoa (< 5 phut).")
        return
    dat_khoa()
    try:
        _cmd_mo_thuc()
    finally:
        nha_khoa()

def _cmd_mo_thuc():
    arr = doc_vong()
    if not arr:
        print("Danh sach vong rong.")
        return
    st = doc_state()
    i = int(st.get("vi_tri", 0)) % len(arr)
    url = arr[i]
    _open_url_profile3(url)
    st["vi_tri"] = (i + 1) % len(arr)
    st["lan_cuoi"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st["link_cuoi"] = url
    ghi_state(st)
    ghi_log(f"Mo vong [{i+1}/{len(arr)}]: {url}")
    print(f"Mo [{i+1}/{len(arr)}]: {url}")

def cmd_list():
    arr = doc_vong()
    st = doc_state()
    print(f"Tong link: {len(arr)} | Vi tri tiep theo: {st.get('vi_tri', 0)+1} | Lan cuoi: {st.get('lan_cuoi','-')}")
    for i, u in enumerate(arr[:30], 1):
        print(f"  {i}. {u}")
    if len(arr) > 30:
        print(f"  ... va {len(arr)-30} link nua.")

def main():
    cmd = (sys.argv[1].lower() if len(sys.argv) > 1 else "list")
    if cmd == "nap":
        cmd_nap()
    elif cmd == "mo":
        cmd_mo()
    else:
        cmd_list()

if __name__ == "__main__":
    main()