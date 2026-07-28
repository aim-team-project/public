/**
 * k6 共通ヘルパー（会員 API）
 * BASE_URL: 例 https://xxx.cloudfront.net/v1
 * ID_TOKEN: Cognito ID Token
 */

export function requireEnv(name) {
  const v = __ENV[name];
  if (!v) {
    throw new Error(
      `環境変数 ${name} が未設定です。PowerShell で env.local.ps1 を読み込んでから再実行してください。`
    );
  }
  return v;
}

export function baseUrl() {
  return requireEnv("BASE_URL").replace(/\/$/, "");
}

export function authHeaders() {
  return {
    Authorization: `Bearer ${requireEnv("ID_TOKEN")}`,
    "Content-Type": "application/json",
    Accept: "application/json",
  };
}

export function isoMinutesFromNow(minutes) {
  return new Date(Date.now() + minutes * 60 * 1000).toISOString();
}

/** 予約開始〜終了（デフォルト: 2時間後開始、3時間後終了） */
export function defaultReservationWindow() {
  return {
    start_time: isoMinutesFromNow(120),
    end_time: isoMinutesFromNow(180),
  };
}

/**
 * 同時 VU でも同一車両の時間枠が重ならない開始〜終了を返す。
 * - 各予約は durationMin 分
 * - 枠間隔は slotMin 分（duration + バッファ）。同時実行時は VU ごとに大きなストライドを取る
 */
export function uniqueReservationWindow(options = {}) {
  const baseOffsetMin = options.baseOffsetMin ?? 180;
  const durationMin = options.durationMin ?? 60;
  const slotMin = options.slotMin ?? 120;
  // VU ごとに最大1000スロット分ずらす（同時VUの __ITER=0 同士が重ならない）
  const vuStride = options.vuStride ?? 1000;
  const slotIndex = (__VU - 1) * vuStride + __ITER;
  const offsetMin = baseOffsetMin + slotIndex * slotMin;
  return {
    start_time: isoMinutesFromNow(offsetMin),
    end_time: isoMinutesFromNow(offsetMin + durationMin),
    offsetMin,
  };
}

export function checkStatus(res, allowed) {
  const ok = allowed.includes(res.status);
  if (!ok) {
    console.error(`Unexpected status=${res.status} body=${String(res.body).slice(0, 300)}`);
  }
  return ok;
}
