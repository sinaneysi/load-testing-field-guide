// Smoke: 1 virtual user for 30 s. Question: does the script work?
// Run: k6 run smoke.js
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8765';

export const options = {
  vus: 1,
  duration: '30s',
  thresholds: {
    checks: ['rate==1'], // every check must pass
  },
};

export default function () {
  const res = http.get(`${BASE}/`);
  check(res, { 'status is 200': (r) => r.status === 200 });
  sleep(1);
}
