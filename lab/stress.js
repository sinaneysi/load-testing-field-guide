// Stepped stress, open model. Question: where is the knee?
// Each step holds a fixed arrival rate for 1 minute: 50, 100, ..., 300 req/s.
// The target's designed capacity is 200 req/s (4 workers x 20 ms).
// Run: k6 run stress.js
import http from 'k6/http';
import { check } from 'k6';

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8765';
const STEPS = [50, 100, 150, 200, 250, 300];

const stages = [];
for (const rate of STEPS) {
  stages.push({ target: rate, duration: '10s' }); // ramp to the step
  stages.push({ target: rate, duration: '50s' }); // hold the step
}

export const options = {
  scenarios: {
    stress: {
      executor: 'ramping-arrival-rate', // open model: arrivals do not wait for answers
      startRate: 10,
      timeUnit: '1s',
      preAllocatedVUs: 50,
      maxVUs: 500,
      stages,
    },
  },
  thresholds: {
    // The abort rule. On a real system, write this before you start.
    http_req_failed: [{ threshold: 'rate<0.05', abortOnFail: true, delayAbortEval: '15s' }],
    http_req_duration: ['p(95)<100'],
  },
};

export default function () {
  const res = http.get(`${BASE}/`);
  check(res, { 'status is 200': (r) => r.status === 200 });
}
