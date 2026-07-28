/**
 * NFR: キャンセルプレビュー + キャンセル
 * 必要: RESERVATION_ID（キャンセル可能な BOOKED）
 * 注意: 1回成功すると同じIDでは再実行できない
 */
import http from "k6/http";
import { check, sleep } from "k6";
import { authHeaders, baseUrl, checkStatus, requireEnv } from "./lib.js";

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<2000"],
  },
};

export default function () {
  const id = requireEnv("RESERVATION_ID");
  const base = baseUrl();
  const headers = authHeaders();

  const preview = http.get(`${base}/reservations/${id}/cancel-preview`, {
    headers,
  });
  check(preview, {
    "cancel-preview is 200": (r) => checkStatus(r, [200]),
  });

  // sleep(0.5);

  const cancel = http.post(`${base}/reservations/${id}/cancel`, null, {
    headers,
  });
  check(cancel, {
    "cancel is 200": (r) => checkStatus(r, [200]),
  });
}
