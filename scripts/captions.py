#!/usr/bin/env python3
"""字幕（SRT）を、1本を通して同じ見た目の透明な画像にする。ffmpeg で動画に重ねて使う。

文字を描く機能（drawtext、ass）が入っていない ffmpeg でも字幕を入れられるようにするための道具。

使い方:
  python3 captions.py 字幕.srt --size 1080x1920 --out 字幕画像
  python3 captions.py 字幕.srt --size 1920x1080 --out 字幕画像 --pos 0.88 --font-size 58

SRTの中で *語* と囲むと、その語だけ色が変わる。1本で1〜3か所まで。
行の頭に @横,縦 を付けると、その行だけ、その場所に置く。画面に出た物のすぐ横に、数字や名前を出す時に使う。
  @0.31,0.34 テルル          横31%、縦34%の所を中心に
  @0.31,0.34,104 128         最後の数字は文字の大きさ（書かなければ字幕と同じ）
同じ時刻に字幕も出すなら、物の横の文字は別のSRTに分け、2回動かして2枚重ねる。
終わると、動画に重ねるための ffmpeg の命令を表示する。
"""
import argparse
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow が要ります。macOSなら /usr/bin/python3 で試すか、"
             "python3 -m pip install --user pillow を使ってください。")

FONTS = [
    "/System/Library/Fonts/ヒラギノ角ゴシック W{w}.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "C:/Windows/Fonts/YuGothB.ttc",
]


def load_font(path, weight, size):
    import unicodedata
    tried = [path] if path else [f.format(w=weight) for f in FONTS]
    for f in tried:
        for form in ("NFC", "NFD"):
            try:
                return ImageFont.truetype(unicodedata.normalize(form, f), size)
            except OSError:
                pass
    sys.exit("日本語の書体が見つかりません。--font で書体のファイルを指定してください。")


def seconds(text):
    h, m, s = text.strip().replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def read_srt(path):
    out = []
    for block in re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8-sig").replace("\r", "").strip()):
        rows = [r for r in block.split("\n") if r.strip()]
        at = next((i for i, r in enumerate(rows) if "-->" in r), None)
        if at is None:
            continue
        a, b = rows[at].split("-->")
        text = rows[at + 1:]
        if text:
            out.append((seconds(a), seconds(b.split()[0]), text))
    out.sort(key=lambda c: c[0])
    return out


def place(line):
    """行の頭の @横,縦,大きさ を読む。付いていなければ None。"""
    m = re.match(r"@\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*(\d+))?\s+(\S.*)$", line)
    return (float(m[1]), float(m[2]), int(m[3]) if m[3] else None, m[4]) if m else None


def pieces(line):
    """*語* を色の変わる所として分ける。"""
    return [(p, i % 2 == 1) for i, p in enumerate(line.split("*")) if p]


def color(text):
    text = text.lstrip("#")
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("srt")
    ap.add_argument("--size", required=True, help="動画の大きさ。例 1080x1920")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pos", type=float, help="字幕の中心の高さ（0が上、1が下）")
    ap.add_argument("--font-size", type=int)
    ap.add_argument("--font", help="書体のファイル")
    ap.add_argument("--weight", type=int, default=7, help="ヒラギノの太さ 0〜9")
    ap.add_argument("--color", default="FFFFFF")
    ap.add_argument("--accent", default="FFD84A")
    ap.add_argument("--edge", type=int, help="縁取りの太さ")
    o = ap.parse_args()

    W, H = (int(x) for x in o.size.lower().split("x"))
    tall = H > W
    size = o.font_size or round(W * (.062 if tall else .032))
    edge = o.edge if o.edge is not None else max(2, round(size * .09))
    pos = o.pos if o.pos is not None else (.60 if tall else .88)
    room = W * (.80 if tall else .84)  # 縦は、右の操作ボタンと左の余白を避けた幅
    font = load_font(o.font, o.weight, size)
    caps = read_srt(o.srt)
    if not caps:
        sys.exit("字幕が1つも読めませんでした。SRTの形を確かめてください。")

    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    width = lambda line, f=font: sum(probe.textlength(p, font=f) for p, _ in pieces(line))
    fonts = {size: font}
    stop, warn, free = [], [], []
    for i, (a, b, text) in enumerate(caps):
        spots = [place(line) for line in text if line.startswith("@")]
        free.append([s for s in spots if s])
        for line, s in zip([x for x in text if x.startswith("@")], spots):
            if not s:
                stop.append(f"{a:.1f}秒「{line}」: 場所の書き方が違う。例: @0.31,0.34 テルル")
                continue
            z = s[2] or size
            fonts.setdefault(z, None)
            fonts[z] = fonts[z] or load_font(o.font, o.weight, z)
            half = width(s[3], fonts[z]) / 2
            if not (half <= s[0] * W <= W - half and z / 2 <= s[1] * H <= H - z / 2):
                stop.append(f"{a:.1f}秒「{s[3]}」: 画面からはみ出す。場所か大きさを直す")
        text = [line for line in text if not line.startswith("@")]
        caps[i] = (a, b, text)
        plain = "".join(text).replace("*", "") or "".join(s[3] for s in free[-1])
        n = len(re.sub(r"[\s、。,.!?！？「」『』…・]", "", plain))
        if b <= a:
            stop.append(f"{a:.1f}秒「{plain}」: 終わりの時刻が始まりより前")
            continue
        if i + 1 < len(caps) and b > caps[i + 1][0] + .001:
            stop.append(f"{a:.1f}秒「{plain}」: 次の字幕と重なっている")
        if len(text) > 2:
            stop.append(f"{a:.1f}秒「{plain}」: 3行以上ある。2枚に分ける")
        for line in text:
            if width(line) > room:
                fit = int(room / (width(line) / max(1, len(line.replace("*", "")))))
                stop.append(f"{a:.1f}秒「{line}」: 長すぎる。1行{fit}字くらいまで。文節で分ける")
        if text and n / (b - a) > 7:
            warn.append(f"{a:.1f}秒「{plain}」: 1秒に{n / (b - a):.1f}字。読み切れない。文末を削るか、長く出す")
    if stop:
        print("字幕を直してから、もう一度動かしてください（1枚だけ字を小さくすると、大きさがばらつくため止めた）。")
        print("\n".join(f"- {s}" for s in stop))
        sys.exit(1)

    out = Path(o.out)
    out.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(out / "blank.png")
    step, base, accent = round(size * 1.32), color(o.color), color(o.accent)
    seq, now, low, high = ["ffconcat version 1.0"], 0.0, 0, H
    for i, (a, b, text) in enumerate(caps, 1):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        top = H * pos - step * len(text) / 2
        if text:
            high, low = min(high, top), max(low, top + step * len(text))
        # 描く物: 文、左端、上端、書体、縁の太さ
        todo = [(line, (W - width(line)) / 2, top + step * k + (step - size) / 2, font, edge)
                for k, line in enumerate(text)]
        for sx, sy, z, line in free[i - 1]:
            z = z or size
            todo.append((line, sx * W - width(line, fonts[z]) / 2, sy * H - z / 2, fonts[z],
                         round(edge * z / size)))
        # 縁取りを先に全部描き、文字をあとから重ねる（となりの語の縁が文字にかぶらない）
        for layer in ("edge", "fill"):
            for line, x, y, f, line_edge in todo:
                for part, hot in pieces(line):
                    fill = accent if hot else base
                    if layer == "edge":
                        d.text((x, y), part, font=f, fill=(0, 0, 0, 255), stroke_width=line_edge,
                               stroke_fill=(0, 0, 0, 235))
                    else:
                        d.text((x, y), part, font=f, fill=fill)
                    x += probe.textlength(part, font=f)
        name = f"{i:04d}.png"
        im.save(out / name)
        if a > now + .001:
            seq += ["file blank.png", f"duration {a - now:.3f}"]
        seq += [f"file {name}", f"duration {b - a:.3f}"]
        now = b
    seq += ["file blank.png", "duration 1.000", "file blank.png"]
    (out / "captions.ffconcat").write_text("\n".join(seq) + "\n", encoding="utf-8")

    hot = sum("*" in "".join(t) + "".join(s[3] for s in f) for (_, _, t), f in zip(caps, free))
    if hot > max(3, len(caps) * .1):
        warn.append(f"色を変えた字幕が{hot}枚ある（全部で{len(caps)}枚）。多いと、どれも目立たない。1〜3枚に絞る")
    if tall and low and (high < H * .14 or low > H * .65):
        warn.append(f"字幕の高さが {high:.0f}〜{low:.0f}px。リール、Shorts、TikTokに同じ物を出すなら "
                    f"{H * .14:.0f}〜{H * .65:.0f}px に入れると、操作ボタンや説明文に隠れにくい")
    print(f"{len(caps)}枚の字幕を作った: {out}（文字の大きさ {size}px で統一）")
    for w in warn:
        print("- 見直す:", w)
    print("\n動画に重ねる:\n"
          f"ffmpeg -y -i 元.mp4 -f concat -safe 0 -i '{out}/captions.ffconcat' -filter_complex "
          "\"[1:v]format=rgba[c];[0:v][c]overlay=0:0:eof_action=pass,format=yuv420p[v]\" "
          "-map \"[v]\" -map 0:a? -c:v libx264 -crf 18 -preset medium -c:a copy -movflags +faststart 字幕入り.mp4")


if __name__ == "__main__":
    main()
