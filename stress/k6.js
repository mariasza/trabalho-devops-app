import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 20 },
    { duration: '1m', target: 60 },
    { duration: '1m', target: 100 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(95)<3000'],
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:30080';

export default function () {
  const response = http.get(`${BASE_URL}/work?loops=300000`);
  check(response, {
    'status 200': (r) => r.status === 200,
  });
  sleep(0.2);
}
