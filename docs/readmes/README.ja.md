# BC250 Control Center

デスクトップ、端末、または Web ブラウザから Linux 上で AMD BC-250 をセットアップ、調整、監視します。

[バージョン 2.0.0 での変更点](../releases/2.0.0.md) を参照してください。

GPU ガバナー、CPU チューニング、コンピューティング ユニット、ファン、メモリ、BIOS アップデート メディア、アップスケーリング、サポートされているディストリビューションのシステム準備について説明します。インターフェイスは、アプリケーション サービス、ハードウェア制限、特権ヘルパーを共有します。オプションの Decky プラグインを使用すると、Steam のゲーム モードに日常的なコントロールが追加されます。

<p align="center">
  <a href="https://movacx.github.io/bc250-control-center/gallery/#dashboard"><img src="../../assets/screenshots/demo.gif" alt="BC250 Control Center: desktop, mobile, TUI and Decky" width="100%"></a>
</p>

<p align="center">
  <a href="../../README.md"><img src="https://img.shields.io/badge/English-238636?style=for-the-badge" alt="Read in English"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-1f6feb?style=for-the-badge" alt="Leer en español"></a>
  <a href="README.pt-BR.md"><img src="https://img.shields.io/badge/Portugu%C3%AAs-8250df?style=for-the-badge" alt="Ler em português"></a>
  <a href="README.ru.md"><img src="https://img.shields.io/badge/%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-bb2f7b?style=for-the-badge" alt="Читать на русском"></a>
  <a href="README.uk.md"><img src="https://img.shields.io/badge/%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B0-0969da?style=for-the-badge" alt="Читати українською"></a>
  <a href="README.de.md"><img src="https://img.shields.io/badge/Deutsch-57606a?style=for-the-badge" alt="Auf Deutsch lesen"></a>
  <a href="README.fr.md"><img src="https://img.shields.io/badge/Fran%C3%A7ais-c9510c?style=for-the-badge" alt="Lire en français"></a>
  <a href="README.pl.md"><img src="https://img.shields.io/badge/Polski-0a7d6c?style=for-the-badge" alt="Czytaj po polsku"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-9a6700?style=for-the-badge" alt="阅读中文说明"></a>
  <a href="README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-0550ae?style=for-the-badge" alt="日本語で読む"></a>
</p>

<p align="center">
  <a href="https://ko-fi.com/movacx"><img src="https://img.shields.io/badge/Ko--fi-Donate-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>
</p>

## インターフェースを選択してください

|インターフェース |最適な用途 |起動 |
| --- | --- | --- |
| **デスクトップ · PyQt6** |セットアップ、チューニング、診断、ローカル管理 | `bc250-control-center` |
| **TUI・呪い** |ターミナル、Linux TTY または SSH セッション。グラフィカル デスクトップは必要ありません。 `bc250-control-center-tui` |
| **Web · Kotlin マルチプラットフォーム** |同じローカル ネットワーク上の携帯電話、タブレット、またはコンピュータ上のブラウザ | `bc250-control-center web setup`、表示されたアドレスまたはペアリング QR | を開きます。
| **アンドロイド** |ボードとセッションを記憶するアプリの電話インターフェイス | APK を開いてボードの Web サービスとペアリングします。
| **Decky · クイック アクセス** | Steam ゲーム モード クイック アクセス パネルで日常のコントロールとライブ モニタリングを実行 | **ダッシュボード › Decky** からインストールし、クイック アクセス メニューを開きます (`...`) |

デスクトップ パッケージには TUI と Web アクセスが含まれていますが、どちらもデスクトップを必要としません。
窓は開いたままにします。 [TUI のみ](#terminal-mode) または
[Web アクセスのみ](#web-interface)、PyQt6 またはグラフィカル セッションなし。アンドロイド
モバイル ブラウザはその別の Web サービスに接続します。理事会がそれを行う
ハードウェアの仕事。

## 特徴

- CPU、GPU、冷却、コアごとの負荷、チップごとの GDDR6 温度、インストールされている BIOS および電源レールを備えたダッシュボード (利用可能な場合は `bc250_vrm` カーネル ドライバーを使用し、オプションの I²C 修正テレメトリ デーモンをフォールバックとして使用)
- CPU、GPU、VRAM、RAM、ディスク、ネットワークのパフォーマンス チャート（センサー ビューと CSV エクスポート付き）
- GPU ガバナ管理 (Cyan、代替として Oberon)、安全な周波数範囲、および電圧ラボ
- SMUによるCPUチューニング、安定性テスト、およびオプションのコアロック解除
- コンピューティング ユニット: ルーティングとレジスタ診断。ライブ状態とブート状態は個別に報告されます。利用可能なユニットはボードによって異なります
- ファン制御: 手動 PWM、温度曲線、永続的なプロファイル、または CoolerControl、fancontrol、または fan2go へのハンドオフ
- メモリ: VRAM サイズ、ZRAM、ZSWAP、およびスワップ
- すべてのファイルが検証された BIOS アップデート USB 作成 (P3.00 チップセット メニュー、MeiMeiDXE v3、P5.00、P3.00、P2.00)
- ゲームごとのアップスケーリング: OptiScaler Client および HelixSR を介した FSR4 INT8、ゲーム ファイルのバックアップと復元
- ディストリビューションごとのシステム準備、組み込みターミナルで実行
- GFX1013、非同期コンピューティング、ACPI、および Mesa の互換性修正。 HDMI 経由のドルビーデジタル 5.1。 HDMI-CEC 経由の TV コントロール
- エラーコード、発生元コード、生のエラーが添付されたアプリ内の問題レポート
- 30 の言語、明るいテーマと暗いテーマ、UI スケーリング、°C または °F 単位の温度、コントローラー ナビゲーション
- キーボード ナビゲーション、マウス サポート、ライブ テレメトリ、組み込み操作コンソールを備えたターミナル インターフェイス
- モバイル レイアウトを備えたローカル ネットワーク HTTPS Web インターフェイス、ペアリング QR およびデバイスごとのハードウェア権限

## サポートされているディストリビューション

- Arch Linux、CachyOS、Manjaro
- フェドーラ、ノバラ
- Bazzite およびその他の Fedora Atomic バリアント
- SteamOS (ベータ版)
- Ubuntu、Linux Mint、Debian 13

Python 3.11 以降が必要です。 OpenRC システムを含む他のディストリビューションは、可能な場合には検出および処理されますが、すべてのリリースでテストされるわけではありません。

## インストール

### AUR (Arch Linux、CachyOS、Artix / OpenRC、SteamOS)

Arch Linux、CachyOS、Arch ベースの OpenRC ディストリビューション (Artix など)、および SteamOS の場合:

```bash
yay -S bc250-control-center-git
```

### リリースパッケージ (Bazzite / Fedora Atomic)

[最新リリース](https://github.com/movacx/bc250-control-center/releases/latest) からディストリビューション用の `.rpm` パッケージをダウンロードします。

Bazzite および Fedora Atomic (再起動が必要です):

```bash
sudo rpm-ostree install ./bc250-control-center-*.rpm
systemctl reboot
```

### SteamOS

SteamOS はシステム パーティションを読み取り専用に保つため、パッケージはその保護がオフになっている間のみインストールできます。 Konsole をデスクトップ モードで開き、次を実行します。

```bash
sudo steamos-readonly disable
sudo pacman-key --init
sudo pacman-key --populate archlinux holo
sudo pacman -Syy
sudo pacman -U ./bc250-control-center-*-x86_64.pkg.tar.zst
sudo steamos-readonly enable
```

`pacman-key` 行と `pacman -Syy` 行は、キーリングとパッケージ データベースを更新し、SteamOS アップデートによってリセットされます。 `deck` ユーザーのパスワードをまだ設定していない場合は、最初に `passwd` を実行します。 SteamOS のアップデート後、デスクトップ モード メニューの **BC250 コントロール センターを再インストール**すると、次の手順が実行されます。

## はじめに

1. **最初の実行:** 言語、温度単位 (°C または °F)、およびテーマを選択し、オプションの依存関係の設定を確認します。
2. **ガイド付きツアー:** 各モジュールがボード上で何を読み取って変更するかを説明します。
3. **BC250 システムの準備:** ダッシュボード準備ワークフローを実行して、組み込みターミナル内のディストリビューションに必要なツールをインストールします。
4. **適用する前に確認してください:** クロック、電圧、ブート引数、またはサービスを変更する前に、各モジュールのステータス行を読み取ります。

## ターミナルモード

![端末インターフェイス: ダッシュボード、CPU チューニング、計算ユニット、GPU ガバナー、ファン制御、パフォーマンスと互換性](../../assets/screenshots/tui/demo-tui.gif)

TUI は、ターミナル エミュレータ、Linux TTY、または SSH セッションで実行されます。共有します
デスクトップ アプリケーションのハードウェア制御および監視サービス。パイソン
3.11 以降では、`curses` および `psutil` が必要です。 PyQt6 はそうではありません。

### デスクトップ アプリケーションがインストールされている場合

通常のパッケージには TUI が含まれています。以下から始めてください:

```bash
bc250-control-center-tui
```

### 端末のみのインストール

リポジトリのクローンを作成し、通常のユーザーとしてインストーラーを実行します。

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-tui.sh
```

インストーラーはアプリケーションを `~/.local` に配置し、その Python をチェックします。
依存関係。不足しているものをインストールするには管理者の承認が必要です
パッケージと保護されたハードウェア ヘルパー。 PyQt6 またはデスクトップはインストールされません
ランチャー。 Bazzite/Fedora Atomic では、このスクリプトはシステム ヘルパーのインストールをスキップします。
ヘルパーは、`rpm-ostree` を使用して RPM を介してインストールし、その後再起動する必要があります。

インターフェースを開始します。

```bash
~/.local/bin/bc250-control-center-tui
```

`~/.local/bin` がすでに `PATH` にある場合は、`bc250-control-center-tui` を使用してください。
ソース インストールを更新するには、同じチェックアウトで `git pull --ff-only` を実行します。
そしてインストーラーを再実行します。削除するには:

```bash
bash tools/install-tui.sh --uninstall
```

操作の出力は統合コンソールに表示されます。管理者
要求された場合、パスワードがそこに入力されます。 `Ctrl+C` は実行を中断します
コマンド。完了後、コンソールには結果とログの場所が保持されます。

特定のページを開くか、モノクロ出力を使用するには:

```bash
bc250-control-center-tui --page gpu --theme mono
```

SSH の場合、ボードで SSH サーバーが有効になっていてアクセス可能である必要があります。

```bash
ssh -t user@board-ip bc250-control-center-tui
```

`user` と `board-ip` をボードの Linux アカウントとアドレスに置き換えます。

## Deckyプラグイン

![Decky クイック アクセス: メニュー、GPU、電圧、CPU、ファン、計算ユニット、メモリ、ブート パラメータ、モニタリング、ゲームごとのプロファイル、スリープ](../../assets/screenshots/decky/demo-decky.gif)

BC250 クイック アクセスは、Steam のゲーム モードのクイック アクセス メニューのオプション パネルです。ライブ モニタリング、GPU、コンピューティング ユニット、CPU、ファン、メモリ、ブート パラメーター (`nvme.poll_queues=1`、ダイナミック UMA オプトアウト、ライブ SMT を含む)、ネイティブ スリープ コントロール、ゲームごとの GPU/ファン/コミュニティ プロファイル、組み込みエラー レポート、および **[設定] › [外観]** にある手動言語セレクター (自動 Steam 言語検出とともに) を提供します。高度な構成はデスクトップ アプリケーションに残ります。

ダッシュボードの **Decky** セクションからインストールします。 Decky Loader が存在しない場合は、Decky Loader もインストールされます。アプリケーション内の他のものは Decky をインストールしません。詳細については、[プラグインの README](../../apps/decky/README.md) を参照してください。

## Web インターフェース

![デスクトップブラウザの Web ダッシュボード](../../assets/screenshots/web/web-dashboard.png)

### インストールして開始する

リポジトリのクローンを作成し、通常のユーザーとして Web 専用インストーラーを実行します。

```bash
git clone https://github.com/movacx/bc250-control-center.git
cd bc250-control-center
bash tools/install-web.sh
```

これにより、PyQt6 またはグラフィカル デスクトップを使用せずに Web アクセスが準備され、
ローカルアドレス、アクセスキー、ペアリングQR。 Web サーバーは別個に実行されます。
デスクトップウィンドウ。

Web サービスはいつでも開始、検査、停止できます。

```bash
# Start or reconfigure web access
bc250-control-center web setup

# Show the current address, access key and status
bc250-control-center web status
```

Web のみのインストールを削除するには:

```bash
bash tools/install-web.sh --uninstall
```

### 別のデバイスから接続する

デスクトップ アプリケーションまたは TUI で **リモート アクセス** を開き、Web アクセスを開始して有効にします
**ローカル ネットワークからアクセス可能**で、別のデバイスから接続できます。を選択してください
そこに表示されているアドレスを選択するか、表示されている QR をスキャンします。ローカル名と数値の両方を保持します
利用可能な IP: 名前解決はクライアントとネットワークによって異なります。

### ペアリングと権限

ボードに表示されている QR をスキャンして電話をペアリングするか、**リモート アクセス キー** を入力します。
コンピュータのブラウザのステータスの横に表示されます。いずれにせよ、デバイスは
QR は一度機能すると自動的に更新されます。の
キーは交換するまで同じままなので、それを持っている人は誰でも秘密にしておいてください。
ネットワークがハードウェア制御を取得します。ハードウェア制御は Linux から独立しています
特権操作に必要な管理者パスワード。 **切断** に署名します
デバイスは外に出ますが、**新しいアクセス キー** だけが、そのキーを知っている誰かを阻止します。
再度サインインすると、すべてのデバイスがサインアウトされます。

Web インターフェイスは、ダッシュボード、CPU、コンピューティング ユニット、GPU、電圧を公開します
実験室、ファン、メモリとスワップ、ブートパラメータ (統合された 4 列テーブル)、
パフォーマンス、ブラックボックス、設定。パフォーマンスには、CPU、GPU、メモリ、
ディスク、ネットワーク、および個々のセンサーの履歴。テーマと言語が保存されます
ブラウザごとに。

### ローカルネットワーク上のHTTPS

LANアクセスはHTTPSを使用します。インストールごとにローカル認証局が作成されます。
ブラウザーは、そのデバイス上でその公開証明書が信頼されるまで警告を表示する場合があります。
表示された指紋を信頼する前に比較してください。 LANアクセスを無効にすると、
ボード自体のみがループバック経由で接続できます。アプリケーションはそうではありません
ルーターのポートを開くか、パブリック トンネルを設定します。

ユーザーは Node.js を必要としません。パッケージは構築された Web アセットを出荷します。

## ドキュメント

- [ドキュメントインデックス](../README.md) — すべてのガイドと外部ハードウェアリファレンスの概要
- [ユーザー ガイド](../USER_GUIDE.md) - BIOS の前提条件、UMA サイジング、ディストリビューション サポート、ガバナー、センサー、ネイティブ スリープ、ブート パラメーター、Decky および Web
- [SteamOS の互換性とリカバリ](../STEAMOS_COMPATIBILITY.md) — Neptune/`nofrl` カーネル ヘッダー、Real Toolkit の制限およびスロットのリカバリ
- [既知のエラー (スペイン語)](../errors/README.md) — 検索可能なエラー コード (`BC250-AREA-NNN`) とディストリビューション固有の修正
- [アーキテクチャ](../ARCHITECTURE.md) — レイヤー境界、`bc250d` デーモン IPC およびルート ヘルパー
- [開発ガイド](../DEVELOPMENT.md) — テスト、特権コントラクト、Kotlin/WASM Web ビルド、Decky バンドルおよびローカリゼーション チェック
- [セキュリティ ポリシー](../SECURITY.md) — 権限の境界と非公開の脆弱性レポート

## Android アプリ

Android アプリは、モバイル Web と同じ電話レイアウトを使用します: ダッシュボード、CPU、
計算ユニット、GPU、互換性、メモリとスワップ、ドライバーとパフォーマンス。
BC-250 で Web アクセスを開始し、電話機を同じネットワークに接続してペアリングします。
表示されたQRまたはアドレスを使用してください。アプリはセッションを記憶し、
理事会の証明書。デスクトップ ウィンドウは閉じたままにすることができます。

リリースの添付ファイルから APK をダウンロードし、携帯電話にインストールできるようにします。
Android が尋ねると、それが表示されます。 APK をインストールすると、電話クライアントのみがインストールされます。準備する
上記の手順を使用して、BC-250 で Web アクセスを個別に実行します。両方のデバイスの電源を入れたままにしてください
同じローカルネットワーク。 Android が開発との署名の競合を報告した場合
APK の場合は、リリース APK をインストールする前に、その開発コピーをアンインストールしてください。

![モバイル ダッシュボードとハードウェア コントロール](../../assets/screenshots/mobile/mobile-interface.png)

## 問題の報告

エラー ウィンドウには、診断コード (`BC250-UPSCALE-001` など)、エラーが発生した関数を識別する元のコード (`GPU-0142` など)、生のエラーとそのトレースバックが表示されます。

エラー ウィンドウで **この問題を報告** するか、**設定 › 診断 › レポートの送信** を使用します。アプリケーション内でレポート フォームが開き、コード、生のエラー、システム仕様、最近のエラーが入力されます。送信する前にすべてを確認できます。ホーム ディレクトリのパスは `~` に置き換えられます。フォームを送信できない場合は、回答が保持された状態でブラウザでフォームが開きます。このフォームは [ウェブ上](https://docs.google.com/forms/d/e/1FAIpQLSe3M1stf3bpCoorb4hCWFX9YC_TZ_Gv6WHWQDRe1AV5rJT6rA/viewform) からも入手できます。

このレポートには、すべてのディストリビューションで root なしで収集されたハードウェア診断も添付されています。これには、カーネルとヘッダー、ロードされたセンサー モジュールとそのカーネル メッセージ (NCT6687、amdgpu)、hwmon と `sensors` の読み取り値、カーネル ログの GPU とクラッシュ ライン、前回のブートの終了方法 (クリーン シャットダウンまたは突然のリセット)、`bc250-native-sleep` ステータス、サービス、パッケージ、最後のワークフロー ログの終わりが含まれます。カーネル ログがユーザーに対して閉じられると、デスクトップは polkit を通じてパスワードを 1 回要求します。フォームに対して大きすぎるレポートは、最も重要でない部分から順に自動的にトリミングされます。 **ブラウザで開く**でも全文がコピーされます。

レポートを送信する前に、レポートに添付されているものをすべて読むには、**設定 › 診断 › 完全な診断を表示** を開きます。すべてのセクション (カーネル、以前のブート、ブラック ボックス、センサー、GPU、サービス、構成、パッケージ、ログ) は展開可能で、タブに並べ替えたり、検索したり、ファイルとしてコピーまたは保存したりできます。端末は `bc250-control-center-cli diagnose --full` と同じものを出力します。

**設定 › 概要 › サポート › 既知のエラー** を選択すると、検索可能なガイドとモジュール セレクターを含むオフライン ハンドブックが開きます。各記事は検出されたディストリビューションを使用します。ソリューションはテキストとコピー可能なコマンドとして表示され、開発者向けのメモが別のタブに表示されます。一致するエラー ウィンドウは、関連記事へのリンクです。ハンドブックではコマンドが自動的に実行されることはありません。

GitHub での問題も歓迎です。ディストリビューション、カーネルのバージョン、ターミナル出力を含めてください。

非公開の脆弱性レポートについては、[セキュリティ ポリシー](../SECURITY.md) を参照してください。

## 安全性

オーバークロック、コンピューティング ユニットのロック解除、ファン制御の変更、BIOS のフラッシュは、システムを不安定にし、データの損失やボードの損傷を引き起こす可能性があります。一度に 1 つの設定を変更し、元に戻す方法を確保してください。アプリケーションのチェックでは一般的な間違いが検出されますが、保証はされません。

## クレジット

このプロジェクトは、BC-250 コミュニティの活動に基づいて構築されています。以下のプロジェクトはその作成者に属します。アプリケーションは、レビューされ固定されたワークフローを通じてそれらを統合します。ライセンスと各統合の範囲は、[サードパーティ通知](../THIRD_PARTY_NOTICES.md) に記載されています。

**GPU**
- [シアン-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor/tree/smu): GPU ガバナー
- [オベロンガバナー](https://gitlab.com/mothenjoyer69/oberon-governor): 代替ガバナー
- [bc250-gfx1013-fix](https://github.com/DryhoppedIPA/bc250-gfx1013-fix) および [bc250-steamos](https://github.com/keyboardspecialist/bc250-steamos): GFX1013 用カーネルおよび Mesa/RADV
- [linux-cachyos-bc250](https://github.com/MastaG/linux-cachyos-bc250): Arch および CachyOS 用のカーネルと Mesa/RADV
- [bc250-async-compute-bazzite](https://github.com/tri3gubki-ops/bc250-async-compute-bazzite): Bazzite 44 での非同期コンピューティング。カーネル 7.2 以降の Arch、CachyOS、および Fedora 用に RADV パッチも構築されています。

**アップスケーリング**
- [bc250-fsr4](https://github.com/dmorazasanchez/bc250-fsr4) および [bc250-fsr4-fork](https://github.com/daniel-h-0/bc250-fsr4-fork): OptiScaler クライアント、ゲームごとの FSR4
- [HelixSR](https://github.com/lonewolf0622/HelixSR): FSR 3.1 ゲームでの DLSS モデル E の再構築

**CPU および計算ユニット**
- [bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc): SMU を介した CPU の検出とチューニング
- [bc250-core-unlock](https://github.com/rw-r-r-0644/bc250-core-unlock) および [bc250-efi-core-unlock](https://github.com/Hexxeh/bc250-efi-core-unlock): コアのロック解除
- [bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): ACPI による CPU パフォーマンス状態
- [bc250-unofficial-community-guide](https://github.com/katzzero/bc250-unofficial-community-guide): 冷却、ファームウェア、診断に関するコミュニティ ガイド
- [bc250-cu-live-manager](https://github.com/WinnieLV/bc250-cu-live-manager)、[bc250-cu-live-manager-SteamOS](https://github.com/F5GO/bc250-cu-live-manager-SteamOS)、および [bc250-40cu-unlock](https://github.com/duggasco/bc250-40cu-unlock): コンピューティング ユニット

**センサー、メモリ、ファン**
- [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry): VRM テレメトリと I2C ガイドで使用される写真
- [bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): VRM レール テレメトリ カーネル モジュール (`bc250_vrm`、DKMS)
- [bc250-memory-dkms](https://github.com/Hexxeh/bc250-memory-dkms): GDDR6 チップ温度カーネル モジュール (`bc250_memory`、DKMS)
- [bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature): GDDR6 温度 SMU ペイロードおよびリーダー
- [bc250_memcfg](https://github.com/fanoush/bc250_memcfg): CMOS を介した VRAM サイズ
- [nct6687d](https://github.com/Fred78290/nct6687d): NCT センサーとファン PWM
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): cecd、Valve の HDMI-CEC デーモン

**電源管理**
- [bc250-native-sleep](https://github.com/movacx/bc250-native-sleep): ネイティブ ACPI S3 スリープ、S4 休止状態、クイック一時停止、および S5 USB ウェイク

**ファームウェア**
- [bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios): ストック P3.00 およびチップセット メニュー BIOS
- [AMD-BC-250-UEFI-v2.2-ファームウェア-メニュー-スクリプト](https://github.com/Forbidden-Darkness/AMD-BC-250-UEFI-v2.2-Firmware-Menu-Script): UEFI シェルおよび MeiMeiDXE v3
- [BC-250](https://github.com/kenavru/BC-250): ASRock のアップデート キット (P2.00 および P5.00) のミラー
- [bc250-custom-bios-logo](https://github.com/tmghd272/bc250-custom-bios-logo): カスタム ブート ロゴ

**関連プロジェクト** (アプリケーションでは使用されていません。ライセンスは GitHub によって報告されています)
- [bc250-bazzite-suite](https://github.com/RobertoTorino/bc250-bazzite-suite) (GPL-3.0): Bazzite セットアップ スイート
- [bc250-vcn-research](https://github.com/Shalasere/bc250-vcn-research) および [amdgpu-wddm](https://github.com/D-Ogi/amdgpu-wddm): VCN ビデオ エンコーディング リサーチとオープン Windows ドライバー (ライセンス宣言なし、リンクのみ)

### MastaG BC-250 統合 (`linux-cachyos-bc250`)

Arch Linux および CachyOS (Manjaro では決して有効になりません) では、BC250 Control Center は [MastaG の `linux-cachyos-bc250`](https://github.com/MastaG/linux-cachyos-bc250) リポジトリを明示的なオプトイン オプションとして統合します。すべてのパッケージは MastaG によって構築およびホストされます。コントロール センターは、検証済みのリポジトリ URL (`SigLevel = Optional TrustAll`) のみを構成し、依存関係チェックを使用して `pacman` を実行します。

- **カーネルとヘッダー:** `stable`、`rc`、および `bore` GFX1013 非同期計算と組み込み修正を備えた BC-250 バリアント (標準の CachyOS カーネルはブート フォールバックとしてインストールされたままになります)。
- **グラフィックスと Proton:** BC-250 Mesa/RADV パッケージとオプションの Proton BC-250 ビルド (`proton-cachyos-native-bc250`、`protonge-latest-bc250`、`proton-cachyos-slr-bc250`)、および Proton MastaG のゲームごとのプリセットに対応しました。
- **カーネル ブート パラメータ:** `amdgpu.bc250_cc_write_mode=3` (40-CU ロック解除)、`amdgpu.bc250_dynamic_uma=1`、`amdgpu.bc250_hdmi21=0`、`amdgpu.cs_relink_ms=0`、CH7218/DSC quirks、`amdgpu.bc250_cc_wgp_mask`、および `amdgpu.bc250_hdr10plus_vsif` の専用制御。
- **`pahole` 依存関係チェック:** [追加設定] > [互換性]** の BC-250 グラフィックス スタック行は、LTO カーネル ヘッダーに CachyOS のパッチ適用済み `pahole` が必要かどうかを検証します。存在しない場合は、カーネルのインストールを再試行する前に、**依存関係の準備** によってビルドおよびインストールされます。

## プロジェクトの構造

```text
bc250-control-center/
├── daemon/                   Rust hardware broker and telemetry
├── sdk/bc250cc/              Application services, domain and system adapters
├── sdk/contract/             Shared privileged contract
├── apps/                     Desktop, terminal, web, CLI and Decky interfaces
├── platform/                 System units, Polkit, distro scripts and helpers
├── packaging/                Arch, RPM and Debian package builders
├── tools/                    Installers, launchers, development and QA utilities
├── cloud/                    Cloudflare report endpoint
├── assets/                   Icons, screenshots and gallery
├── docs/                     Documentation and third-party notices
└── tests/                    Unit, integration and packaging checks
```

[ドキュメントインデックス](../README.md)、[ユーザーガイド](../USER_GUIDE.md)、を参照してください。
[アーキテクチャ](../ARCHITECTURE.md)、[開発ガイド](../DEVELOPMENT.md)、
セットアップ、レイヤー境界、開発コマンド用の [フロントエンド](../../apps/README.md)。
