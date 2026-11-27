# Lab: find the knee

You run a load test against a small service on your own machine. The service has a
known capacity, so you can check your reading of the result against the truth.

**Never point these scripts at a system you do not own or have no written permission to test.**

## What you need

- Python 3.8 or later (standard library only)
- [k6](https://grafana.com/docs/k6/latest/set-up/install-k6/)
- Two terminals

## The target

`target.py` has 4 workers. Each request holds one worker for 20 ms.

- Before you start, compute the capacity: 4 workers / 0.020 s = **200 req/s**.
- Above 200 req/s, requests wait in a queue. When 100 requests are waiting, the service answers `503`.
- `GET /metrics` shows utilization (busy workers / all workers) and saturation (queued requests).

Change the shape with environment variables: `WORKERS`, `SERVICE_MS`, `QUEUE_LIMIT`, `PORT` (default 8765).

## Steps

1. Start the target:

   ```sh
   python3 target.py
   ```

2. Run the smoke test. It must pass before you run anything bigger:

   ```sh
   k6 run smoke.js
   ```

3. Predict, on paper, before step 4:
   - At which step does p95 latency leave ~20 ms?
   - What p95 do you expect when the queue is full? (Hint: Little's law. 100 queued requests, served at 200 req/s.)
   - At which step do the first `503` answers appear?

4. Run the stress test. In the second terminal, watch the saturation signal:

   ```sh
   k6 run stress.js
   watch -n1 curl -s 127.0.0.1:8765/metrics
   ```

5. Compare your prediction with the result. Write down the last clean step. That is the capacity.

## Questions

1. Which signal moved first: utilization, saturation or errors?
2. Why did p95 jump to about 500 ms and then stay flat instead of growing for ever?
3. The script aborts when more than 5 % of requests fail. Did it abort? At which step? Why is that rule there?
4. Set `WORKERS=8` and run again. Did the capacity double? What would stop it doubling on a real system?
5. Change `stress.js` to a closed model (`executor: 'constant-vus'`, 20 VUs). Does the knee still show? Why not? (Read "Open vs closed model" in the guide.)

## Notes

- The generator and the target share one machine. Watch your own CPU. If k6 uses most of it, you measure k6, not the target.
- `target.py` sleeps instead of using CPU, so the knee comes from the worker pool, the same way a database connection pool or a thread pool limits a real service.
