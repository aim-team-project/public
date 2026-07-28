"""Generate NFR performance / load test checklist (non-developer friendly + k6)."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

GOAL_P95_LIGHT_MS = "2000"
GOAL_P95_HEAVY_MS = "5000"
GOAL_ERROR_RATE = "1%未満"

K6_DIR = "docs/scripts/k6"

HEADERS = [
    "テストID",
    "モジュール",
    "区分",
    "優先度",
    "テスト項目",
    "テスト目的",
    "対象API",
    "前提条件",
    "k6実行手順",
    "予想結果",
    "判定基準",
    "実際結果",
    "テスト人",
    "テスト時間",
    "備考",
]


def record_steps() -> str:
    return (
        "【結果の記録】\n"
        "1. k6 終了後の画面で次を控える:\n"
        "　・http_req_duration の avg / med / p(95)\n"
        "　・http_req_failed の割合\n"
        "　・checks の成功率\n"
        "2. Excel の「実際結果」に数値と合否を記入\n"
        "3. 異常時は備考に時刻・画面のコピー保存場所を残す"
    )


def prep_token_block() -> str:
    return (
        "【毎回の共通準備（ここから）】\n"
        "A. PowerShell を開く\n"
        "B. プロジェクト直下へ移動:\n"
        "　cd C:\\JIANG\\workspace\\rent-car\n"
        "C. 環境変数を読み込む:\n"
        "　. .\\docs\\scripts\\k6\\env.local.ps1\n"
        "D. トークンが切れていたら「共通準備」シートの手順で ID_TOKEN を取り直す\n"
        "【ここまで共通準備】\n"
    )


def run_k6(script: str, extra_env: str = "", run_args: str = "") -> str:
    cmd = f"k6 run {run_args}.\\{K6_DIR}\\{script}".replace("  ", " ")
    env_part = f"{extra_env}\n" if extra_env else ""
    return (
        f"{prep_token_block()}"
        f"{env_part}"
        f"1. 次のコマンドをコピーして PowerShell に貼り付け、Enter:\n"
        f"　{cmd}\n"
        f"2. 黒い画面に進捗（vus / iterations）が出ることを確認する\n"
        f"3. 終了まで待つ（途中で赤い error が連続したら Ctrl+C で停止し、備考に記録）\n"
        f"4. 終了サマリーが表示されたら数値を控える\n"
        f"5. {record_steps()}"
    )


INTRO_ROWS = [
    ["本資料の目的", "性能・負荷試験を、開発経験のない担当者でも手順どおり実施できるようにする"],
    ["対象環境", "dev / staging のみ。本番への負荷試験は原則禁止"],
    ["使う道具", "1) 会員Webアプリ 2) ブラウザ開発者ツール 3) k6"],
    ["シートの見方", "①k6インストール手順 → ②共通準備 → ③API一覧 → ④テスト一覧 の順で読む"],
    ["テスト一覧の列", "目的／前提／k6手順／予想結果／判定基準 を必ず埋めて合否判定する（判定は k6 結果で行う）"],
    ["スクリプト場所", f"リポジトリ内 {K6_DIR}（Excel と同じ docs 配下）"],
    ["暫定目標（軽量API p95）", f"{GOAL_P95_LIGHT_MS} ms"],
    ["暫定目標（重いAPI p95）", f"{GOAL_P95_HEAVY_MS} ms"],
    ["暫定目標（エラー率）", GOAL_ERROR_RATE],
    ["注意", "Stripe はテストモードのみ。本番カード・本番会員データ破壊禁止"],
    ["未記載APIの測り方", "API一覧の Method/Path を既存スクリプトの URL に置き換えて同様に実行する"],
]

K6_INSTALL_ROWS = [
    ["1", "目的", "Windows PC に負荷試験ツール k6 を入れる（管理者権限が必要な場合あり）"],
    [
        "2",
        "事前確認",
        "1. PC が社内ポリシーでソフトインストール可能か確認する\n"
        "2. インターネットに接続できること\n"
        "3. PowerShell が使えること（スタートメニューで「PowerShell」と検索）",
    ],
    [
        "3",
        "方法A（推奨）winget",
        "1. スタートメニュー → 「PowerShell」→ 右クリック → 「管理者として実行」\n"
        "2. 次のいずれかを入力して Enter（公式推奨）:\n"
        "　winget install k6 --source winget\n"
        "　または\n"
        "　winget install GrafanaLabs.k6\n"
        "　※ Grafana.k6 は誤り（見つかりません）。正しい ID は GrafanaLabs.k6\n"
        "3. 「Successfully installed」等の成功表示を待つ\n"
        "4. PowerShell を一度閉じて開き直す\n"
        "5. 確認コマンド:\n"
        "　k6 version\n"
        "6. バージョン番号（例: k6 v1.x.x / v2.x.x）が出れば成功"
    ],
    [
        "4",
        "方法B chocolatey",
        "Chocolatey が既にある場合のみ。管理者 PowerShell で:\n"
        "　choco install k6\n"
        "完了後 PowerShell を開き直し:\n"
        "　k6 version",
    ],
    [
        "5",
        "方法C インストーラ",
        "1. ブラウザで https://grafana.com/docs/k6/latest/set-up/install-k6/ を開く\n"
        "2. Windows 向けの案内に従いインストーラ（またはバイナリ）を入手する\n"
        "3. インストールウィザードを最後まで進める\n"
        "4. PowerShell を開き直して k6 version を実行",
    ],
    [
        "6",
        "うまくいかないとき",
        "・「k6 は認識されません」→ PC 再起動、または新しい PowerShell を開く\n"
        "・権限エラー → 管理者として実行、または情シスにインストール依頼\n"
        "・winget がない → 方法C（インストーラ）を使う\n"
        "・社内プロキシ → 情シスに k6 のオフライン導入を依頼",
    ],
    [
        "7",
        "完了条件",
        "どのディレクトリでも `k6 version` がバージョンを表示すること",
    ],
]

COMMON_PREP_ROWS = [
    [
        "1",
        "ファイル準備",
        "1. エクスプローラーで C:\\JIANG\\workspace\\rent-car\\docs\\scripts\\k6 を開く\n"
        "2. env.example.ps1 をコピーし、名前を env.local.ps1 にする\n"
        "3. メモ帳で env.local.ps1 を開く",
    ],
    [
        "2",
        "BASE_URL を書く",
        "1. 試験環境の API ベースURLを担当者から受け取る\n"
        "　例: https://xxxx.cloudfront.net/v1\n"
        "2. env.local.ps1 の BASE_URL= の右を書き換える\n"
        "3. 末尾は /v1。最後に / を付けない",
    ],
    [
        "3",
        "IDトークン取得（ブラウザ）",
        "※ログイン自体は Cognito（画面）で行い、API には ID Token を付けます。\n"
        "1. Chrome または Edge で会員アプリのログイン画面を開く\n"
        "2. 試験用 ACTIVE 会員でログインする\n"
        "3. キーボード F12 で開発者ツールを開く\n"
        "4. 「Network」（ネットワーク）タブを開く\n"
        "5. 画面を再読み込み（F5）、またはマイページ等を開く\n"
        "6. 一覧から auth/me や stations など API リクエストをクリック\n"
        "7. Headers（ヘッダー）内の Request Headers を見る\n"
        "8. Authorization: Bearer eyJ... の eyJ から始まる長い文字列をすべてコピー\n"
        "　（Bearer の後ろだけ。先頭の Bearer は含めない）\n"
        "9. env.local.ps1 の ID_TOKEN= に貼り付ける（両端の引用符内）\n"
        "10. 保存する\n"
        "注意: トークンは時間で無効になる。401 が出たら取り直す",
    ],
    [
        "4",
        "STATION_ID / VEHICLE_ID",
        "1. ログインした状態で予約画面を開き、駐車場を選ぶ\n"
        "2. F12 → Network で availability または reservations の応答を見る\n"
        "3. または管理画面で駐車場ID・車両IDを控える\n"
        "4. env.local.ps1 の STATION_ID / VEHICLE_ID に貼る\n"
        "5. 扇出試験用に複数駐車場がある場合は、後で STATION_IDS を別途設定する",
    ],
    [
        "5",
        "環境変数の読み込み",
        "PowerShell で:\n"
        "　cd C:\\JIANG\\workspace\\rent-car\n"
        "　. .\\docs\\scripts\\k6\\env.local.ps1\n"
        "「環境変数を読み込みました」と出ればOK\n"
        "※ 新しい PowerShell を開くたびに再実行が必要",
    ],
    [
        "6",
        "動作スモーク",
        "1. 環境変数読み込み後:\n"
        "　k6 run .\\docs\\scripts\\k6\\01_auth_me.js\n"
        "2. checks がほぼ成功し、大きな赤い失敗がなければ準備完了\n"
        "3. 失敗時: BASE_URL / ID_TOKEN / ネット接続を再確認\n"
        "　（ID_TOKEN に Bearer を含めない。eyJ から始める）",
    ],
]

API_CATALOG = [
    # Method, Path, 名称, 領域, 用途, 認証, 対応スクリプト/参考
    ["POST", "/v1/auth/sync", "ユーザー同期", "Login/Auth", "Cognito JWT を DB ユーザーに同期", "JWT", "01_auth_me.js"],
    ["GET", "/v1/auth/me", "会員セッション", "Login/Auth", "ログイン後の本人情報・member_status", "JWT", "01_auth_me.js"],
    ["GET", "/v1/auth/session", "セッション確認", "Login/Auth", "/me と同趣旨（FEほぼ未使用）", "JWT", "01_auth_me.js を流用"],
    ["POST", "/v1/registration/eligibility", "登録可否確認", "Registration", "メール重複・再開可否", "なし", "独自スクリプト化して計測"],
    ["POST", "/v1/registration/stripe/setup-intent", "SetupIntent作成", "Registration", "Stripe Customer+SetupIntent", "なし", "独自（Stripe負荷注意）"],
    ["POST", "/v1/registration/apply", "会員登録申請", "Registration", "書類・PW・Cognito作成を一括", "なし", "独自（重い・回数注意）"],
    ["GET", "/v1/stations", "ステーション一覧", "Vehicle Search", "駐車場一覧", "JWT", "02_stations.js"],
    ["GET", "/v1/stations/{station_id}", "ステーション詳細", "Vehicle Search", "単体取得", "JWT", "02 を Path 変更"],
    [
        "GET",
        "/v1/stations/{station_id}/availability",
        "空き車両確認",
        "Vehicle Search",
        "指定日時の空き車両",
        "JWT(ACTIVE)",
        "03_availability.js / 21_availability_fanout.js",
    ],
    ["GET", "/v1/pricing", "料金ルール", "Vehicle Search", "基本料金・単位料金", "JWT(ACTIVE)", "04_pricing.js"],
    ["POST", "/v1/reservations", "予約作成", "Reservation", "予約確定（Stripeオーソリ含む）", "JWT(ACTIVE)", "06_create_reservation.js"],
    ["GET", "/v1/reservations/current", "現在予約", "Reservation", "利用中など current", "JWT", "05_reservations_list.js"],
    ["GET", "/v1/reservations/upcoming", "今後の予約", "Reservation", "upcoming 一覧", "JWT", "05_reservations_list.js"],
    ["GET", "/v1/reservations/history", "利用履歴", "Reservation", "history 一覧", "JWT", "05_reservations_list.js"],
    ["GET", "/v1/reservations/{id}", "予約詳細", "Reservation", "詳細＋車両・決済", "JWT", "05 を Path 変更"],
    ["POST", "/v1/reservations/{id}/extend", "予約延長", "Reservation", "15/30/60分延長", "JWT", "06 を参考に独自"],
    ["GET", "/v1/reservations/{id}/cancel-preview", "キャンセル料プレビュー", "Cancel", "料金・猶予確認", "JWT", "07_cancel_reservation.js"],
    ["POST", "/v1/reservations/{id}/cancel", "予約キャンセル", "Cancel", "キャンセル実行", "JWT", "07_cancel_reservation.js"],
    ["POST", "/v1/reservations/{id}/start", "利用開始", "Use/Unlock", "GPS付き利用開始", "JWT(ACTIVE)", "実機/画面併用。k6は位置必須"],
    ["POST", "/v1/reservations/{id}/lock-command", "施錠解錠指令", "Use/Unlock", "lock/unlock", "JWT(ACTIVE)", "IoT依存。負荷は慎重に"],
    ["GET", "/v1/reservations/{id}/lock-status", "鍵状態", "Use/Unlock", "lock_state 等", "JWT(ACTIVE)", "ポーリング負荷に注意"],
    ["POST", "/v1/reservations/{id}/forgotten-unlock", "忘れ物解錠", "Use/Unlock", "返却後の解錠", "JWT(ACTIVE)", "条件付き"],
    ["POST", "/v1/reservations/{id}/forgotten-lock", "忘れ物施錠", "Use/Unlock", "再施錠", "JWT(ACTIVE)", "条件付き"],
    ["POST", "/v1/reservations/{id}/return", "返却確定", "Return/Payment", "返却・決済・施錠", "JWT(ACTIVE)", "GPS+チェックリスト必須"],
    [
        "POST",
        "/v1/payments/{payment_id}/receipt-download-url",
        "領収書URL発行",
        "Return/Payment",
        "ダウンロードURL発行",
        "JWT",
        "08_payment_receipt.js",
    ],
    ["GET", "/v1/payments/{payment_id}/receipt", "領収書メタ", "Return/Payment", "receipt_url 等", "JWT", "08 を参考"],
    ["GET", "/v1/members/me", "会員情報取得", "MyPage", "プロフィール等", "JWT", "01 を Path 変更"],
    ["PUT", "/v1/members/profile", "プロフィール更新", "MyPage", "個人情報保存", "JWT", "書込注意"],
    ["PATCH", "/v1/members/settings", "設定更新", "MyPage", "通知等設定", "JWT", "書込注意"],
    ["POST", "/v1/members/withdraw", "退会", "MyPage", "退会処理", "JWT", "破壊的。性能試験では原則禁止"],
    ["GET", "/v1/chargers", "充電器一覧", "Use/Unlock", "充電器一覧", "JWT", "02 を参考"],
    ["POST", "/v1/chargers/sessions/start", "充電開始", "Use/Unlock", "充電セッション開始", "JWT", "条件付き"],
    ["POST", "/v1/chargers/sessions/{id}/stop", "充電停止", "Use/Unlock", "充電停止", "JWT", "条件付き"],
    ["GET", "/v1/health", "ヘルスチェック", "Infra", "疎通確認（環境により差あり）", "なし", "超軽量確認用"],
    ["GET", "/v1/auth/admin/me", "管理者セッション", "Admin", "管理ログイン後セッション", "Admin JWT", "管理試験時"],
    ["GET", "/v1/admin/dashboard", "管理ダッシュボード", "Admin", "管理トップ集計", "Admin JWT", "管理試験時"],
    ["GET", "/v1/admin/reservations", "管理予約一覧", "Admin", "管理側予約一覧", "Admin JWT", "管理試験時"],
    ["GET", "/v1/admin/vehicles", "管理車両一覧", "Admin", "車両マスタ一覧", "Admin JWT", "管理試験時"],
    ["GET", "/v1/admin/stations", "管理駐車場一覧", "Admin", "駐車場マスタ一覧", "Admin JWT", "管理試験時"],
    [
        "GET",
        "/v1/admin/vehicles/{id}/telemetry/export",
        "テレメトリCSV",
        "Admin",
        "CSV出力",
        "Admin JWT",
        "データ量大に注意",
    ],
]

REVIEW_FINDINGS = [
    ["2026-07-24", "全体", "性能・負荷（非機能）テスト初版"],
    ["2026-07-24", "改訂", "非開発者向け詳細手順・k6シート・API一覧・主要業務API中心に再構成"],
    ["対象", "環境", "主に AWS dev／staging。本番相当負荷は staging 推奨"],
    ["対象外", "機能正しさ", "業務正しさは RSV/RLD/RTN/USE/MYP/LOGIN 等の UI リスト側"],
    ["注意", "SLA", "公式数値SLA未定義。閾値はMVP暫定（要合意）"],
    ["注意", "RDS", "dev は db.t4g.micro・Proxyなし。接続枯渇に注意"],
    ["注意", "Lambda", "Provisioned Concurrency なし。コールドスタートを記録"],
    ["注意", "ログイン", "画面ログインは Cognito。API 計測は ID Token + /auth/sync /auth/me"],
    ["ボトルネック", "availability", "地図ピンでステーション数分の並列GET"],
    ["ボトルネック", "予約一覧", "current+upcoming+history の3本"],
    ["ボトルネック", "予約確定", "Stripe sidecar Invoke＋オーソリ"],
]


def tests() -> list[list[str]]:
    light = GOAL_P95_LIGHT_MS
    heavy = GOAL_P95_HEAVY_MS
    err = GOAL_ERROR_RATE

    return [
        [
            "NFR-001",
            "0.事前準備",
            "準備",
            "最高",
            "試験環境・k6・アカウント準備",
            "以降の性能試験を計測できる状態にする",
            "（準備のみ）",
            "・dev/staging の会員アプリURLと API BASE_URL が分かる\n"
            "・試験用 ACTIVE 会員（メール/パスワード）がある\n"
            "・Stripe はテストモード",
            "1. 「k6インストール手順」シートを上から実施し、k6 version が通ることを確認\n"
            "2. 「共通準備」シートを実施し、env.local.ps1 を作成\n"
            "3. 会員アプリに試験アカウントでログインできることを確認\n"
            "4. 本ケースの実際結果に「準備完了」と記入",
            "k6 が動き、試験会員でログインできる",
            "次をすべて満たす:\n"
            "□ k6 version 成功\n"
            "□ 試験会員ログイン成功\n"
            "□ env.local.ps1 に BASE_URL が入っている",
            "",
            "",
            "",
            "本番負荷禁止",
        ],
        [
            "NFR-002",
            "0.事前準備",
            "準備",
            "最高",
            "IDトークン取得と疎通確認",
            "k6 から認証付き API を呼べることを確認する",
            "POST /v1/auth/sync\nGET /v1/auth/me",
            "NFR-001 完了。ACTIVE 会員でログイン可能",
            "1. 「共通準備」のトークン取得手順で ID_TOKEN を env.local.ps1 に設定\n"
            "2. PowerShell:\n"
            "　cd C:\\JIANG\\workspace\\rent-car\n"
            "　. .\\docs\\scripts\\k6\\env.local.ps1\n"
            "3. 実行:\n"
            "　k6 run .\\docs\\scripts\\k6\\01_auth_me.js\n"
            "4. k6 サマリーを確認し記録",
            "checks 成功。sync は 200/201、me は 200。大きな失敗がない",
            "□ http_req_failed がほぼ0\n"
            "□ checks 成功率 100% に近い",
            "",
            "",
            "",
            "401 のときはトークン再取得",
        ],
        [
            "NFR-010",
            "1.Login/Auth",
            "性能",
            "最高",
            "ログイン後セッション取得（sync + me）",
            "ログイン直後に必ず通る API の応答時間を測る",
            "POST /v1/auth/sync\nGET /v1/auth/me",
            "NFR-002 完了。有効な ID_TOKEN",
            run_k6("01_auth_me.js"),
            f"p95 ≦ {light} ms。5xx なし。checks 成功",
            f"□ p(95) ≦ {light} ms\n□ http_req_failed ≦ 1%",
            "",
            "",
            "",
            "画面ログイン（Cognito）自体は別計測。本ケースは API 側",
        ],
        [
            "NFR-011",
            "1.Vehicle Search",
            "性能",
            "最高",
            "ステーション一覧取得",
            "車両検索の入口 API の応答時間を測る",
            "GET /v1/stations",
            "有効な ID_TOKEN。ACTIVE 会員",
            run_k6("02_stations.js"),
            f"p95 ≦ {light} ms。200 応答",
            f"□ p(95) ≦ {light} ms\n□ 失敗率 {err}\n□ 5xx なし",
            "",
            "",
            "",
            "",
        ],
        [
            "NFR-012",
            "1.Vehicle Search",
            "性能",
            "最高",
            "空き車両検索（availability）",
            "地図・予約で最も重くなりやすい検索 API を測る",
            "GET /v1/stations/{station_id}/availability",
            "・ID_TOKEN 有効\n・env.local.ps1 の STATION_ID 設定済み\n・対象駐車場に車両がある",
            "【追加確認】env.local.ps1 の STATION_ID が空でないこと（空なら共通準備シートへ戻る）\n"
            + run_k6("03_availability.js"),
            f"p95 ≦ {heavy} ms。200 応答。極端なタイムアウトなし",
            f"□ p(95) ≦ {heavy} ms（超過時は備考に実測値と車両数を記録し要検討）\n"
            f"□ 失敗率 {err}\n"
            "□ タイムアウト多発なし",
            "",
            "",
            "",
            "遅い場合は不具合候補として記録",
        ],
        [
            "NFR-013",
            "1.Vehicle Search",
            "性能",
            "高",
            "料金ルール取得",
            "予約前の料金表示 API を測る",
            "GET /v1/pricing",
            "ID_TOKEN 有効。STATION_ID があるとより実利用に近い",
            run_k6("04_pricing.js"),
            f"p95 ≦ {light} ms",
            f"□ p(95) ≦ {light} ms\n□ 失敗率 {err}",
            "",
            "",
            "",
            "",
        ],
        [
            "NFR-014",
            "1.Reservation",
            "性能",
            "最高",
            "予約一覧3本（current/upcoming/history）",
            "利用タブ・一覧が呼ぶ3 API の応答を測る",
            "GET /v1/reservations/current\n"
            "GET /v1/reservations/upcoming\n"
            "GET /v1/reservations/history",
            "ID_TOKEN 有効。可能なら予約データがある会員",
            run_k6("05_reservations_list.js"),
            f"各リクエスト p95 ≦ {light} ms 目安。5xx なし",
            f"□ 全体 p(95) がおおむね {light} ms 以内（history はやや遅くても可、備考に記録）\n"
            f"□ 失敗率 {err}",
            "",
            "",
            "",
            "画面は3本並列呼び出し",
        ],
        [
            "NFR-015",
            "1.Reservation",
            "性能",
            "最高",
            "予約作成",
            "予約確定（Stripe オーソリ含む）の応答時間を測る",
            "POST /v1/reservations",
            "・ID_TOKEN / STATION_ID / VEHICLE_ID 設定済み\n"
            "・カード登録済み ACTIVE 会員\n"
            "・対象日時に空きがある\n"
            "・Stripe テストモード",
            "1. STATION_ID と VEHICLE_ID を確認\n"
            "2. 環境変数読込\n"
            "3. 実行（既定5回。枠を自動でずらす）:\n"
            "　k6 run .\\docs\\scripts\\k6\\06_create_reservation.js\n"
            "4. 画面に CREATED_RESERVATION_ID=... が出たら控える（キャンセル試験で使用）\n"
            "5. k6 結果を記録\n"
            f"6. {record_steps()}",
            f"成功時 p95 ≦ {heavy} ms。業務エラー以外でタイムアウトしない",
            f"□ 成功レスポンス（201）の p(95) ≦ {heavy} ms（失敗が多い場合は前提データを見直す）\n"
            "□ システム5xxが多発しない",
            "",
            "",
            "",
            "二重予約防止で 409 等は業務上あり得る。備考に件数を書く",
        ],
        [
            "NFR-016",
            "1.Cancel",
            "性能",
            "最高",
            "予約キャンセル（preview + cancel）",
            "キャンセル料確認とキャンセル実行の応答を測る",
            "GET /v1/reservations/{id}/cancel-preview\n"
            "POST /v1/reservations/{id}/cancel",
            "・キャンセル可能な BOOKED 予約がある\n"
            "・env.local.ps1 の RESERVATION_ID にそのIDを設定\n"
            "・（無ければ NFR-015 で作成したIDを使う）",
            "1. メモ帳で RESERVATION_ID を設定して保存\n"
            "2. . .\\docs\\scripts\\k6\\env.local.ps1\n"
            "3. k6 run .\\docs\\scripts\\k6\\07_cancel_reservation.js\n"
            "4. 1回成功すると同じIDでは再実行不可。追加試験は新しい予約を用意\n"
            f"5. {record_steps()}",
            f"preview/cancel ともおおむね p95 ≦ {heavy} ms。200 応答",
            f"□ p(95) ≦ {heavy} ms\n□ cancel 成功（200）\n□ 失敗率 {err}",
            "",
            "",
            "",
            "破壊的操作。必要数だけ実行",
        ],
        [
            "NFR-017",
            "1.Payment",
            "性能",
            "高",
            "領収書ダウンロードURL発行",
            "決済完了後の領収書 API を測る",
            "POST /v1/payments/{payment_id}/receipt-download-url",
            "・支払い完了（CAPTURED）の payment_id がある\n"
            "・env.local.ps1 の PAYMENT_ID を設定\n"
            "・無い場合は機能試験で返却・決済済みデータを用意してから実施",
            "1. PAYMENT_ID を設定して保存\n"
            "2. 環境変数読込\n"
            "3. k6 run .\\docs\\scripts\\k6\\08_payment_receipt.js\n"
            f"4. {record_steps()}",
            f"p95 ≦ {heavy} ms。200 応答",
            f"□ p(95) ≦ {heavy} ms\n□ 失敗率 {err}",
            "",
            "",
            "",
            "データが無ければ「スキップ」と理由を記入",
        ],
        [
            "NFR-018",
            "1.Reservation",
            "性能",
            "中",
            "予約詳細取得",
            "詳細画面 API の応答を測る（スクリプト流用）",
            "GET /v1/reservations/{id}",
            "有効な予約IDがある。ID_TOKEN 有効",
            "【方法A（推奨・人手）】\n"
            "1. 会員アプリで予約詳細を開ける予約を用意する\n"
            "2. F12 → Network を開く\n"
            "3. 予約詳細画面を開き、reservations/（ID） の行を探す\n"
            "4. 同じ画面を10回再読み込みし、各回の Time（所要時間）を控える\n"
            "5. 平均と最大を実際結果に記入する\n"
            "【方法B（k6）】\n"
            "1. 02_stations.js をコピーして 05b_reservation_detail.js を作る\n"
            "2. URL を `${baseUrl()}/reservations/ここに予約ID` に書き換える\n"
            "3. k6 run で実行しサマリーを記録する\n"
            f"4. {record_steps()}",
            f"p95 ≦ {light} ms 目安",
            f"□ p(95) ≦ {light} ms\n□ 200 応答",
            "",
            "",
            "",
            "API一覧の「流用」手順の練習ケース",
        ],
        [
            "NFR-020",
            "2.同時負荷",
            "負荷",
            "最高",
            "読取中心の同時アクセス",
            "複数人が同時に一覧系APIを使う状況を再現する",
            "GET /v1/auth/me\nGET /v1/stations\nGET /v1/reservations/upcoming\nGET /v1/reservations/history",
            "NFR-010〜014 の単体が通っている。同時ユーザーほぼ他にいない時間帯が望ましい",
            "1. 環境変数読込\n"
            "2. 実行（同時5・3分）:\n"
            "　k6 run --vus 5 --duration 3m .\\docs\\scripts\\k6\\20_read_mix_load.js\n"
            f"3. {record_steps()}",
            f"エラー率 {err}。p95 が単体より極端に悪化しない（目安2倍以内）",
            f"□ http_req_failed が {err}\n"
            "□ 試験後もサービスが使える",
            "",
            "",
            "",
            "最初は vus=3 でも可。問題なければ5→10へ",
        ],
        [
            "NFR-021",
            "2.同時負荷",
            "負荷",
            "最高",
            "空き検索の扇出負荷（地図相当）",
            "地図表示で駐車場数だけ availability が飛ぶ負荷を再現する",
            "GET /v1/stations/{id}/availability × N",
            "・複数の station_id を控えている\n"
            "・PowerShell で STATION_IDS を設定できる",
            "1. 駐車場IDをカンマ区切りで用意（例: id1,id2,id3）\n"
            "2. 環境変数読込後:\n"
            "　$env:STATION_IDS=\"id1,id2,id3\"\n"
            "3. 実行:\n"
            "　k6 run --vus 3 --duration 2m .\\docs\\scripts\\k6\\21_availability_fanout.js\n"
            "4. 使用したステーション数 N を備考に必ず書く\n"
            f"5. {record_steps()}",
            "5xx が多発しない。応答が極端に劣化し続けない",
            "□ 失敗率が過大でない（目安5%未満から観察）\n"
            "□ N（ステーション数）を記録済み",
            "",
            "",
            "",
            "最大のFE増幅要因",
        ],
        [
            "NFR-022",
            "2.同時負荷",
            "負荷",
            "高",
            "予約作成の軽い同時実行",
            "予約作成が同時に走ってもシステムが落ちないことを確認する",
            "POST /v1/reservations",
            "・十分な空き枠\n・STATION_ID / VEHICLE_ID 設定\n・Stripe テスト可\n・同時は少なめから",
            "1. 環境変数読込\n"
            "2. まず低負荷:\n"
            "　k6 run --vus 2 --iterations 4 .\\docs\\scripts\\k6\\06_create_reservation.js\n"
            "3. 問題なければ vus 3〜5 で短い時間再実行\n"
            "4. 作成された予約は後でキャンセルして片付け\n"
            f"5. {record_steps()}",
            "致命的5xxなし。二重予約にならない。落ちない",
            "□ システム障害（連続5xx）なし\n"
            "□ 同一枠の二重確保が起きない（409等で拒否される）\n"
            "□ 試験後にアプリが操作できる",
            "",
            "",
            "",
            "正しさ＋負荷。件数は最小限",
        ],
        [
            "NFR-023",
            "2.同時負荷",
            "負荷",
            "中",
            "スパイク（急増）",
            "アクセスが急に増えても回復できることを見る",
            "読取系（20_read_mix_load.js）",
            "NFR-020 実施済み",
            "1. 実行:\n"
            "　k6 run --vus 2 --duration 1m .\\docs\\scripts\\k6\\20_read_mix_load.js\n"
            "2. 続けて:\n"
            "　k6 run --vus 15 --duration 3m .\\docs\\scripts\\k6\\20_read_mix_load.js\n"
            "3. 戻す:\n"
            "　k6 run --vus 2 --duration 1m .\\docs\\scripts\\k6\\20_read_mix_load.js\n"
            f"4. {record_steps()}",
            "一時的な遅延は許容。永久障害にならない。回復後にエラー率が戻る",
            "□ 急増中にサービス全断がない\n"
            "□ 回復後の失敗率が急増前に近い",
            "",
            "",
            "",
            "Provisioned Concurrency なし前提",
        ],
        [
            "NFR-040",
            "4.通しシナリオ",
            "負荷",
            "最高",
            "会員ハッピーパス混在（検索→予約→一覧→キャンセル）",
            "主要業務APIを一連で通し、実利用に近い性能を確認する",
            "GET /auth/me\nGET /stations\nGET .../availability\nGET /pricing\n"
            "POST /reservations\nGET /reservations/upcoming\n"
            "GET .../cancel-preview\nPOST .../cancel",
            "・STATION_ID / VEHICLE_ID 設定\n・空き枠十分\n・Stripe テスト可\n・同時は1から",
            "1. 環境変数読込\n"
            "2. 実行:\n"
            "　k6 run .\\docs\\scripts\\k6\\30_happy_path.js\n"
            "3. 問題なければ:\n"
            "　k6 run --vus 2 --iterations 2 .\\docs\\scripts\\k6\\30_happy_path.js\n"
            "4. 作成残骸がないか予約一覧で確認し、必要なら手動キャンセル\n"
            f"5. {record_steps()}",
            f"全体エラー率 {err}。致命的5xxなし。主要ステップが暫定目標内",
            f"□ http_req_failed が {err} 目安\n"
            "□ 予約作成〜キャンセルが通る\n"
            "□ 試験後データが酷く残っていない",
            "",
            "",
            "",
            "最重要の総合シナリオ",
        ],
        [
            "NFR-041",
            "4.通しシナリオ",
            "負荷",
            "高",
            "読取偏重＋書込少量",
            "実運用に近い比率で安定性を見る",
            "読取: 20_read_mix_load.js\n書込: 06_create_reservation.js（少量）",
            "NFR-020 / NFR-015 が通っている",
            "1. 読取を先に開始（別PowerShellでも可）:\n"
            "　k6 run --vus 5 --duration 5m .\\docs\\scripts\\k6\\20_read_mix_load.js\n"
            "2. 読取の途中で書込を少量:\n"
            "　k6 run --vus 1 --iterations 2 .\\docs\\scripts\\k6\\06_create_reservation.js\n"
            "3. 両方の k6 結果を記録\n"
            "4. 作成予約をキャンセルして片付け\n"
            f"5. {record_steps()}",
            "読取全体が書込失敗で巻き込まれない。システムが落ちない",
            "□ 読取の失敗率が許容内\n"
            "□ 書込失敗があっても読取が全滅しない",
            "",
            "",
            "",
            "",
        ],
        [
            "NFR-050",
            "5.画面体感（参考）",
            "性能",
            "中",
            "予約地図の初期表示（人手計測）",
            "API数値だけでなく画面体感も記録する",
            "内部: stations + availability×N",
            "ACTIVE会員。ステーション複数",
            "1. 会員アプリにログイン\n"
            "2. ストップウォッチ（スマホ時計で可）を用意\n"
            "3. 予約タブを開き、日時を選んだ瞬間に開始\n"
            "4. 地図/空き表示が完了したら停止\n"
            "5. 秒数を実際結果に記入（3回測って平均）",
            "体感で十数秒以内を目安（件数依存）。終わらないスピナーにならない",
            "□ 3回計測して記録\n□ 無限スピナーなし\n□ 異常に遅い場合は NFR-021 と突き合わせ",
            "",
            "",
            "",
            "k6ではなく人手。参考指標",
        ],
        [
            "NFR-070",
            "6.回復",
            "負荷",
            "高",
            "負荷終了後の回復確認",
            "負荷を止めたあと平常に戻ることを確認する",
            "GET /v1/auth/me 等（01_auth_me.js）",
            "NFR-020〜023 のいずれか実施後",
            "1. すべての k6 を止める（実行中ウィンドウで Ctrl+C）\n"
            "2. 5〜10分待つ\n"
            "3. k6 run .\\docs\\scripts\\k6\\01_auth_me.js\n"
            "4. NFR-010 の結果と比べる\n"
            f"5. {record_steps()}",
            "p95・エラー率が負荷前に近い",
            "□ 単体試験と同程度まで回復\n□ 残留エラー増なし",
            "",
            "",
            "",
            "",
        ],
    ]


ENV_ROWS = [
    ["試験環境", "dev / staging（本番直は禁止推奨）。URL・リージョンを記入"],
    ["計測ツール", "k6（本リスト標準）。スクリプトは docs/scripts/k6"],
    ["認証", "会員画面で Cognito ログイン → ID Token を k6 の Authorization に使用"],
    ["暫定目標（軽量API p95）", f"{GOAL_P95_LIGHT_MS} ms"],
    ["暫定目標（重いAPI p95）", f"{GOAL_P95_HEAVY_MS} ms"],
    ["暫定目標（エラー率）", GOAL_ERROR_RATE],
    ["同時ユーザー目安", "読取 3〜5 から開始。予約作成は 1〜2 から"],
    ["判定方法", "各テストケースは k6 の p95・失敗率・checks で合否判定する"],
    ["データ注意", "試験後に予約ゴミを整理。本番カード禁止"],
]

CHANGELOG = [
    ["2026-07-24", "全体", "性能・負荷テストケース初版"],
    [
        "2026-07-24",
        "全体",
        "非開発者向けに改訂: k6インストール、共通準備、API一覧、詳細手順、判定基準を追加",
    ],
    [
        "2026-07-24",
        "テスト一覧",
        "AWS CloudWatch監視項目列を削除。合否は k6 結果で判定",
    ],
]


def style_header(ws, row: int, col_count: int) -> None:
    fill = PatternFill("solid", fgColor="1F4E79")
    font = Font(color="FFFFFF", bold=True)
    for col in range(1, col_count + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def autosize(ws, max_width: int = 48) -> None:
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        max_len = 0
        for row in range(1, min(ws.max_row, 250) + 1):
            value = ws.cell(row=row, column=col).value
            if value is None:
                continue
            # multiline: use longest line
            for line in str(value).splitlines():
                max_len = max(max_len, min(max_width, len(line) + 2))
        ws.column_dimensions[letter].width = max(12, max_len)


def style_body(ws, min_row: int = 2) -> None:
    for row in ws.iter_rows(min_row=min_row, max_row=ws.max_row):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
        ws.row_dimensions[row[0].row].height = min(180, 18 + 12 * str(row[0].value or "").count("\n"))


def add_kv_sheet(wb: Workbook, title: str, headers: list[str], rows: list[list[str]]) -> None:
    ws = wb.create_sheet(title)
    ws.append(headers)
    style_header(ws, 1, len(headers))
    for row in rows:
        ws.append(row)
    style_body(ws)
    ws.freeze_panes = "A2"
    autosize(ws)


def main() -> None:
    wb = Workbook()

    # はじめに
    intro = wb.active
    intro.title = "はじめに"
    intro.append(["項目", "内容"])
    style_header(intro, 1, 2)
    for row in INTRO_ROWS:
        intro.append(row)
    style_body(intro)
    autosize(intro)

    add_kv_sheet(wb, "k6インストール手順", ["順番", "項目", "内容"], K6_INSTALL_ROWS)
    add_kv_sheet(wb, "共通準備", ["順番", "項目", "内容"], COMMON_PREP_ROWS)

    api = wb.create_sheet("API一覧")
    api_headers = ["Method", "Path", "API名称", "領域", "用途", "認証", "k6スクリプト/測り方"]
    api.append(api_headers)
    style_header(api, 1, len(api_headers))
    for row in API_CATALOG:
        api.append(row)
    style_body(api)
    api.freeze_panes = "A2"
    api.auto_filter.ref = f"A1:{get_column_letter(len(api_headers))}{api.max_row}"
    autosize(api)

    ws = wb.create_sheet("テスト一覧")
    ws.append(HEADERS)
    style_header(ws, 1, len(HEADERS))
    case_rows = tests()
    for row in case_rows:
        ws.append(row)
    style_body(ws)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(HEADERS))}{ws.max_row}"
    # Wider columns for procedure fields
    for col_letter, width in {
        "A": 12,
        "B": 16,
        "C": 10,
        "D": 10,
        "E": 28,
        "F": 28,
        "G": 36,
        "H": 36,
        "I": 56,
        "J": 32,
        "K": 36,
        "L": 20,
        "M": 12,
        "N": 14,
        "O": 24,
    }.items():
        ws.column_dimensions[col_letter].width = width
    for r in range(2, ws.max_row + 1):
        ws.row_dimensions[r].height = 140

    env = wb.create_sheet("テスト環境・目標")
    env.append(["項目", "内容"])
    style_header(env, 1, 2)
    for row in ENV_ROWS:
        env.append(row)
    style_body(env)
    autosize(env)

    log = wb.create_sheet("更新履歴")
    log.append(["日付", "対象", "内容"])
    style_header(log, 1, 3)
    for row in CHANGELOG:
        log.append(row)
    autosize(log)

    review = wb.create_sheet("review")
    review.append(["日付", "対象", "内容"])
    style_header(review, 1, 3)
    for row in REVIEW_FINDINGS:
        review.append(row)
    style_body(review)
    autosize(review)

    # Desired order
    order = [
        "はじめに",
        "k6インストール手順",
        "共通準備",
        "API一覧",
        "テスト一覧",
        "テスト環境・目標",
        "更新履歴",
        "review",
    ]
    for idx, name in enumerate(order):
        wb.move_sheet(name, offset=idx - wb.sheetnames.index(name))

    out = Path(__file__).resolve().parents[1] / "nfr_performance_load_test_checklist.xlsx"
    wb.save(out)
    print(f"saved: {out}")
    print(f"test cases: {len(case_rows)}")
    print(f"api rows: {len(API_CATALOG)}")


if __name__ == "__main__":
    main()
