/**
 * NFR: 会員ハッピーパス（検索→料金→予約作成→一覧→キャンセル）
 * 必要: STATION_ID, VEHICLE_ID
 * 注意: 書込あり。同時VUは少なめ（1〜3）推奨
 */
import http from "k6/http";
import { check, sleep } from "k6";
import {
  authHeaders,
  baseUrl,
  checkStatus,
  requireEnv,
  uniqueReservationWindow,
} from "./lib.js";

export const options = {
  vus: 1,
  iterations: 3,
  thresholds: {
    http_req_failed: ["rate<0.05"],
    http_req_duration: ["p(95)<5000"],
  },
};

export default function () {
  const base = baseUrl();
  const headers = authHeaders();
  const stationId = requireEnv("STATION_ID");
  const vehicleId = requireEnv("VEHICLE_ID");

  check(http.get(`${base}/auth/me`, { headers }), {
    "me 200": (r) => checkStatus(r, [200]),
  });
  check(http.get(`${base}/stations`, { headers }), {
    "stations 200": (r) => checkStatus(r, [200]),
  });

  const { start_time, end_time } = uniqueReservationWindow({
    baseOffsetMin: 180,
    durationMin: 60,
    slotMin: 120,
  });

  const availUrl =
    `${base}/stations/${stationId}/availability` +
    `?start_time=${encodeURIComponent(start_time)}` +
    `&end_time=${encodeURIComponent(end_time)}`;
  check(http.get(availUrl, { headers }), {
    "availability 200": (r) => checkStatus(r, [200]),
  });

  check(
    http.get(`${base}/pricing?station_id=${encodeURIComponent(stationId)}`, {
      headers,
    }),
    { "pricing 200": (r) => checkStatus(r, [200]) }
  );

  const create = http.post(
    `${base}/reservations`,
    JSON.stringify({
      station_id: stationId,
      vehicle_id: vehicleId,
      start_time,
      end_time,
    }),
    { headers }
  );
  check(create, {
    "create 201": (r) => checkStatus(r, [201]),
  });

  let reservationId = null;
  if (create.status === 201) {
    try {
      const data = create.json();
      reservationId = data.id || data.reservation_id;
    } catch (e) {
      reservationId = null;
    }
  }

  check(http.get(`${base}/reservations/upcoming`, { headers }), {
    "upcoming 200": (r) => checkStatus(r, [200]),
  });

  if (reservationId) {
    check(
      http.get(`${base}/reservations/${reservationId}/cancel-preview`, {
        headers,
      }),
      { "cancel-preview 200": (r) => checkStatus(r, [200]) }
    );
    check(
      http.post(`${base}/reservations/${reservationId}/cancel`, null, {
        headers,
      }),
      { "cancel 200": (r) => checkStatus(r, [200]) }
    );
  }

  sleep(1);
}
