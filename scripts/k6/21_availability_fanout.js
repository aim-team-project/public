/**
 * NFR: 地図相当の空き検索扇出
 * 必要: STATION_IDS（カンマ区切り）例: id1,id2,id3
 * 実行例:
 *   $env:STATION_IDS="uuid1,uuid2,uuid3"
 *   k6 run --vus 3 --duration 2m .\docs\scripts\k6\21_availability_fanout.js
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
  vus: 3,
  duration: "2m",
  thresholds: {
    http_req_failed: ["rate<0.05"],
    http_req_duration: ["p(95)<8000"],
  },
};

export default function () {
  const ids = requireEnv("STATION_IDS")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  if (ids.length === 0) {
    throw new Error("STATION_IDS が空です");
  }

  const { start_time, end_time } = defaultReservationWindow();
  const headers = authHeaders();
  const base = baseUrl();

  const responses = ids.map((stationId) => {
    const url =
      `${base}/stations/${stationId}/availability` +
      `?start_time=${encodeURIComponent(start_time)}` +
      `&end_time=${encodeURIComponent(end_time)}`;
    return http.get(url, { headers });
  });

  for (const res of responses) {
    check(res, {
      "availability 200": (r) => checkStatus(r, [200]),
    });
  }

  sleep(1);
}
