/**
 * NFR: 料金ルール取得
 * 任意: STATION_ID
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
  const stationId = __ENV.STATION_ID;
  const q = stationId ? `?station_id=${encodeURIComponent(stationId)}` : "";
  const res = http.get(`${baseUrl()}/pricing${q}`, { headers: authHeaders() });
  check(res, {
    "pricing is 200": (r) => checkStatus(r, [200]),
  });
  sleep(0.3);
}
