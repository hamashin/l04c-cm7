# ビルド手順

2026年12月に、2コア・メモリ7GBのLinux環境で確認しました（初回 約45分）。

## 1. 環境

Ubuntu 14.04 (trusty) amd64 を chroot などで用意し、`dpkg --add-architecture i386` のあとに入れます。

```
openjdk-6-jdk build-essential gcc-4.4-multilib g++-4.4-multilib g++-multilib gperf bison flex zip unzip curl python
zlib1g-dev zlib1g-dev:i386 lib32ncurses5-dev lib32z1-dev lib32readline-gplv2-dev xsltproc libxml2-utils bc
schedtool pngcrush git libx11-dev libx11-dev:i386 libgl1-mesa-dev
```

`/usr/bin` の `gcc` `g++` `cpp` は 4.4 版へのリンクにします。

## 2. ソース

```
python3 tools/sync.py tools/manifest_gingerbread.xml cm7 8 --only-github
```

- `device/samsung/charge` `hardware/ti/wpan` `vendor/qcom/opensource/webkit` は取得できませんが、elini には不要でした。
- `cm7/prebuilt`: `LineageOS/android_prebuilt` の `gingerbread` ブランチ
- `cm7/device/lge/elini`: `y10g/android_device_lge_elini`。`prebuilt/kernel` を `kernel` にコピーする
- `cm7/packages/inputmethods/OpenWnn`: `LineageOS/android_packages_inputmethods_OpenWnn` の `cm-10.1` ブランチ。`res/*sw768dp*` は削除する

## 3. パッチ

| パッチ | 適用先 | 内容 |
|---|---|---|
| dalvik.patch | dalvik | 新しいホスト環境でのビルドエラー対策 |
| system_core.patch | system/core | RIL（電話）の自動起動を止める |
| vendor_cyanogen.patch | vendor/cyanogen | elini の製品定義、ホーム画面の初期アイコン |
| openwnn.patch | packages/inputmethods/OpenWnn | Android 2.3 向けの修正、「文字」キーでの日本語・英字切り替え、横画面ではソフトキーボードを出さない、フリック入力の追加 |
| settings.patch | packages/apps/Settings | 電話機能がないときに「端末の状態」が落ちる問題の修正、電話関連項目の非表示 |
| device_lge_elini.patch | device/lge/elini | SSH・時計合わせ・スライド開閉の補正の自動起動、GPS関連の停止 |

起動ロゴは `python3 tools/mklogo.py cm7/device/lge/elini/files/initlogo.rle` で作ります。

## 4. 端末固有のファイル

L-04C をつなぎ、`cm7/device/lge/elini/extract-files.sh` を実行して、自分の端末から取り出します。

## 5. ビルド

chroot 内の `/cm7` にソースを置き、`tools/build.sh` を実行します。

```
bash build.sh -j3 bacon
python3 rccheck.py out/target/product/elini/root/*.rc
python3 make_lite.py out/target/product/elini/cm-7-*-UNOFFICIAL-elini.zip full.zip
python3 split_blobs.py full.zip vendor_files.txt noblobs.zip blobs.json   # 配布用に非公開ファイルを分離
```

## はまりどころ

- **init の設定に、命令が1つもない `on` を残さない。** この世代の init はそこで異常終了し、再起動を繰り返します。`rccheck.py` で検出できます。
- 時計は busybox の `date` では設定できません。`/system/bin/date -s YYYYMMDD.HHMMSS` を使います。
- `/dev/block/mtdblock*` は `adb pull` でも `cat` でも読めません。`/dev/mtd/mtd*ro` からは読めます。
- OpenWnn のキー画像は hdpi 用しかありません。mdpi だけでビルドすると画像が落ち、キーボードを開いた瞬間に異常終了します。`LOCAL_AAPT_FLAGS += -c hdpi` で防げます。
- キーボードを開いたまま起動すると、Android は「閉じている」と誤認します。`slidesync` が起動後にホールセンサー（GPIO 18）を読んで補正します。
- `init.d` から待ち時間のある処理を動かすときは、**別ファイルのスクリプトにして、入出力を `/dev/null` に向けて `&` で起動**します。スクリプト内の関数を `&` で動かすと、起動処理がその終了を待って止まります。
