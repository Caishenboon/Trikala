// Build-time only. No JS packages, network services or ephemerides needed at runtime.
const fs = require('node:fs')
const { CalendarTibetan } = require('@hnw/date-tibetan')
const { createHash } = require('node:crypto')
const { resolve } = require('node:path')
const assert = require('node:assert/strict')
const anchors = new Map(Object.entries({
  '2024-02-10':[17,38,1,false,1,false],
  '2024-05-23':[17,38,4,false,15,false],
  '2025-02-28':[17,39,1,false,1,false],
  '2025-03-14':[17,39,1,false,15,false],
  '2026-02-18':[17,40,1,false,1,false],
  '2026-03-03':[17,40,1,false,15,false]
}))
const values=[]
let repeated=0
for(let n=Date.UTC(1990,0,1);n<Date.UTC(2061,0,1);n+=86400000) {
  const d=new Date(n)
  const date=d.toISOString().slice(0,10)
  const [year,month,day]=date.split('-').map(Number)
  const t=new CalendarTibetan().fromGregorian(year,month,day)
  assert.deepEqual(t.toGregorian(),{year,month,day},date)
  const arr=t.get()
  if (anchors.has(date)) {assert.deepEqual(arr,anchors.get(date));anchors.delete(date)}
  const [cycle,yr,m,leap,dd,first]=arr
  if(first)repeated++
  // Preserve the original cycle and year without deriving Gregorian year offsets.
  values.push(cycle,yr,m+(leap?128:0),dd+(first?128:0))
}
assert.equal(anchors.size,0)
const bytes=Buffer.from(values)
const dst=resolve(__dirname,'../../solo/assets/phugpa.bin')
if(process.argv.includes('--write'))fs.writeFileSync(dst,bytes)
else assert(bytes.equals(fs.readFileSync(dst)))
console.log({days:bytes.length/4,repeated,sha256:createHash('sha256').update(bytes).digest('hex')})
