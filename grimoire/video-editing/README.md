# [Video editing](video-editing.den)

## Video example inputs

For plan.json use this shape. Replace all paths with your own reference files and shots relative to the plan. Use separate reference sets for real comparisons.

```json
{
  "A":{"references":["a.mov","b.mov","c.mov","d.mov"],"recipe":"overlay","shots":[{"file":"take.mov","start":0,"end":4,"rights":"original"}]},
  "B":{"references":["e.mov","f.mov","g.mov","h.mov"],"recipe":"key","shots":[{"file":"take.mov","start":0,"end":4,"rights":"original"}]}
}
```

For batch.json use `{"01":{"A":"A-v1.mp4","B":"B-v1.mp4"}}`. Keep a review.csv per cut with the headers produced by video.py. Record the final decision as approved only after review.
