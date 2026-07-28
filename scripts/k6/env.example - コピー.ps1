# 試験前にこのファイルをコピーして env.local.ps1 を作り、値を埋めてから実行してください。
# 使い方（PowerShell）:
#   . .\docs\scripts\k6\env.local.ps1
#   k6 run .\docs\scripts\k6\01_auth_me.js

# API のベースURL（末尾は /v1。末尾スラッシュなし）
$env:BASE_URL = "https://YOUR_DISTRIBUTION_ID.cloudfront.net/v1"

# 会員ログイン後に取得した Cognito ID Token（Access Token ではない）
$env:ID_TOKEN = "ここにIDトークンを貼る"

# 空き検索・予約作成で使うID（管理画面または API 応答から控える）
$env:STATION_ID = ""
$env:VEHICLE_ID = ""

# キャンセル試験用の予約ID（予約作成後に控える）
$env:RESERVATION_ID = ""

# 領収書試験用の支払いID（返却・決済後に控える。無ければ空のまま）
$env:PAYMENT_ID = ""

# 利用開始・返却で使う位置（駐車場付近の緯度経度）
$env:USER_LAT = "35.681236"
$env:USER_LNG = "139.767125"

Write-Host "環境変数を読み込みました。BASE_URL=$($env:BASE_URL)"
