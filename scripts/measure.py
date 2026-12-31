#!/usr/bin/env python3
"""動画ファイルを測り、離脱しやすい所の目印とコマの一覧を出す。どの編集ソフトで作った動画でも使える。

使い方:
  python3 measure.py 動画.mp4                       # 動画の横に「動画_測定」フォルダを作る
  python3 measure.py 動画.mp4 --out 測定 --peak 28.7 # 山場の時刻を渡すと、直前に静かな間があるかも見る
  python3 measure.py 動画.mp4 --learn "題名" --views "12万" --result 伸びた --source "自分の動画"
                                                    # 測った数字を references/learned.md に書き足す

必要な物: ffmpeg と ffprobe、Python の numpy と Pillow。
数字は「見に行く場所」を教えるだけ。良し悪しは、できた画像を開いて目で決める。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("numpy と Pillow が要ります。macOSなら /usr/bin/python3 で試すか、"
             "python3 -m pip install --user numpy pillow を使ってください。")

FPS = 10  # 測るときのコマ数。observed.md の実測と同じ
# observed.md の実測の幅（2026-12-31）。合わせに行く目標ではなく、外れ方を見るための物差し
REF = {
    "縦": {"avg": "1.2〜4.1", "spread": "0.34〜1.41", "first": "0.1〜4.6", "chg": "18〜77"},
    "横": {"avg": "1.4〜15", "spread": "0.7〜1.4", "first": "0.9〜10.9", "chg": "31〜60"},
}


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    if r.returncode:
        sys.exit(f"読めない動画です: {path}\n{r.stderr.decode(errors='replace')[:300]}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"
              and not s.get("disposition", {}).get("attached_pic")), None)
    if not v:
        sys.exit("映像が入っていないファイルです。")
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []):
        rot = int(sd.get("rotation", 0)) or rot
    if abs(rot) % 180 == 90:
        w, h = h, w
    dur = float(v.get("duration") or d["format"].get("duration") or 0)
    if dur <= 0:
        sys.exit("長さが分からない動画です。")
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den) if float(den) else 0
    return {"w": w, "h": h, "dur": dur, "fps": fps,
            "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def clock(t):
    t = max(0.0, float(t))
    return f"{int(t // 60)}:{t % 60:04.1f}"


def compare(frames, code, gap):
    """gap コマ離れた2枚の違い。(時刻、平均の差、はっきり変わった割合、色の配分の差) を並べて返す。"""
    n, px, out = len(frames), frames.shape[1], []
    for i in range(gap, n, 500):
        j = min(n, i + 500)
        d = np.abs(frames[i:j].astype(np.int16) - frames[i - gap:j - gap])
        shift = np.arange(j - i)[:, None] * 64
        h = [np.bincount((c + shift).ravel(), minlength=64 * (j - i)).reshape(-1, 64) / px
             for c in (code[i:j], code[i - gap:j - gap])]
        out += zip((np.arange(i, j) / FPS).tolist(), d.mean(axis=(1, 2)).tolist(),
                   (d > 25).mean(axis=(1, 2)).tolist(), (np.abs(h[0] - h[1]).sum(axis=1) / 2).tolist())
    return out


def scan(path, info, thumb, every):
    """1回の読み込みで、変化を測るための小さなコマと、一覧に使うコマを取り出す。"""
    W, H = (27, 48) if info["h"] > info["w"] else (48, 27)
    tw, th = thumb
    files = []
    for _ in range(2):
        t = tempfile.NamedTemporaryFile(suffix=".raw", delete=False)
        t.close()
        files.append(t.name)
    graph = (f"[0:v]fps={FPS},scale={tw}:{th}:flags=area,split=2[a][b];"
             f"[a]scale={W}:{H}:flags=area,format=rgb24[f];[b]fps=1/{every:.6f}:round=up,format=rgb24[t]")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-filter_complex", graph,
         "-map", "[f]", "-f", "rawvideo", files[0], "-map", "[t]", "-f", "rawvideo", files[1]])
    small, big = (np.fromfile(f, np.uint8) for f in files)
    for f in files:
        os.unlink(f)
    n = len(small) // (W * H * 3)
    small = small[:n * W * H * 3].reshape(n, W * H, 3)
    soft = find_soft(small, W, H)
    dark = float(small[0].mean()) if n else 0
    # 上下に帯がある縦動画などは、動いている所だけで比べる（帯まで入れると切り替えを数え落とす）
    moving = small[::3].astype(np.float32).std(axis=0).max(axis=1) > 6
    share = float(moving.mean())
    if .08 < share < .85:
        small = small[:, moving]
    code = (small >> 6).astype(np.int64)
    code = code[:, :, 0] * 16 + code[:, :, 1] * 4 + code[:, :, 2]
    rows = compare(small, code, 1)      # となりのコマとの違い（ぱっと替わる所）
    apart = compare(small, code, FPS)   # 1秒離れたコマとの違い（溶けるように替わる所）
    m = len(big) // (tw * th * 3)
    big = big[:m * tw * th * 3].reshape(m, th, tw, 3)
    return rows, apart, soft, dark, [(k * every, big[k]) for k in range(m)], share


def find(rows):
    """画面が切り替わった時刻と、同じ画面の中で何かが変わった時刻を分けて返す。"""
    s = [r[1] for r in rows]
    cuts, small, k = [], [], 10
    for i, (t, mean, share, hist) in enumerate(rows):
        near = s[max(0, i - k):i] + s[i + 1:i + 1 + k]
        m = sorted(near)[len(near) // 2] if near else 0
        cut = ((share >= .28 and mean >= 12 and hist >= .18 and mean >= 2.2 * m)
               or (share >= .55 and mean >= 30 and mean >= 1.8 * m)
               or (hist >= .45 and share >= .3 and mean >= 1.6 * m))
        if cut:
            if not cuts or t - cuts[-1] >= .25:
                cuts.append(t)
        elif share >= .02 and mean >= 3 * m + .6:
            if not small or t - small[-1] >= .3:
                small.append(t)
    return cuts, small


def find_slow(apart, known):
    """溶けるように、1秒ほどかけて別の画面に替わる所。ぱっと替わる所は数えない。"""
    if not apart:
        return []
    mean = np.array([r[1] for r in apart])
    out = []
    for i, (t, m, share, hist) in enumerate(apart):
        if share < .28 or m < 12 or hist < .18 or m < mean[max(0, i - 8):i + 9].max():
            continue
        far = np.concatenate([mean[max(0, i - 50):max(0, i - 14)], mean[i + 15:i + 51]])
        if len(far) and m < 1.8 * np.median(far):
            continue
        middle = t - .5
        if all(abs(middle - k) > .8 for k in known) and (not out or middle - out[-1] >= 1):
            out.append(middle)
    return out


def find_soft(frames, W, H):
    """ゆっくり浮かび上がって、そのまま残る物（札、数字、図の部品）。動き続ける物は数えない。"""
    keep = np.ones(W * H, bool)
    if W > H:
        keep[W * int(H * .8):] = False   # 横の動画の下の端は字幕なので外す
    x, n, k, g = frames[:, keep].astype(np.int16), len(frames), 6, 3
    score = np.zeros(n, np.float32)
    for i in range(0, n, 400):
        t = np.arange(max(i, k + g), min(n - k - g, i + 400))
        if not len(t):
            continue
        a, b = (np.stack([x[t + side * (g + j)] for j in range(k)]) for side in (-1, 1))
        calm = (np.ptp(a, axis=0).max(axis=2) < 16) & (np.ptp(b, axis=0).max(axis=2) < 16)
        step = np.abs(b.mean(axis=0) - a.mean(axis=0)).max(axis=2) > 24
        score[t] = (calm & step).mean(axis=1)
    out = []
    for i in np.flatnonzero(score >= .006):
        around = np.concatenate([score[max(0, i - 25):max(0, i - 6)], score[i + 7:i + 26]])
        moving = len(around) and score[i] < 3 * np.median(around) + .003   # カメラが動き続けている所
        if not moving and score[i] >= score[max(0, i - 5):i + 6].max() and (not out or i / FPS - out[-1] >= .6):
            out.append(float(i / FPS))
    return out


def gaps(points, a, b):
    p = [a] + sorted(t for t in points if a < t < b) + [b]
    return [(p[i], p[i + 1]) for i in range(len(p) - 1)]


def stats(cuts, small, a, b):
    shots = [y - x for x, y in gaps(cuts, a, b)]
    avg = sum(shots) / len(shots)
    sd = (sum((x - avg) ** 2 for x in shots) / len(shots)) ** .5
    n = sum(a < t < b for t in cuts) + sum(a < t < b for t in small)
    return {"cuts": len(shots) - 1, "avg": avg, "spread": sd / avg if avg else 0,
            "longest": max(shots), "chg": n / (b - a) * 60 if b > a else 0}


def still_runs(rows, least=2.0, limit=.3):
    """まったく動いていない所。ゆっくりした寄りも動きなので、ここには入らない。"""
    out, start = [], None
    for t, mean, _, _ in rows + [(rows[-1][0] + .1, 99, 1, 1)]:
        if mean < limit:
            start = t - 1 / FPS if start is None else start
        elif start is not None:
            if t - start >= least:
                out.append((start, t))
            start = None
    return out


def volume(path):
    """0.05秒ごとの音の大きさ（dB）。"""
    r = run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000",
             "-f", "s16le", "-"])
    x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
    n = len(x) // 800
    if n < 10:
        return None
    return 20 * np.log10(np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(axis=1) + 1e-12))


def loudness(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn",
             "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = r.stderr.decode(errors="replace").rsplit("Summary:", 1)[-1]
    got = [re.search(p, tail) for p in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
    return [float(m.group(1)) if m else None for m in got]


def runs_below(db, limit, least):
    out, start = [], None
    for i, v in enumerate(list(db) + [99]):
        if v < limit:
            start = i if start is None else start
        elif start is not None:
            if (i - start) * .05 >= least:
                out.append((start * .05, i * .05))
            start = None
    return out


def font(size):
    for f in ("/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(frames, columns, out):
    if not frames:
        return
    h, w = frames[0][1].shape[:2]
    rows = -(-len(frames) // columns)
    im = Image.new("RGB", (columns * w, rows * (h + 18)), "white")
    d, f = ImageDraw.Draw(im), font(14)
    for i, (t, a) in enumerate(frames):
        x, y = i % columns * w, i // columns * (h + 18)
        im.paste(Image.fromarray(a), (x, y + 18))
        d.text((x + 3, y + 1), clock(t), fill="black", font=f)
    im.save(out, quality=88)


def grab(path, start, length, every, thumb):
    tw, th = thumb
    r = run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", str(path),
             "-vf", f"fps=1/{every}:round=up,scale={tw}:{th}:flags=area,format=rgb24", "-f", "rawvideo", "-"])
    raw = np.frombuffer(r.stdout, np.uint8)
    n = len(raw) // (tw * th * 3)
    a = raw[:n * tw * th * 3].reshape(n, th, tw, 3)
    return [(start + k * every, a[k]) for k in range(n)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", help="結果を入れるフォルダ")
    ap.add_argument("--peak", type=float, help="山場の時刻（秒）")
    ap.add_argument("--learn", metavar="題名", help="測った数字を learned.md に書き足す")
    ap.add_argument("--views", default="", help="再生数")
    ap.add_argument("--result", default="", help="伸びた / ふつう / 伸びなかった")
    ap.add_argument("--source", default="", help="どこの動画か")
    o = ap.parse_args()

    path = Path(o.video)
    if not path.is_file():
        sys.exit(f"見つかりません: {path}")
    info = probe(path)
    dur, tall = info["dur"], info["h"] > info["w"]
    out = Path(o.out) if o.out else path.with_name(path.stem + "_測定")
    if Path(__file__).resolve().parent.parent in [out.resolve(), *out.resolve().parents]:
        sys.exit("スキルのフォルダの中には書き出せません。--out に、作業フォルダの場所を書いてください。")
    out.mkdir(parents=True, exist_ok=True)

    long_side = 256
    thumb = ((int(long_side * info["w"] / info["h"]) // 2 * 2, long_side) if tall
             else (long_side, int(long_side * info["h"] / info["w"]) // 2 * 2))
    columns = 10 if tall else 6
    tail_from = max(0, dur - 10)
    with ThreadPoolExecutor() as pool:  # 同じ動画を別々に読む作業を、同時に進める
        jobs = [pool.submit(scan, path, info, thumb, max(dur / 48, .5)),
                pool.submit(grab, path, 0, min(10, dur), .5, thumb),
                pool.submit(grab, path, 10, max(.1, min(20, dur - 10)), 2, thumb),
                pool.submit(grab, path, tail_from, dur - tail_from, .5, thumb)]
        sound = [pool.submit(volume, path), pool.submit(loudness, path)] if info["audio"] else None
        (rows, apart, soft, dark, whole, share), head, more, tail = (j.result() for j in jobs)
        db, (lufs, peak) = (sound[0].result(), sound[1].result()) if sound else (None, (None, None))
    if len(rows) < 5:
        sys.exit("短すぎて測れません。")
    cuts, small = find(rows)
    slow = find_slow(apart, cuts)
    known = cuts + small + slow
    soft = [t for t in soft if all(abs(t - k) > .6 for k in known)]
    all_ = sorted(known + soft)
    st = stats(cuts, small, 0, dur)
    sheet(whole, columns, out / "全体.jpg")
    sheet(head + (more if dur > 14 else []), columns, out / "冒頭.jpg")
    sheet(tail + head[:1], columns, out / "終わり.jpg")

    look = []  # 見に行く場所
    early = [t for t in all_ if t <= 3]
    if dark < 12:
        look.append("1コマ目が、ほぼ真っ黒。縦の動画は1コマ目から、長い動画もすぐに、約束の物を見せられないか考える")
    if not early:
        look.append("最初の3秒に、画面の変化が見つからない。冒頭.jpg で、止まった絵から始まっていないか見る")
    limit = 6 if tall else 12
    for a, b in sorted((g for g in gaps(all_, 0, dur) if g[1] - g[0] > limit),
                       key=lambda g: g[0] - g[1])[:4]:
        look.append(f"{clock(a)}〜{clock(b)}（{b - a:.1f}秒）大きく替わる物が見つからない。話だけが進んでいないか見る")
    for a, b in still_runs(rows)[:4]:
        look.append(f"{clock(a)}〜{clock(b)}（{b - a:.1f}秒）画面が完全に止まっている。わざと止めた所でなければ直す")
    if st["cuts"] >= 8 and st["spread"] < .3:
        look.append(f"切る間隔がそろいすぎている（ばらつき {st['spread']:.2f}。実測では0.34が最小）。"
                    "話の区切りではなく秒数で切っていないか見る")
    if dur >= 60:
        a, b = stats(cuts, small, 0, dur / 2)["chg"], stats(cuts, small, dur / 2, dur)["chg"]
        if a and b < a * .5:
            look.append(f"後半で、新しい物が出る回数が半分以下に減る（前半 {a:.0f}回/分 → 後半 {b:.0f}回/分）。"
                        "冒頭だけに手をかけていないか見る")

    quiet = []
    if db is None:
        look.append("音が入っていない")
    else:
        loud = db[db > -50]
        heard = np.flatnonzero(db > -45)
        first_sound = float(heard[0]) * .05 if len(heard) else None
        quiet = runs_below(db, (float(np.median(loud)) if len(loud) else -99) - 10, .3)
        dead = [g for g in runs_below(db, -50, 1.5) if g[1] < dur - .5]
        if dead:
            look.append("1.5秒以上の無音: " + "、".join(f"{clock(a)}（{b - a:.1f}秒）" for a, b in dead[:6])
                        + (f"、ほか{len(dead) - 6}か所" if len(dead) > 6 else "")
                        + "。わざと置いた間か、詰め忘れかを決める")
        if first_sound is not None and first_sound > .5:
            look.append(f"最初の音が鳴るのは {first_sound:.1f}秒。その前の静けさに、待つ理由があるか見る")
        hush = runs_below(db, -50, .3)
        if len(hush) >= max(5, dur / 20):
            look.append(f"声の間が完全な無音になる所が {len(hush)}か所。曲や、その場の音が入っていないように見える。わざとか確かめる")
        if dur >= 20 and not quiet:
            look.append("音が小さくなる所が一度もない。曲が同じ音量で鳴り続けていないか。山場の直前で曲を止めると目立つ")
        if lufs is not None and not -17 <= lufs <= -11:
            look.append(f"全体の音量が {lufs:.1f} LUFS。-14 前後にそろえると、前後の動画と差が出にくい")
        if peak is not None and peak > -.3:
            look.append(f"音の最大が {peak:.1f} dBFS。割れて聞こえるおそれがある。-1 以下に下げる")
    if o.peak is not None:
        p = o.peak
        cut_near = [t for t in all_ if abs(t - p) <= 1]
        drop = [g for g in quiet if g[0] < p and g[1] > p - 3]
        look.append(f"山場 {clock(p)}: 前後1秒の画面の変化 {len(cut_near)}回、直前3秒の静かな間 "
                    + (f"あり（{clock(drop[-1][0])}〜{clock(drop[-1][1])}）" if drop else
                       "なし（声が続いたまま曲だけ止めた所は、この測り方では分からない）"))

    kind = "縦" if tall else "横"
    ref = REF[kind]
    first = cuts[0] if cuts else None
    ten = min(10, dur)
    lines = [
        f"# 測定: {path.name}", "",
        f"{dur:.1f}秒 / {info['w']}×{info['h']} / {info['fps']:.0f}fps", "",
        f"| 項目 | この動画 | 参考: 実測した{kind}の動画の幅 |", "|---|---:|---:|",
        f"| 切り替えの回数 | {st['cuts']} | |",
        f"| 1カットの長さ（平均、秒） | {st['avg']:.1f} | {ref['avg']} |",
        f"| 長さのばらつき（小さいほど等間隔） | {st['spread']:.2f} | {ref['spread']} |",
        f"| いちばん長いカット（秒） | {st['longest']:.1f} | |",
        f"| 最初の切り替え（秒） | {'なし' if first is None else format(first, '.1f')} | {ref['first']} |",
        f"| 新しい物が出る回数（1分あたり） | {st['chg']:.0f} | {ref['chg']} |",
        f"| 溶けるように替わる回数（上の数には入れていない） | {len(slow)} | |",
        f"| ゆっくり浮かび上がる物（上の数には入れていない） | {len(soft)} | |",
        f"| 最初の3秒 / 10秒の変化 | {len(early)}回 / {sum(t <= ten for t in all_)}回 | |",
    ]
    if db is not None:
        lines += [f"| 音量（LUFS）/ 最大（dBFS） | {lufs} / {peak} | |",
                  f"| 最初の音が鳴る時刻（秒） | {'なし' if first_sound is None else format(first_sound, '.1f')} | |",
                  f"| 音が静かになる所（言葉の間も入る） | {len(quiet)}か所 | |"]
    if share < .85:
        lines += ["", f"動いているのは画面の{share * 100:.0f}%。残りは動かない帯なので、動いている所だけで数えた。"]
    lines += ["", "参考の幅には、伸びた動画も伸びなかった動画も入っている。速さでは伸びたかどうかを分けられなかったので、"
              "数字を幅に合わせるためだけに編集を変えない。"
              + ("" if tall else "横の動画の幅は、数本の一部だけを測った物なので、縦より弱い目安。")
              + "「新しい物が出る回数」は、ぱっと替わる物だけを数えている。ゆっくり浮かび上がる物が多い動画は、少なめに出る。",
              "", "## 見に行く場所", ""]
    lines += [f"- {x}" for x in look] or ["- 目印になる所はなかった"]
    if any("大きく替わる物" in x for x in look):
        lines += ["", "「大きく替わる物」には、カメラのゆっくりした動き、横の動画の字幕、とても小さな変化を数えていない。似た絵どうしの切り替えも、数え落とすことがある。3Dのカメラが動き続ける場面は、見に行って問題なければそのままでよい。"]
    lines += ["", "## 画像で確かめる", "",
              "- `冒頭.jpg`: 音なしで、題名の約束が3秒以内に見えるか。誰が何をしている所か分かるか",
              "- `全体.jpg`: 続けて4枚以上、同じに見える所はないか。山場が一目で分かるか",
              "- `終わり.jpg`: 答えを見せたらすぐ終わっているか。いちばん後ろの1枚は最初のコマ（つながるかを見る）", ""]
    (out / "測定.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "測定.json").write_text(json.dumps({
        "file": str(path), "duration": dur, "cut_times": [round(t, 1) for t in cuts],
        "change_times": [round(t, 1) for t in small], "slow_times": [round(t, 1) for t in slow],
        "soft_times": [round(t, 1) for t in soft],
        "quiet": [[round(a, 2), round(b, 2)] for a, b in quiet],
        **{k: round(v, 3) for k, v in st.items()},
        "lufs": lufs, "peak_dbfs": peak, "moving_area": round(share, 2)}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print("\n".join(lines))
    print(f"保存した所: {out}")

    if o.learn:
        note = Path(__file__).resolve().parent.parent / "references" / "learned.md"
        if not note.exists():
            note.write_text(note.with_name("learned.template.md").read_text(encoding="utf-8"), encoding="utf-8")
        block = (f"\n### {o.learn}\n\n"
                 f"- 記録した日: {date.today()} / 出どころ: {o.source or '（書く）'} / 再生: {o.views or '（書く）'}"
                 f" / 結果: {o.result or '（書く）'}\n"
                 f"- 測定: {dur:.0f}秒、切り替え{st['cuts']}回、平均{st['avg']:.1f}秒、ばらつき{st['spread']:.2f}、"
                 f"最初の切り替え{'なし' if first is None else format(first, '.1f') + '秒'}、変化{st['chg']:.0f}回/分"
                 f"、溶ける切り替え{len(slow)}回、浮かび上がる物{len(soft)}回\n"
                 "- 最初の3秒に見える物:\n- 続きが見たくなる仕掛け（時刻つき）:\n- 山場と、そこで変えた扱い:\n"
                 "- 終わり方:\n- ほかの動画でも使えること（1文）:\n")
        with note.open("a", encoding="utf-8") as f:
            f.write(block)
        print(f"書き足した所: {note}（空いている行は、画像を見て埋める）")


if __name__ == "__main__":
    main()
