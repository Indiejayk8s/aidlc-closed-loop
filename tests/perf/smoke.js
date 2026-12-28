// k6 smoke test against staging. API_URL is the staging ApiUrl output.
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: 5,
  duration: "30s",
  thresholds: {
    http_req_failed: ["rate<0.01"],
    "http_req_duration{route:read}": ["p(95)<800"],
  },
};

const API = __ENV.API_URL;
// Point this at a cheap public read route of your API.
const PATH = __ENV.API_PATH || "/api/v1/health";

export default function () {
  const res = http.get(`${API}${PATH}`, { tags: { route: "read" } });
  check(res, { "read 200": (r) => r.status === 200 });
  sleep(1);
}
