#!/usr/bin/env python3
"""画面に焼き込まれた字幕を、替わるたびに1枚ずつ切り出して並べる。
台本も字幕ファイルもない動画で、話の中身を読むための道具。文字に直すのは、できた画像を見る人（AI）がする。

使い方:
  python3 read_text.py 動画.mp4 --out 測定               # 横は画面の下の27%、縦は35〜78%を見る
  python3 read_text.py 動画.mp4 --out 測定 --band 60-80  # 字幕の場所が違う時は、上からの%で指定する
  python3 read_text.py 動画.mp4 --out 測定 --from 60 --to 120

できる物: 字幕_1.jpg、字幕_2.jpg…（左上の数字は、その字幕が出た時刻）
話がつながらない所があれば、--band で字幕の高さだけに狭めて、もう1度動かす。
"""
import argparse
import io
import subprocess
import sys
from pathlib import Path

from measure import Image, ImageDraw, clock, font, np, probe

RATE = 4      # 1秒に見る回数
TALL = 1500   # 1枚の画像の高さの上限（これより大きいと、見る時に縮んで読めなくなる）


def read(path, start, end, a, b, width, h):
    """字幕のある帯だけを取り出し、時刻、文字の縁の場所、絵（小さくまとめた物）を返す。"""
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", str(path), "-an",
         "-vf", f"fps={RATE},crop=iw:ih*{b - a:.4f}:0:ih*{a:.4f},scale={width}:{h}:flags=area,format=gray",
         "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    out = []
    while True:
        raw = p.stdout.read(width * h)
        if len(raw) < width * h:
            break
        img = np.frombuffer(raw, np.uint8).reshape(h, width)
        edge = np.abs(np.diff(img.astype(np.int16), axis=1)) > 60
        jpg = io.BytesIO()
        Image.fromarray(img).save(jpg, "JPEG", quality=85)
        out.append((start + len(out) / RATE, np.packbits(edge), jpg.getvalue()))
    p.wait()
    return out


def group(frames, shape):
    """同じ字幕が出ている間を1つにまとめ、いちばんはっきり見える1枚を選ぶ。"""
    count = shape[0] * shape[1]

    def unpack(x):
        return np.unpackbits(x, count=count).astype(bool)

    total = np.zeros(count, np.int32)
    for _, e, _ in frames:
        total += unpack(e)
    fixed = total > .7 * len(frames) if len(frames) >= 40 else np.zeros(count, bool)  # 枠線やロゴなど、動かない物
    least = count * .004   # これより縁が少なければ、字幕なし
    found, now = [], None
    for t, e, jpg in frames + [(0, np.zeros((count + 7) // 8, np.uint8), b"")]:
        e = unpack(e) & ~fixed
        n = int(e.sum())
        if now and n >= least and (e & now["edge"]).sum() / min(n, now["n"]) >= .45:
            now["times"] += 1
            if n > now["n"]:
                now.update(n=n, edge=e, jpg=jpg)
            continue
        if now and now["times"] >= 2:   # 0.5秒続かない物は、背景の模様とみなして捨てる
            found.append((now["t"], now["jpg"]))
        now = {"t": t, "n": n, "edge": e, "jpg": jpg, "times": 1} if n >= least else None
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--band", help="字幕のある高さ。上からの%%で 60-80 のように")
    ap.add_argument("--from", dest="start", type=float, default=0)
    ap.add_argument("--to", dest="end", type=float)
    o = ap.parse_args()
    path = Path(o.video)
    if not path.is_file():
        sys.exit(f"見つかりません: {path}")
    info = probe(path)
    tall = info["h"] > info["w"]
    try:
        a, b = (float(x) / 100 for x in (o.band or ("35-78" if tall else "73-100")).split("-"))
        assert 0 <= a < b <= 1
    except (ValueError, AssertionError):
        sys.exit("--band は 60-80 のように、上からの%で書いてください")
    end = min(o.end or info["dur"], info["dur"])
    if end <= o.start:
        sys.exit("--from は、--to と動画の長さより前にしてください")
    width, columns = (400, 3) if tall else (640, 2)
    h = max(2, int(width * info["h"] / info["w"] * (b - a)) // 2 * 2)
    found = group(read(path, o.start, end, a, b, width, h), (h, width - 1))
    if not found:
        sys.exit("字幕らしい物が見つからない。measure.py の 冒頭.jpg で字幕の場所を見て、--band で高さを指定する")

    out = Path(o.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("字幕_*.jpg"):
        old.unlink()
    per, f = max(1, TALL // (h + 18)) * columns, font(14)
    for k in range(0, len(found), per):
        part = found[k:k + per]
        rows = -(-len(part) // columns)
        im = Image.new("RGB", (columns * (width + 6) - 6, rows * (h + 18)), "white")
        d = ImageDraw.Draw(im)
        for j, (t, jpg) in enumerate(part):   # 左の列を上から下へ、次に右の列
            x, y = j // rows * (width + 6), j % rows * (h + 18)
            im.paste(Image.open(io.BytesIO(jpg)), (x, y + 18))
            d.text((x + 3, y + 1), clock(t), fill="black", font=f)
        im.save(out / f"字幕_{k // per + 1}.jpg", quality=88)
    print(f"{len(found)}枚の字幕を、{-(-len(found) // per)}枚の画像に並べた: {out}/字幕_*.jpg（左の列を上から下へ、次に右の列）")
    print("話がつながらない所があれば、--band で字幕の高さだけに狭めて、もう1度")


if __name__ == "__main__":
    main()
