# Incident review: payment service memory leak

## 1. What happened?
On Friday at 6:10 PM a new version of the payment service was deployed on
Kubernetes. It had a memory leak: it kept every payment in memory and never
cleared it. Memory kept climbing until the Pods hit their memory limit at
7:40 PM. Kubernetes then killed and restarted them (OOMKilled). Each restart
caused about 30 seconds of failed payments, and this repeated every ~20 minutes
until a rollback after 9:15 PM.

## 2. How was it noticed?
By customer complaints. At 8:30 PM customers tweeted "can't pay".
No alert fired. The on-call engineer checked the website (a black-box check)
and it loaded fine, because only payments were failing, and only for
30 seconds at a time.

## 3. Which signal would have told us first?
Metric: payment Pod memory usage, climbing steadily from 6:10 PM right after
the deploy. That was about 1.5 hours of warning before the first crash.

## 4. Which signal would have told us why?
- Events: Kubernetes "OOMKilled" events and the high restart count
  in `kubectl get pods`.
- Logs: payment service logs stopping suddenly at each kill.
- Metric: the memory graph rising from the moment of the deploy.

## 5. Was a change (event) the cause?
Yes. The 6:10 PM deploy introduced the memory leak. Rolling it back fixed it.

## What I would monitor next time
- Alert: Pod memory above 80% of its limit for 10 minutes.
- Alert: a Pod restarted more than 3 times in 15 minutes.
- Lesson: a black-box check of the home page is not enough. Add white-box
  checks (memory, restarts) and a black-box check of the payment flow itself.
