/**
 * NFR: ログイン後 API（sync + me）
 * 実行例:
 *   . .\docs\scripts\k6\env.local.ps1
 *   k6 run .\docs\scripts\k6\01_auth_me.js
 */
import http from "k6/http";
import { check, sleep } from "k6";
import { authHeaders, baseUrl, checkStatus } from "./lib.js";

export const options = {
  vus: 1,
  iterations: 30,
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<2000"],
  },
};

export default function () {
  const base = baseUrl();
  const headers = authHeaders();

  const sync = http.post(`${base}/auth/sync`, null, { headers });
  check(sync, {
    "sync is 200 or 201": (r) => checkStatus(r, [200, 201]),
  });

  const me = http.get(`${base}/auth/me`, { headers });
  check(me, {
    "me is 200": (r) => checkStatus(r, [200]),
  });

  sleep(0.3);
}
