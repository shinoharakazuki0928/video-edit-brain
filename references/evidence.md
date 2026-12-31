# 根拠と確かさ

2026-12-31に調べた。「確かめた」は、元のページか論文の本文で数字を見た物。「要旨」は、論文の要旨だけを読んだ物。「要約」は、検索結果の要約か、調査を頼んだAIの報告だけの物。媒体の仕組みや数字は変わるので、古くなったら確かめ直す。

**いちばん大事な限界**: 「この編集をすると維持率が何%上がる」と、条件を比べて測った公開の資料は、ほとんどない。集計は「一緒に起きていること」で、原因とは限らない。冒頭の作り、字幕、カットの速さ、効果音について、離脱への影響を直接測った実験は見つからなかった。

## 公式

| 内容 | 出どころ | 状態 |
|---|---|---|
| 維持率の4つの部分と読み方。最初の30秒、60秒以上・100回以上 | [YouTubeヘルプ](https://support.google.com/youtube/answer/9314415?hl=ja) | 確かめた |
| Shortsの「視聴を継続」。秒数は書かれていない | [YouTubeヘルプ](https://support.google.com/youtube/answer/9314355?hl=ja) | 確かめた |
| エンゲージビューに、くり返し再生は入らない | [YouTubeヘルプ](https://support.google.com/youtube/answer/12220281) | 確かめた |
| 2026-08-24から、再生数は全形式で1コマ目から数える。おすすめの仕組みは変わらない | [YouTubeブログ](https://blog.youtube/inside-youtube/engaged-views-youtube-explained/) | 確かめた |
| 量産型の動画は収益化できない。同じ始まりと終わりはよい。AIの使用そのものは禁止していない | [YouTubeヘルプ](https://support.google.com/youtube/answer/1311392?hl=ja) | 確かめた |
| 終了画面は最後の5〜20秒、動画は25秒以上 | [YouTubeヘルプ](https://support.google.com/youtube/answer/6388789?hl=ja) | 確かめた |
| 動画の切り方を最大3種類で比べる機能 | [発表](https://blog.youtube/news-and-events/innovation-youtube-era-made-on-viewers-creators/)、[「近日」と書く記事](https://blog.youtube/news-and-events/made-on-youtube-new-tools-power-creation-journey/) | 使えるかは食い違い |
| 米国の視聴時間はテレビが最多（2024年12月の時点） | [YouTubeブログ](https://blog.youtube/inside-youtube/our-big-bets-for-2025/) | 確かめた |
| 途中の広告は、話の自然な切れ目に | [YouTubeブログ](https://blog.youtube/creator-and-artist-stories/mid-roll-ads-updates-explained/) | 確かめた |
| ショートは、問い、意外な事実、目を引く瞬間から。音なしで見られることが多いので字幕は欠かせない。1本だけでも楽しめるように | [YouTubeブログ](https://blog.youtube/creator-and-artist-stories/transitioning-your-long-form-content-to-youtube-shorts/) | 確かめた |
| リールのスキップ率は最初の3秒。推定値 | [Instagramの開発者向け資料](https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights) | 確かめた |
| リールがおすすめに出る条件（2023年更新） | [Instagram](https://creators.instagram.com/blog/instagram-recommendations-eligibility-tips-creators) | 確かめた |
| お試しリールは、最初にフォロワー以外の人へ表示される | [Instagram](https://creators.instagram.com/blog/instagram-trial-reels) | 確かめた |
| 枠、透かし、速度変更だけではオリジナルにならない | [Instagram](https://creators.instagram.com/original-content-guidelines) | 確かめた |
| リールで文字を置かない範囲（上14%、下35%、左右6%） | [Meta広告ガイド](https://www.facebook.com/business/ads-guide/update/image/instagram-reels) | 確かめた |
| TikTokの広告向けの助言（音あり、3秒以内に主張） | [TikTok](https://ads.tiktok.com/help/article/creative-best-practices?lang=en) | 確かめた |
| TikTokが予測に使う行動 | [TikTok](https://www.tiktok.com/transparency/en/recommendation-system) | 確かめた |
| 声の後ろの音は、声より20dB以上小さく（いちばん厳しい段の基準） | [WCAG 2.1の解説](https://www.w3.org/WAI/WCAG21/Understanding/low-or-no-background-audio.html) | 確かめた |
| Xの重み（2026-12-23の値。使い方は書かれていない） | [公開コード](https://github.com/xai-org/x-algorithm/blob/main/vm-ranker/params.rs) | 確かめた |

## 比べた研究

| 内容 | 出どころ | 弱い所 | 状態 |
|---|---|---|---|
| 無音を詰めるだけでは「見続けたい」は上がらない。言葉を少し重ねる詰め方は、回数が少なめなら上がる | [Dost・Huang 2026](https://archives.marketing-trends-congress.com/2026/PDF/paper_professor_DOST_HUANG.pdf) | 242人、20秒の動画1本、自己申告 | 確かめた |
| 大事な情報の直前から、言う間も無音にすると、覚えている割合が上がる | [Olsen 1995](https://asu.elsevierpure.com/en/publications/creating-the-contrast-the-influence-of-silence-and-background-mus/) | ラジオ広告。離脱は測っていない | 要旨 |
| 目立たせる無音は3秒以内がよい | [Olsen 2002](https://asu.elsevierpure.com/en/publications/salient-stimuli-in-advertising-the-effect-of-contrast-interval-le) | 同上 | 要約 |
| 同じ場面の中の切り替えは、注意と記憶を助け、負担は少ない | [Lang ほか 2000](https://scholars.cityu.edu.hk/en/publications/the-effects-of-edits-on-arousal-attention-and-memory-for-televisi/) | テレビ、古い | 要旨 |
| 関係のない場面への切り替えが30秒に10回以上で、処理が追いつかない | [Lang 1999を引いた論文](https://www.uky.edu/~ngrant/CJT780/readings/Day%2010/Niederdeppe2005.pdf) | 孫引き | 要約 |
| 切った直後の目は、前の画面と共通する物へ向きやすい | [Valuch ほか 2014](https://csc.univie.ac.at/paper/ValAnsBucPatSch14.pdf) | 目の動き。離脱は測っていない | 確かめた |
| 動き出しに合わせて切ると、切れ目に気づかれにくい | [Smith・Henderson 2008](https://doi.org/10.16910/jemr.2.2.6) | 7人、映画の場面。動き出しで切った所は15か所だけ | 確かめた |
| 近づく動き、横の動きは目を引く | [Franconeri・Simons 2003](https://visualcognition.psych.northwestern.edu/publications/FranconeriSimons_Motion.pdf) | 実験室の図形 | 要約 |
| 字幕を意味のまとまりで区切ると、読む時間が短くなる | [Rajendran ほか 2013](https://doi.org/10.1080/0907676X.2012.722651) | 英語 | 要約 |
| 変化が多い映像ほど、見ている間に気がそれにくい | [Faber ほか 2018](https://research.tilburguniversity.edu/en/publications/driven-to-distraction-a-lack-of-change-gives-rise-to-mind-wanderi/) | 108人、映画 | 要約 |
| 知りたい気持ちが高い間は、ほかの情報も覚えやすい | [Gruber ほか 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4252494) | 動画の研究ではない | 要約 |
| やりかけの事は続きをやりたくなる。記憶に残る効果は確かめられない | [Ghibellini・Meier 2025](https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html) | 動画の研究ではない | 要約 |

## 集計

| 内容 | 出どころ | 弱い所 | 状態 |
|---|---|---|---|
| 講義動画862本。途中でやめた55.2%のうち、36.6ポイントは最初の3%。見直しの23%は、消えた図や文字へ戻るため | [Kim ほか 2014](https://up.csail.mit.edu/other-pubs/las2014-juhokim-peaks.pdf) | 授業の動画 | 確かめた |
| 速く、熱のある話し手の動画は長く見られる | [Guo ほか 2014](https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf) | 授業の動画 | 確かめた |
| 人気のTikTok 500本で、飛ばす操作の29%が最初の2割、42%が最後の2割 | [Dashlet 2022](https://arxiv.org/html/2204.12954) | 米国の133人 | 確かめた |
| 長い動画21,755本の平均視聴率 | [AIR Media-Tech](https://air.io/en/youtube-hacks/watch-time-vs-average-view-duration) | 支援会社の顧客 | 確かめた |
| Shorts 916,086本の長さ | [1of10](https://1of10.com/research/youtube-shorts-length) | 英語。ふだん以上に伸びた動画だけ。関連商品を売る会社 | 確かめた |
| リール977万本のスキップ率 | [Socialinsider](https://socialinsider.io/blog/instagram-reels-statistics/) | 会社や団体の投稿が中心。関連商品を売る会社 | 確かめた |
| リールの長さ、TikTokの長さ | [リール](https://socialinsider.io/blog/instagram-reels-length/amp)、[TikTok](https://socialinsider.io/blog/how-long-are-tiktok-videos/amp) | 同上 | 要約 |
| TikTokの冒頭の型 34,635本 | [OpusClip](https://www.opus.pro/blog/tiktok-hooks-that-go-viral-2026) | 編集サービスの会社 | 要約 |
| 山場でCMに入り、同じ場面をくり返すのは86%がしつこい | [J-CAST](https://www.j-cast.com/2007/11/07013076.html) | 2002年、テレビ、学生727人 | 要約 |

## 作っている人の資料と発言

| 内容 | 出どころ | 状態 |
|---|---|---|
| 1分まで、1〜3分、3分、3〜6分、6分、後半の役割。終わりを匂わせない。段を上げる型。案件は内容に組み込む。6,000万回の動画でも1分で2,100万人が離れる | [MrBeastの制作資料（2024年に流出）](https://gwern.net/doc/economics/advertising/2024-mrbeast-howtosucceedinmrbeastproduction.pdf) | 確かめた |
| 導入は25秒以内、つなぎは5秒、進行の表示は1度だけ、速さは情報の速さ | [Mario Joosの発言のまとめ](https://podwise.ai/dashboard/episodes/4196245)、[Vidpros](https://vidpros.com/retention-editing-what-you-can-learn-from-mario-joos/) | 要約 |
| 効果音は、直前の出来事に対応させる | [Hayden Hillier-Smith](https://creatorscience.com/podcast/hayden-hillier-smith/) | 要約 |
| 撮った物の1割以下だけを残す | [有隣堂の制作者](https://gendai.media/articles/-/153772?page=3) | 要約 |
| 話のうまい人の番組で、細かく詰める編集をしない | [カジサックの制作者](https://news.mynavi.jp/article/tvyanokoe-62/4) | 要約 |
| 起承転結にせず強い場面から。同じ画角を続けない | [ごっこ倶楽部1](https://ads.tiktok.com/business/ja/blog/gokko-septeni-shortdrama-casestudy)、[2](https://www.advertimes.com/20241202/article480552/) | 要約 |

## AIっぽさの根拠

- 1と2（同じひな形、静止画のスライドショー）は、YouTubeの規約に例がある
- 3〜12は、編集する人や見た人の記事が根拠。どれか1つの癖を調べた実験は見つからなかった。記事の例: [顔を出さないチャンネルの失敗談](https://dev.to/marcoblch/how-to-make-a-faceless-youtube-channel-that-doesnt-look-ai-generated-two-of-my-channels-had-the-3g3f)、[noteの体験](https://note.com/meganeojisan/n/nad013b0998a3)、[編集会社の話](https://anema.co.jp/blog/ai-youtube-video-editing/)、[Qiita](https://qiita.com/maya-bot/items/d7fb05444762378a2d01)
- `learned.md` の「AIっぽく見えた癖」は、利用者の動画を測った値だけが根拠

## 字幕の速さ

1秒に4字は、日本語の字幕の慣習。[Netflixの日本語の決まり](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215767517-Japanese-Timed-Text-Style-Guide)は、翻訳が1秒4字、聞こえない人向けが1秒7字。[小さな実験](https://www.jstage.jst.go.jp/article/iits/18/0/18_1802/_article/-char/ja)では、4字と6字に差がなく、8字で負担が増えた（8人）。

## 見つからなかった物

日本の動画の平均の維持率、「視聴を継続」の合格の目安、J/Lカットの維持率への効果、「3秒ごとに画面を変える」の根拠、X と Facebook の長さの集計。
