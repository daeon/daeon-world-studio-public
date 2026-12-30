// Local reduction of one row per eligible visit. Does not collect or send data.
const outcomes = ['transfer','assisted','retry','skip','exit','unknown']
export function summarizeVisits(visits) {
  if (!Array.isArray(visits) || !visits.length) throw Error('no visits')
  const seen = new Set(), counts = Object.fromEntries(outcomes.map(x=>[x,0]))
  let prompted = 0, firstTry = 0
  for (const row of visits) {
    if (!row || Object.keys(row).sort().join()!=='attempts,hint,outcome,visit' ||
        !Number.isSafeInteger(row.visit) || row.visit<1 || seen.has(row.visit) ||
        typeof row.hint!=='boolean' || !Number.isSafeInteger(row.attempts) || row.attempts<0 ||
        !outcomes.includes(row.outcome)) throw Error('invalid or duplicate visit')
    if ((['transfer','retry','assisted'].includes(row.outcome) && !row.attempts) ||
        (row.outcome==='assisted' && !row.hint)) throw Error('inconsistent outcome')
    seen.add(row.visit)
    counts[row.outcome]++
    if (row.hint) prompted++
    if (row.outcome==='transfer' && row.attempts===1 && !row.hint) firstTry++
  }
  const eligible = seen.size
  return {eligible,counts,prompted,firstTry,
    transferBounds:[counts.transfer/eligible,(counts.transfer+counts.unknown)/eligible]}
}
