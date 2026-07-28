"""Generate unified テスト環境 / 準備データ Excel (2 sheets only)."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# 機能分類（7つの UI テスト Excel に対応）
# 登録=REG / 予約=RSV / 一覧詳細=RLD / 利用=USE / 返却=RTN / マイページ=MYP / ログイン=LOGIN

ENV_SHEET_HEADERS = ["項目", "内容"]

ENV_ROWS = [
    [
        "端末",
        "スマートフォン（カメラ付き）推奨。PCでも利用可（撮影可能であれば可）",
    ],
    [
        "OS",
        "iOS最新版 / Android最新版",
    ],
    [
        "ブラウザ",
        "Safari（iOS）、Chrome（Android）最新版、LINEアプリ内ブラウザ",
    ],
    [
        "ネットワーク",
        "モバイル回線またはWi-Fi（安定した通信環境）",
    ],
]

DATA_SHEET_HEADERS = ["項目", "機能", "内容"]

# 項目 / 機能 / 内容
DATA_ROWS = [
    [
        "カメラ権限",
        "登録",
        "撮影テスト前に許可されていることを確認",
    ],
    [
        "テスト用書類",
        "登録",
        "撮影可能な有効な運転免許証（表面・裏面・厚み）",
    ],
    [
        "Stripeテストカード",
        "登録",
        "カード番号：4242 4242 4242 4242、有効期限：未来日付（例：12/34）、CVC：123",
    ],
    [
        "会員メール",
        "登録",
        "申請受付メールを受信可能な未登録メールアドレス",
    ],
    [
        "管理者メール",
        "登録",
        "テナント設定の contact_email（審査通知の宛先。実施時に実アドレスを記入）",
    ],
    [
        "ACTIVE 会員",
        "全体（登録以外）",
        "会員ステータス ACTIVE。メール／パスワードが分かる。予約・利用・一覧・マイページ・ログイン成功系で必須",
    ],
    [
        "非 ACTIVE 会員",
        "予約／ログイン",
        "UNAPPROVED 等の非 ACTIVE アカウント（RSV-003、LOGIN-022 等）。/app/* に入れずログイン拒否または審査中案内",
    ],
    [
        "駐車場・車両データ",
        "予約／利用／返却",
        "管理画面で駐車場・車両が登録され、対象日時に空きがあること。営業時間外テスト用の設定があるとよい（RSV-033）",
    ],
    [
        "位置情報",
        "予約／利用／返却",
        "利用開始・返却確定は GPS 必須。許可／拒否／駐車場付近／圏外（離れた場所）の各パターンを用意。予約の現在地は任意（拒否でも予約本体は可）",
    ],
    [
        "追加運転者用メール",
        "予約",
        "ACTIVE 会員（RSV-049）／存在しないメール（RSV-050）／UNAPPROVED（RSV-050B）／予約者本人メール（RSV-050A）",
    ],
    [
        "これからの予約用データ",
        "一覧詳細",
        "未来の「予約済」（BOOKED）が1件以上。並び確認用に2件あるとよい（RLD-020/021）",
    ],
    [
        "利用中データ",
        "一覧詳細／利用",
        "解錠済み「利用中」（USING）。一覧の「これからの予約／履歴」には出ず、「利用する」タブ側に出る（RLD-022、USE）",
    ],
    [
        "履歴データ（返却済）",
        "一覧詳細／返却",
        "返却済み（RETURNED）。確定料金あり。領収書用は支払い完了（CAPTURED）のもの（RLD-030/060、RTN）",
    ],
    [
        "履歴データ（キャンセル）",
        "一覧詳細",
        "キャンセル済み（CANCELLED）。詳細にキャンセル日時が出る場合あり（RLD-031/067）。cancelled_at 用 DB migrate 済みであること",
    ],
    [
        "履歴データ（ノーショー）",
        "一覧詳細",
        "NO_SHOW。未決済（RLD-035/065）と決済完了 CAPTURED（RLD-066）を用意できるとよい",
    ],
    [
        "開始間近の予約済",
        "一覧詳細／利用",
        "利用開始1時間以内の BOOKED。一覧と「利用する」タブの両方に出ることがある（RLD-025、USE）",
    ],
    [
        "キャンセル（無料）",
        "一覧詳細／予約",
        "開始前などキャンセル料なしの BOOKED（RLD-040、RSV-074）",
    ],
    [
        "キャンセル（猶予内）",
        "一覧詳細",
        "開始直後・無料猶予内。1分以上経過で猶予案内（RLD-041）。0分経過は無料案内のみ（RLD-048）",
    ],
    [
        "キャンセル（有料）",
        "一覧詳細／予約",
        "開始後・猶予超過で未利用。占有料金の案内が出る（RLD-042、RSV-075）",
    ],
    [
        "キャンセル不可（再試行）",
        "一覧詳細",
        "すでにキャンセル済み等で一覧が古い状態（RLD-047）。別端末で先にキャンセルする等",
    ],
    [
        "利用開始用予約",
        "利用",
        "①開始10分前以降で未解錠 ②開始約1時間前（もうすぐ利用可能） ③開始10分より前（解錠不可）を用意できるとよい（USE）",
    ],
    [
        "忘れ物解錠用データ",
        "利用",
        "返却直後（30分以内）／すでに1回解錠済み／返却から31分以上、のパターン（USE）",
    ],
    [
        "返却・精算用データ",
        "返却",
        "利用中の予約（返却手続き可能）。決済完了後の領収書確認用に CAPTURED 履歴もあるとよい（RTN）",
    ],
    [
        "退会テスト用会員",
        "マイページ",
        "使い捨て可能な ACTIVE 会員。進行中予約・未払なし（MYP-052/053）。退会後は再利用不可の想定",
    ],
    [
        "退会拒否用（予約中）",
        "マイページ",
        "BOOKED または USING の予約がある会員（MYP-054）。日本語エラー ACTIVE_RESERVATION_EXISTS",
    ],
    [
        "退会拒否用（未払）",
        "マイページ",
        "未払い（payment AUTHORIZED / FAILED 等）がある会員。進行中予約はないこと（MYP-055）",
    ],
    [
        "ACTIVE会員（ログイン）",
        "ログイン",
        "メール／パスワードが分かる ACTIVE 会員（LOGIN-010 等）。会員／管理の取り違え確認用にも使用",
    ],
    [
        "審査中会員",
        "ログイン",
        "UNAPPROVED アカウント（LOGIN-022）。「会員登録は審査中です…」の確認用",
    ],
    [
        "否認会員",
        "ログイン",
        "否認（REJECTED）されたアカウント（LOGIN-023）。実否認フロー後は Cognito 削除＋メールマスクのため、文言は環境により「申請を…」「登録されていない…」等になる場合あり",
    ],
    [
        "停止／未完了会員",
        "ログイン",
        "SUSPENDED 等 ACTIVE 以外（審査・否認以外）。LOGIN-024。再現できる場合のみ",
    ],
    [
        "管理者アカウント",
        "ログイン／管理",
        "管理画面ログイン用（LOGIN-070/071）。会員の /login では拒否されること（LOGIN-040）",
    ],
    [
        "パスワード再設定用メール",
        "ログイン",
        "確認コードを受信できる ACTIVE 会員メール（LOGIN-050〜059）。会員は先に /login を開いてから再設定へ",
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


def autosize(ws, max_width: int = 60) -> None:
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        max_len = 0
        for row in range(1, min(ws.max_row, 200) + 1):
            value = ws.cell(row=row, column=col).value
            if value is None:
                continue
            max_len = max(max_len, min(max_width, len(str(value)) + 2))
        ws.column_dimensions[letter].width = max(12, max_len)


def style_body(ws) -> None:
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def main() -> None:
    wb = Workbook()

    env = wb.active
    env.title = "テスト環境"
    env.append(ENV_SHEET_HEADERS)
    style_header(env, 1, len(ENV_SHEET_HEADERS))
    for row in ENV_ROWS:
        env.append(row)
    style_body(env)
    env.freeze_panes = "A2"
    autosize(env)

    data = wb.create_sheet("準備データ")
    data.append(DATA_SHEET_HEADERS)
    style_header(data, 1, len(DATA_SHEET_HEADERS))
    for row in DATA_ROWS:
        data.append(row)
    style_body(data)
    data.freeze_panes = "A2"
    data.auto_filter.ref = f"A1:{get_column_letter(len(DATA_SHEET_HEADERS))}{data.max_row}"
    autosize(data)

    out = Path(__file__).resolve().parents[1] / "ui_test_env_and_data.xlsx"
    wb.save(out)
    print(f"saved: {out}")
    print(f"env rows: {len(ENV_ROWS)}")
    print(f"data rows: {len(DATA_ROWS)}")


if __name__ == "__main__":
    main()
