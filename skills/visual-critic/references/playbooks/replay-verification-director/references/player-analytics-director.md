# Player Analytics Director

A tutorial goes from 6 successes in 10 offers to 6 in 6 starts. Did anyone learn more? Reconstruct eligibility before considering the rate. Count a deliberate skip separately from an interruption or a missing record. Players who chose hints often had harder tasks. A difference between those groups cannot show the effect of hints.

Use [summarizeVisits](../scripts/player-analytics.mjs) on a local, authorized extract. One eligible visit produces one row. Use an ephemeral integer unique within the batch, a hint flag for answer-giving help, number of attempts on the transfer task and one mutually exclusive outcome. Keep the same opportunity definition across builds. Reconcile eligible counts with the host independently before reducing.

```js
summarizeVisits([
  {visit:1,hint:false,attempts:1,outcome:'transfer'},
  {visit:2,hint:true,attempts:2,outcome:'assisted'},
  {visit:3,hint:false,attempts:0,outcome:'unknown'}
])
```

Use transfer for a changed-context unassisted success even if earlier practice had help. Assisted means success with help on that attempt. Retry means a resolved miss without later success at the observation cutoff. Skip means explicit refusal, exit an observed departure, unknown a missing outcome. Count firstTry only without earlier hints. Never silently discard an unmatched visit. Transfer bounds place every unknown first among misses, then among successes. They are sensitivity bounds, not confidence intervals. When bounds overlap, investigate missingness before presenting a winner.

Keep collection off by default. Use only the minimum voluntary data, aggregate locally and discard the batch after review. The reducer rejects extra fields, repeat visit numbers and empty samples. Do not send identifiers, raw text, precise locations or device fingerprints. Compare the first unexplained drop with an actual play observation before recommending a design change.
