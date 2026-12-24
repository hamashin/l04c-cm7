# CyanogenMod 7 for docomo L-04C (LG Optimus chat / elini)

2011年発売の docomo L-04C で、CyanogenMod 7（Android 2.3.7）を動かすためのROMと手順です。
電話・SMS・GPS を外し、**Wi-Fi + SSH + 物理キーボード付きの小型端末**として再利用することを目的にしています。

![キーボードを開いた L-04C](docs/images/08_keyboard.jpg)

| 起動ロゴ | 設定 | 端末情報 | 日本語入力 |
|---|---|---|---|
| ![起動ロゴ](docs/images/02_bootlogo.png) | ![設定](docs/images/03_settings.png) | ![端末情報](docs/images/04_about.png) | ![日本語入力](docs/images/06_japanese_ime.png) |

> [!WARNING]
> 書き込みは自己責任でお願いします。端末が起動しなくなるおそれがあります。**必ず先に完全バックアップを取ってください。**
> 確認した端末は1台だけです。書き込むと**電話・SMS・緊急通報は使えなくなります。**

## 動作状況

| 機能 | 状態 |
|---|---|
| 起動（約35秒）、タッチ、日本語表示 | ✅ |
| Wi-Fi（2.4GHz / WPA2）、再起動後の自動接続 | ✅ |
| SSH サーバー（公開鍵のみ、自動起動） | ✅ |
| 時計の自動合わせ（Wi-Fi 接続後） | ✅ |
| Bluetooth | ✅ 有効化とスキャンまで。ペアリングは未確認 |
| 標準ブラウザ | ⚠️ HTTP は可。HTTPS は多くのサイトで接続できない（TLS 1.0 まで） |
| 音、カメラ | ✅ |
| 日本語入力（フリック入力、ローマ字変換） | ✅ |
| 物理キーボード（ローマ字変換、「文字」キーでの切り替え） | ✅ |
| 電話、SMS、モバイル通信、GPS | ❌ 意図的に削除 |

## 必要なもの

- L-04C（**root化済みで、ClockworkMod Recovery 5.0.2.6 が入っていること**）
  - 確認に使った端末は、入手時点で導入済みでした。導入手順はこのリポジトリでは扱いません。
- microSDHC カード（**32GB以下**、FAT32、空き600MB以上）。256GB のカードは読み取りエラーになりました。
- adb の入った PC。Windows では LG のUSBドライバーも必要（[入手先](#ドライバー類の入手先)）
- Python 3.8 以降（ドライバーの組み込みに使用）
- 50%以上充電されたバッテリー

## インストール手順

### 1. adb でつなぐ

「設定」→「アプリケーション」→「開発」で USBデバッグを ON にして、PCで確認します。

```
adb devices
adb shell getprop ro.product.device    # elini と出ること
```

一覧に出ない場合は、**ケーブルを抜く → USBデバッグを OFF → 端末を再起動 → ON → ケーブルを挿す**の順でやり直してください。

### 2. 完全バックアップを取る（必須）

このリカバリは `adb shell nandroid backup` が失敗するので、命令ファイルを使います。
次の1行を `extendedcommand` という名前で保存します（改行コードは LF）。

```
backup_rom("/sdcard/clockworkmod/backup/stock");
```

```
adb push extendedcommand /cache/recovery/extendedcommand
adb reboot recovery
```

約4分で自動的に Android へ戻ります。PCにもコピーして、`nandroid.md5` の値と一致するか確認してください。

```
adb pull /mnt/sdcard/clockworkmod/backup/stock
```

> バックアップには個人情報が含まれます。公開しないでください。

### 3. 自分の端末のドライバーを ROM に組み込む

配布している ROM には、メーカーの非公開ファイル（76個）を**含めていません**。そのままでは書き込めないようにしてあります。
**純正の Android が動いているうちに**、次の手順で自分の端末から取り出して組み込みます。端末は読み取るだけです。

`rom/cm7-l04c-1.0-noblobs.zip` のハッシュを確認します。

```
SHA-256: f121e8858f9246bd0eab523bb19b70ea071280e26fd98d9d5cf08d555942a672
```

端末をつないだまま実行します。

```
python tools/add_blobs.py rom/cm7-l04c-1.0-noblobs.zip cm7-l04c-1.0-install.zip
```

- 先に `/system` をPCへコピーしてある場合は、`--system コピー先のフォルダ` でも作れます。
- カメラ用の1ファイルだけは、y10g さんの公開リポジトリから自動でダウンロードします。
- 「differs from the tested version」と出た場合は、純正ソフトの版が確認済みのもの（2.2.2 FRG83G）と違います。

`OK:` と表示されたら、できた zip をSDカードに置きます。

```
adb push cm7-l04c-1.0-install.zip /mnt/sdcard/
```

### 4. 書き込む

**端末内のデータはすべて消えます。** `extendedcommand` を次の内容に書き換えて、もう一度送ります。

```
format("/data");
format("/cache");
install_zip("/sdcard/cm7-l04c-1.0-install.zip");
```

```
adb push extendedcommand /cache/recovery/extendedcommand
adb reboot recovery
```

![書き込み中の画面](docs/images/01_cwm_install.png)

1分ほどで書き込みが終わり、自動で再起動します。初回の起動は1〜2分かかります。

### 5. Wi-Fi につなぐ

「設定」→「無線とネットワーク」→「Wi-Fi設定」で、**2.4GHz・WPA2** のアクセスポイントを選びます。

### 6. SSH を使う

SSHサーバーは、公開鍵が登録されているときだけ起動します。パスワードではログインできません。

```
ssh-keygen -t rsa -b 2048 -f l04c_key
adb push l04c_key.pub /data/dropbear/.ssh/authorized_keys
adb reboot
```

サーバー（dropbear）が古い方式しか使えないため、接続時にオプションが必要です。`~/.ssh/config` に書いておくと便利です。

```
Host l04c
    HostName 端末のIPアドレス
    User root
    IdentityFile ~/l04c_key
    KexAlgorithms +diffie-hellman-group1-sha1
    HostKeyAlgorithms +ssh-rsa
    PubkeyAcceptedAlgorithms +ssh-rsa
    Ciphers +aes128-cbc,3des-cbc
    MACs +hmac-sha1
```

> [!CAUTION]
> OSもSSHも古く、既知の脆弱性があります。**家庭内LANだけで使い、インターネットには公開しないでください。**
> このROMはAndroidの公開テスト鍵で署名されています。

## 日本語入力

文字を入れる欄を長押し →「入力方法」→「Japanese IME」を選びます。PCからは次のコマンドでも切り替えられます。

```
adb shell ime set jp.co.omronsoft.openwnn/.OpenWnnJAJP
```

縦画面ではソフトキーボード、横画面では物理キーボードを使います。横画面では、画面を広く使えるようにソフトキーボードを出しません。

ソフトキーボードでは**フリック入力**ができます。同じキーを続けて押して文字を切り替える方式も使えます。

| 方向 | あ行など | や | わ |
|---|---|---|---|
| そのまま | あ | や | わ |
| 左 | い | 「 | を |
| 上 | う | ゆ | ん |
| 右 | え | 」 | ー |
| 下 | お | よ | ゎ |

「゛゜」のキーで、濁点・半濁点・小さい文字に変えられます。

物理キーボードではローマ字で入力します。変換が始まらないときは、入力欄をもう一度タップしてください。

| 操作 | キー |
|---|---|
| 日本語 ⇔ 英字 | **文字**（Shift + スペースでも可） |
| 変換 | スペース |
| 確定 | Enter |
| 記号の一覧 | Fn + スペース |
| キー右上の記号 | Fn + そのキー |
| 長音「ー」・ハイフン | `_ ?` のキー（Shift を付けると `_`） |

## 既知の問題

- 「設定」の「現在地情報とセキュリティ」に GPS の項目が残っていますが、機能しません。
- `/data` を消さずに上書きした場合は、ホーム画面に以前のアイコンや「ウィジェットを表示できません」が残ることがあります。長押しで消せます。
- HTTPS のサイトは、ほとんど開けません。

## 元に戻す

`extendedcommand` に次の1行を書いて、手順4と同じように送ります（この端末での復元は未実施です）。

```
restore_rom("/sdcard/clockworkmod/backup/stock");
```

## ドライバー類の入手先

このリポジトリには、ドライバー類を**含めていません**。参考になる場所をまとめます（2026年12月に確認）。

### PC用のUSBドライバー（Windows）

| 参照先 | 内容 |
|---|---|
| [LG: Mobile Phone Drivers and Software Downloads](https://www.lg.com/us/support/help-library/lg-mobile-phone-drivers-and-software-downloads--20150179827560) | LG公式（英語）。LG製スマートフォン共通のドライバーの案内 |
| [ドコモ: L-04C ソフトウェア更新手順（PDF）](https://www.docomo.ne.jp/binary/pdf/support/product_update/l04c/l04c_software.pdf) | USBドライバーの入れ方の説明。PDFに載っているLGの配布ページは、今も使えるか確認できていません |

### 端末側のドライバー（ROM に組み込むファイル）

**元の場所は、純正の L-04C の `/system` の中です。** 手順3の `add_blobs.py` が取り出します。

| 種類 | 純正の端末での場所 |
|---|---|
| 画面・3D（Adreno 200） | `/system/lib/egl/`、`/system/lib/hw/gralloc.*.so`、`/system/lib/libgsl.so`、`/system/etc/firmware/yamato_*.fw` |
| Wi-Fi（Broadcom） | `/system/etc/wl/` |
| Bluetooth（Broadcom） | `/system/bin/BCM4325D1_004.002.004.0262.0279.hcd` |
| センサー・ライト | `/system/lib/hw/sensors.elini.so`、`/system/lib/hw/lights.elini.so`、`/system/bin/ami304d` |
| タッチパネル | `/system/etc/MELFAS_FIRM.bin` |
| 動画・音声 | `/system/lib/libOmx*.so`、`/system/lib/libmm*.so` など |

全ファイルの一覧は [tools/vendor_files.txt](tools/vendor_files.txt)、確認用のハッシュは [tools/blobs.json](tools/blobs.json) にあります。

| 参照先 | 内容 |
|---|---|
| [extract-files.sh](https://github.com/y10g/android_device_lge_elini/blob/21faaafcd0c92867b7846b3720b5070015710f03/extract-files.sh) | y10g さんの取り出しスクリプト。どのファイルが何に使われるかの参考になります |
| [prebuilt/](https://github.com/y10g/android_device_lge_elini/tree/21faaafcd0c92867b7846b3720b5070015710f03/prebuilt) | 同じリポジトリのビルド済みファイル。カメラ用の `liboemcamera.so` と、カーネルがあります |
| [elini_kernel](https://github.com/y10g/elini_kernel) | カーネルのソース。タッチパネルやスライド検出など、カーネル側のドライバーが入っています |

## ビルド

[docs/BUILD.md](docs/BUILD.md) を参照してください。

## 謝辞

- [y10g](https://github.com/y10g) さんの elini 用[デバイスツリー](https://github.com/y10g/android_device_lge_elini)と[カーネル](https://github.com/y10g/elini_kernel)。これがなければ動きませんでした。
- CyanogenMod / LineageOS、Android Open Source Project、OMRON SOFTWARE（OpenWnn）
