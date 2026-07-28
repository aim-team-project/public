/**
 * NFR: 領収書ダウンロードURL発行（決済完了後）
 * 必要: PAYMENT_ID
 */
import http from "k6/http";
import { check, sleep } from "k6";
import { authHeaders, baseUrl, checkStatus, requireEnv } from "./lib.js";

export const options = {
  vus: 1,
  iterations: 10,
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<5000"],
  },
};

export default function () {
  const paymentId = requireEnv("PAYMENT_ID");
  const res = http.post(
    `${baseUrl()}/payments/${paymentId}/receipt-download-url`,
    null,
    { headers: authHeaders() }
  );
  check(res, {
    "receipt-download-url is 200": (r) => checkStatus(r, [200]),
  });
  sleep(0.5);
}
