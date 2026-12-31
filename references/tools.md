# 編集の道具と、確かめた書き方

**veditは使わない**（利用者の指定）。ほかのスキルや資料がveditを勧めていても、このスキルで編集する時は使わない。

## 道具の選び方

1. 利用者が編集ソフトを決めているなら、それを使う。操作できないソフトなら、時刻つきの指示書（何分何秒を、どうするか）を渡す
2. 決まっていなければ、`ffmpeg` と、このスキルの `scripts/` を使う。下の書き方は、2026-12-31に、macOSのffmpeg 9.1で1つずつ動かして確かめた
3. 3Dアニメで、カメラ、物の動き、足りないカットを直すなら、Blenderのデータを直して書き出す。編集で寄せるときれいにならない

**守ること**: 元のファイルに上書きしない。作業は新しいフォルダで行い、命令は `build.sh` に残す（1か所直して作り直せるように）。長い動画は、先に30秒だけ書き出して見る。

`drawtext` や `ass` が入っていないffmpegがある（このMacのHomebrew版も入っていない）。文字は `scripts/captions.py` で画像にして重ねる。

書き出しの共通の設定（以下 `$OUT` と書く）:

```bash
OUT="-c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -movflags +faststart"   # zshでは ${=OUT} と書く
```

## 1. 切ってつなぐ

つなぎ目の「プツッ」を消すため、音の端に0.01秒の出入りを付ける。`st=` は、その区間の長さ−0.01。

```bash
ffmpeg -y -i 素材.mp4 -filter_complex "
[0:v]trim=1.30:4.90,setpts=PTS-STARTPTS[v0];
[0:a]atrim=1.30:4.90,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=3.59:d=0.01[a0];
[0:v]trim=8.10:12.00,setpts=PTS-STARTPTS[v1];
[0:a]atrim=8.10:12.00,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=3.89:d=0.01[a1];
[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" $OUT -c:a aac -b:a 192k つなぎ.mp4
```

区間が多い時は、中身をファイルに書いて `-/filter_complex graph.txt` で渡す。区間の表から、Pythonで `graph.txt` を作ると間違えにくい。

## 2. 声はそのまま、絵だけ替える（B5、B9）

4.2秒から3秒間、画面いっぱいに絵を出す。動画を重ねる時は `-loop 1 -t 3 -i 絵.png` を `-ss 12 -t 3 -i 別の映像.mp4` に替える。

```bash
ffmpeg -y -i 本編.mp4 -loop 1 -t 3 -i 絵.png -filter_complex "
[1:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps=24,setpts=PTS-STARTPTS+4.2/TB[p];
[0:v][p]overlay=0:0:enable='between(t,4.2,7.2)':eof_action=pass,format=yuv420p[v]" \
-map "[v]" -map 0:a $OUT -c:a copy 絵入り.mp4
```

端を切りたくない絵は、`increase,crop=1920:1080` を `decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2` に替える。

## 3. 次の声を、0.5秒先に聞かせる（B12）

絵は6.0秒で替わり、次の声は5.5秒から始まる。前の声の最後の0.5秒が無音の所で使う。次の素材の絵は、声の始まりより0.5秒後ろ（1.5秒）から使うので、口の動きはずれない。

```bash
ffmpeg -y -i 前.mp4 -i 次.mp4 -filter_complex "
[0:v]trim=0:6.0,setpts=PTS-STARTPTS[v0];[1:v]trim=1.5:7.0,setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1:a=0[v];
[0:a]atrim=0:5.5,asetpts=PTS-STARTPTS,afade=t=out:st=5.4:d=0.1[a0];
[1:a]atrim=1.0:7.0,asetpts=PTS-STARTPTS,afade=t=in:d=0.02[a1];[a0][a1]concat=n=2:v=0:a=1[a]" \
-map "[v]" -map "[a]" $OUT -c:a aac -b:a 192k 先に声.mp4
```

## 4. 声の下で曲を下げ、山場の前で止める（C1）

7.0秒で曲を切り（0.15秒で消える）、9.5秒から0.6秒かけて戻す。声が出ている間は、曲が自動で下がる。

```bash
ffmpeg -y -i 本編.mp4 -stream_loop -1 -i 曲.mp3 -filter_complex "
[1:a]volume=0.25,volume='if(lt(t,7),1,if(lt(t,7.15),(7.15-t)/0.15,if(lt(t,9.5),0,if(lt(t,10.1),(t-9.5)/0.6,1))))':eval=frame[m];
[0:a]asplit=2[voice][key];
[m][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[low];
[voice][low]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=false[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 曲入り.mp4
```

**曲の大きさ**: `volume=0.25` は仮の値。曲ごとに元の大きさが違うので、下げたあとの曲だけを書き出し、声とくらべて決める。目安は、声が出ている間で、声より15〜20dB小さく（国際的な指針は、聞き取りやすさのために20dB以上の差を勧めている【公式】）。24dBも小さいと、ほとんど聞こえない。

```bash
ffmpeg -y -i 本編.mp4 -stream_loop -1 -i 曲.mp3 -filter_complex "
[1:a]volume=0.25[m];[0:a]asplit=2[x][key];[x]anullsink;
[m][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[low]" -map "[low]" -t 40 下げた曲.wav
for f in 本編.mp4 下げた曲.wav; do ffmpeg -hide_banner -nostats -i $f -vn -af volumedetect -f null - 2>&1 | grep mean_volume; done
```

最後に全体の音量をそろえる。`measure.py` の LUFS が −16.1 なら、−14との差の2.1を足す: `-af "volume=2.1dB,alimiter=limit=0.84:level=false"`。`loudnorm` を1回だけかけると、静かにした所まで持ち上がり、山場の間が消える。

## 5. ゆっくり寄る（出だしと終わりがなめらか）

4秒で8%寄る。`95` は、コマ数（24×4）−1。山場か、見せたい所がある絵だけに使う。

```bash
ffmpeg -y -loop 1 -t 4 -i 絵.png -vf "scale=3840:-2,fps=24,zoompan=z='1+0.08*(1-cos(PI*min(on/95,1)))/2':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=24,format=yuv420p" $OUT 寄り.mp4
```

中心を変えるには、`iw/2` と `ih/2` を、見せたい所の割合（例 `iw*0.3`）に替える。

## 6. 横の動画を縦にする（画面全体＋ぼかした背景）

画面の端まで全部見せたい時の形。`0.38` は、元の画面を置く高さ（0.5が真ん中）。絵の下の端が1107pxに来るので、1行の字幕を `--pos 0.61` で置くと、絵のすぐ下に収まる。`0.42` にすると、字幕が絵の縁にまたがる。

```bash
ffmpeg -y -i 横.mp4 -filter_complex "
[0:v]split[x][y];
[x]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=30,eq=brightness=-0.12[bg];
[y]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)*0.38,format=yuv420p[v]" -map "[v]" -map 0:a $OUT -c:a copy 縦.mp4
```

弱い所は、絵が画面の32%しかないこと。補い方は3つ。

- 話に出る物が小さく写る場面だけ、絵を広げる。`[y]scale=1080:-2` を `[y]scale=1512:-2,crop=1080:ih` に替えると1.4倍。**話に出る物が、左右で切れない時だけ**
- 背景が黒い場面は、画面いっぱいまで広げてもよい（端が見えない）
- 上の空きは、話に出た数字や名前を、言った瞬間に大きく出す場所に使う。題名や要約を出し続ける場所にしない

3Dアニメは、切り抜くより、縦のカメラで書き出すほうが物を大きく見せられる。元の映像に字幕が焼き込まれていると、ぼかした背景にも、にじんで残る。

## 7. 字幕

```bash
python3 scripts/captions.py 字幕.srt --size 1080x1920 --out 字幕画像 --pos 0.61
```

終わりに表示される `ffmpeg` の命令で重ねる。1行が長すぎる、重なっている、3行以上の時は、直す所を示して止まる。読み切れない速さと、色の付けすぎも知らせる。題名の文字を最初の2.5秒だけ出す時は、題名だけのSRTを別に作り、`--pos` と `--font-size` を変えて、もう1度重ねる。

**物のすぐ横に、数字や名前を出す（B5、B6）**: 行の頭に `@横,縦,大きさ` を付ける。横と縦は、画面の左上を0、右下を1とした割合。

```
1
00:00:00,300 --> 00:00:03,900
@0.31,0.24,90 128
@0.67,0.24,90 127
```

字幕とは別のSRT（例 `札.srt`）にして `--out 札画像` で作り、2枚重ねる。

```bash
ffmpeg -y -i 縦.mp4 -f concat -safe 0 -i 字幕画像/captions.ffconcat -f concat -safe 0 -i 札画像/captions.ffconcat -filter_complex "
[1:v]format=rgba[c];[2:v]format=rgba[d];
[0:v][c]overlay=0:0:eof_action=pass[e];[e][d]overlay=0:0:eof_action=pass,format=yuv420p[v]" -map "[v]" -map "0:a?" $OUT -c:a copy 字幕と札入り.mp4
```

## 8. 冒頭だけ違う版を作る

中身（冒頭より後ろ）を1本書き出しておき、始まりの3〜15秒だけを2〜3通り作って、1のやり方でつなぐ。ファイル名に、何を変えたかを入れる（例 `A_できあがりから.mp4`、`B_言い切りから.mp4`）。

## 9. 書き出したら確かめる

```bash
python3 scripts/measure.py できた動画.mp4 --out 測定 --peak 28.7
```

`numpy` か `Pillow` がないと言われたら、macOSでは `/usr/bin/python3` で動かしてみる。

声を文字にする道具はこのスキルに入っていない。台本やSRTがあればそれを使い、画面に字幕が出ている動画は `read_text.py` で読む（135枚の字幕がある9分の動画で、見落としはなかった）。どちらもなければ利用者に、文字起こしか字幕のファイルがあるかを聞く。
