/**
 * NFR: 空き車両検索
 * 必要: STATION_ID
 */
import http from "k6/http";
import { check, sleep } from "k6";
import {
  authHeaders,
  baseUrl,
  checkStatus,
  defaultReservationWindow,
  requireEnv,
} from "./lib.js";

export const options = {
  vus: 1,
  iterations: 20,
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<5000"],
  },
};

export default function () {
  const stationId = requireEnv("STATION_ID");
  const { start_time, end_time } = defaultReservationWindow();
  const url =
    `${baseUrl()}/stations/${stationId}/availability` +
    `?start_time=${encodeURIComponent(start_time)}` +
    `&end_time=${encodeURIComponent(end_time)}`;

  const res = http.get(url, { headers: authHeaders() });
  check(res, {
    "availability is 200": (r) => checkStatus(r, [200]),
  });
  sleep(0.5);
}
