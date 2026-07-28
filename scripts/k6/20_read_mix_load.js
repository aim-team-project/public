/**
 * NFR: 読取中心の同時負荷（me / stations / 予約一覧）
 * 実行例（同時5・3分）:
 *   k6 run --vus 5 --duration 3m .\docs\scripts\k6\20_read_mix_load.js
 */
import http from "k6/http";
import { check, sleep } from "k6";
import { authHeaders, baseUrl, checkStatus } from "./lib.js";

export const options = {
  vus: 50,
  duration: "1m",
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<4000"],
  },
};

export default function () {
  const base = baseUrl();
  const headers = authHeaders();

  const me = http.get(`${base}/auth/me`, { headers });
  const stations = http.get(`${base}/stations`, { headers });
  const upcoming = http.get(`${base}/reservations/upcoming`, { headers });
  const history = http.get(`${base}/reservations/history`, { headers });

  check(me, { "me 200": (r) => checkStatus(r, [200]) });
  check(stations, { "stations 200": (r) => checkStatus(r, [200]) });
  check(upcoming, { "upcoming 200": (r) => checkStatus(r, [200]) });
  check(history, { "history 200": (r) => checkStatus(r, [200]) });

  sleep(1);
}
