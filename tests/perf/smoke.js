// k6 smoke test against staging. API_URL is the staging ApiUrl output.
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: 5,
  duration: "30s",
  thresholds: {
    http_req_failed: ["rate<0.01"],
    "http_req_duration{route:events}": ["p(95)<800"],
  },
};

const API = __ENV.API_URL;

export default function () {
  const res = http.get(`${API}/api/v1/events`, { tags: { route: "events" } });
  check(res, { "events 200": (r) => r.status === 200 });
  sleep(1);
}
