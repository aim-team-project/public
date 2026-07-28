/**
 * NFR: 予約作成
 * 必要: STATION_ID, VEHICLE_ID
 * 注意: VU/回数ごとに時間帯を大きくずらし、同時実行でも二重予約しにくくする
 * 成功時に reservation_id をコンソール出力するので控えてください
 *
 * NFR-022 例:
 *   k6 run --vus 2 --iterations 4 .\docs\scripts\k6\06_create_reservation.js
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
  iterations: 5,
  thresholds: {
    http_req_failed: ["rate<0.05"],
    http_req_duration: ["p(95)<5000"],
  },
};

export default function () {
  const stationId = requireEnv("STATION_ID");
  const vehicleId = requireEnv("VEHICLE_ID");
  const { start_time, end_time, offsetMin } = uniqueReservationWindow({
    baseOffsetMin: 180,
    durationMin: 60,
    slotMin: 120,
  });

  const body = JSON.stringify({
    station_id: stationId,
    vehicle_id: vehicleId,
    start_time,
    end_time,
  });

  const res = http.post(`${baseUrl()}/reservations`, body, {
    headers: authHeaders(),
  });

  check(res, {
    "create is 201": (r) => checkStatus(r, [201]),
  });

  if (res.status === 201) {
    try {
      const data = res.json();
      const id = data.id || data.reservation_id;
      console.log(
        `CREATED_RESERVATION_ID=${id} vu=${__VU} iter=${__ITER} offsetMin=${offsetMin}`
      );
    } catch (e) {
      console.log("created but could not parse id");
    }
  } else {
    console.error(
      `create failed status=${res.status} vu=${__VU} iter=${__ITER} offsetMin=${offsetMin} body=${String(res.body).slice(0, 300)}`
    );
  }

  sleep(1);
}
