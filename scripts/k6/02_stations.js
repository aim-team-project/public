/**
 * NFR: ステーション一覧（車両検索の入口）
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
  const res = http.get(`${baseUrl()}/stations`, { headers: authHeaders() });
  check(res, {
    "stations is 200": (r) => checkStatus(r, [200]),
  });
  sleep(0.3);
}
