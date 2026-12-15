// Run from the repository root with the local gameplay prototype available.
// For a sweep, pass an optional directory of freshly scanned surface files.
import assert from 'node:assert/strict'
import {existsSync,readFileSync} from 'node:fs'
import {basename,join} from 'node:path'
import {createHash} from 'node:crypto'
import {loadBuilding} from '../../game/interactions.mjs'

const json = file => JSON.parse(readFileSync(file,'utf8'))
const catalog = json('game/interactions.json')
const results = {}
const ids = new Set()
for (const [path,library] of Object.entries(catalog.libraries)) {
  const stem = basename(path,'.blend')
  if (process.argv.length > 3 && !process.argv.slice(3).includes(stem)) continue
  const sha256 = createHash('sha256').update(readFileSync(path)).digest('hex')
  assert.equal(library.sha256,sha256,path)
  const file = join(process.argv[2] ?? 'game/surfaces',stem+'.json')
  const raw = existsSync(file) ? json(file) : null
  const stale = raw !== null && raw.sha256 !== sha256
  const surfaces = stale ? null : raw
  const api = loadBuilding(catalog,path,sha256,surfaces)
  assert.throws(()=>loadBuilding(catalog,path,'wrong'))
  assert.equal(api.use('nonexistent-target'),null)
  const authored = library.objects.filter(o=>o.id)
  const points = (surfaces?.targets ?? []).map(([key,action,object,face,...xyz]) =>
    ({id:'surface/'+key,action,object,pivot:xyz.slice(0,3)}))
  for (const item of [...authored,...points]) {
    const {id,action,object,pivot} = item
    assert(!ids.has(id),id)
    ids.add(id)
    const hit = {object,point:pivot,distanceMetres:1}
    assert.equal(api.pick({...hit,distanceMetres:3}),null)
    assert.equal(api.pick(hit)?.id,id,path+' '+id)
    if (action === 'score') {
      const [x,y,z] = pivot
      assert(api.basket(id,[x,y,z+1],[x,y,z-1]))
      assert(!api.basket(id,[x,y,z-1],[x,y,z+1]))
      continue
    }
    const event = api.use(id)
    assert.equal(event?.action,action)
    if (action === 'sit') {
      assert.equal(api.use(id,'other'),null)
      assert.equal(api.stand('local')?.id,id)
    } else if (action === 'swing') {
      assert.equal(event.degrees,item.open_deg)
      assert.equal(api.use(id).degrees,0)
    } else if (action === 'toggle_light') {
      assert.equal(api.use(id).on,!event.on)
    } else if (action === 'play_note') {
      assert(Number.isFinite(event.hz))
      assert.equal(api.use(id,'local',false).pressed,false)
    }
  }
  results[path]={sha256,authored:authored.length,surfaces:points.length,stale}
}
console.log(JSON.stringify(results,null,2))
