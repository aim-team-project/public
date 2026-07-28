# 試験前にこのファイルをコピーして env.local.ps1 を作り、値を埋めてから実行してください。
# 使い方（PowerShell）:
#   . .\docs\scripts\k6\env.local.ps1
#   k6 run .\docs\scripts\k6\01_auth_me.js

# API のベースURL（末尾は /v1。末尾スラッシュなし）
$env:BASE_URL = "https://d38lwxfc0rr9do.cloudfront.net/v1"

# 会員ログイン後に取得した Cognito ID Token（Access Token ではない）
$env:ID_TOKEN = "Bearer eyJraWQiOiI3blJTU1l6dW1oQWw0YTEyVUg4V2c0MHpSK3Y4c0l6RFVac0Rub2NUdU93PSIsImFsZyI6IlJTMjU2In0.eyJzdWIiOiI2Nzc0NGFkOC0xMDIxLTcwMzUtODlmOC1kZmY1ZGVjMmFjM2YiLCJlbWFpbF92ZXJpZmllZCI6dHJ1ZSwiaXNzIjoiaHR0cHM6Ly9jb2duaXRvLWlkcC5hcC1ub3J0aGVhc3QtMS5hbWF6b25hd3MuY29tL2FwLW5vcnRoZWFzdC0xX29HWWZOcFhJWCIsImNvZ25pdG86dXNlcm5hbWUiOiI2Nzc0NGFkOC0xMDIxLTcwMzUtODlmOC1kZmY1ZGVjMmFjM2YiLCJvcmlnaW5fanRpIjoiZjM4OTg1NWUtNmU1MS00ODAyLWJlNDMtYTEwNTRjMjUyMzRhIiwiYXVkIjoibzFnMnVnNmJ1aDM2NW01MmRpZGYwdjVsIiwiZXZlbnRfaWQiOiJmMTRkZWJlMS01ODIyLTQ0MWUtOTc0MS01YTllMDg1MWVmMWUiLCJ0b2tlbl91c2UiOiJpZCIsImF1dGhfdGltZSI6MTc4NDg1Njc1MiwibmFtZSI6IuiSiyDpupciLCJleHAiOjE3ODQ4NzU4MTIsImlhdCI6MTc4NDg3MjIxMiwianRpIjoiYjExOWUxZjMtN2JiMy00ZWFhLTlhYTktY2M1MjZhNjdmYmQ0IiwiZW1haWwiOiJqaWFuZ2xpam95Y2VAZ21haWwuY29tIn0.KdfinsEf_BakzVHMEyKzeOXB1EcsLMCYTvyNk1aZ1JyhoQa4CzxxFIHE1-SFWzKBTOZy6uIsr1TuflIkiQNcroRThXcWcsq-kqwKkPqTZ9muXUdSa16kh1wAbkx7NJgELIsnGTdzfGDsO_dFWprzmtQVteddve1TpFrbMFVBPjM3v6g2lvcyDHKhOVgKHSUDpmNXrCEOMnQEbJtgDT8O-cj5jYaF8emdj_5te3InLT8Uh6X88hzBT3klgdA_FVrhY0J1c-y9Ymywtxka2qQ_teAUFGIPqBhPETx14hkHzF_y8vBNd66EEJplk1ZkEDpe5BH6_uPengMzNBxRUkRa0Q"

# 空き検索・予約作成で使うID（管理画面または API 応答から控える）
$env:STATION_ID = "stn_20260630042237443743"
$env:VEHICLE_ID = "vehicle_odawara_orange"

# キャンセル試験用の予約ID（予約作成後に控える）
$env:RESERVATION_ID = ""

# 領収書試験用の支払いID（返却・決済後に控える。無ければ空のまま）
$env:PAYMENT_ID = ""

# 利用開始・返却で使う位置（駐車場付近の緯度経度）
$env:USER_LAT = "35.681236"
$env:USER_LNG = "139.767125"

Write-Host "環境変数を読み込みました。BASE_URL=$($env:BASE_URL)"
