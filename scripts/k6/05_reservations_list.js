/**
 * NFR: 予約一覧（current / upcoming / history）
 */
import http from "k6/http";
import { check, sleep } from "k6";
import { authHeaders, baseUrl, checkStatus } from "./lib.js";

export const options = {
  vus: 1,
  iterations: 20,
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<2000"],
  },
};

export default function () {
  const base = baseUrl();
  const headers = authHeaders();

  const current = http.get(`${base}/reservations/current`, { headers });
  const upcoming = http.get(`${base}/reservations/upcoming`, { headers });
  const history = http.get(`${base}/reservations/history`, { headers });

  check(current, { "current 200": (r) => checkStatus(r, [200]) });
  check(upcoming, { "upcoming 200": (r) => checkStatus(r, [200]) });
  check(history, { "history 200": (r) => checkStatus(r, [200]) });

  sleep(0.5);
}
