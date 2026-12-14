/**
 * Parses the API's description HTML into plain segments. Pure; the result is never rendered as HTML.
 * Only `<span class="...highlight...">` survives (as `highlight: true`, including text nested in it);
 * `<br>` becomes a `{ text: '', highlight: false, br: true }` segment; every other tag is dropped,
 * `<svg>` blocks are removed together with their content; entities are decoded.
 * Whitespace is collapsed, edges are trimmed and runs of line breaks are capped at two.
 */
export interface RichSeg {
  text: string
  highlight: boolean
  br?: boolean
}

const ENTITIES: Record<string, string> = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ' }
const MAX_BREAKS = 2
const TAG = /<(\/?)([a-z][a-z0-9]*)([^>]*)>|<|[^<]+/gi

function decodeEntities(s: string): string {
  return s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e: string) => {
    if (e[0] === '#') {
      const code = e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10)
      return Number.isFinite(code) && code > 0 && code < 0x110000 ? String.fromCodePoint(code) : ''
    }
    return ENTITIES[e.toLowerCase()] ?? m
  })
}

export function parseRichText(html: string): RichSeg[] {
  if (typeof html !== 'string') return []
  const out: RichSeg[] = []
  const spans: boolean[] = [] // per open <span>: is it a highlight?
  let hlDepth = 0
  let svgDepth = 0
  const pushText = (text: string) => {
    const highlight = hlDepth > 0
    const last = out[out.length - 1]
    if (last && !last.br && last.highlight === highlight) last.text += text
    else out.push({ text, highlight })
  }
  for (const m of html.matchAll(TAG)) {
    const [whole, close, name, attrs] = m
    if (!name) {
      if (svgDepth === 0) pushText(decodeEntities(whole))
      continue
    }
    const tag = name.toLowerCase()
    if (tag === 'svg') svgDepth = Math.max(0, svgDepth + (close ? -1 : 1))
    else if (svgDepth > 0) continue
    else if (tag === 'br') out.push({ text: '', highlight: false, br: true })
    else if (tag === 'span') {
      if (close) {
        if (spans.pop()) hlDepth--
      } else {
        const isHl = /class\s*=\s*["'][^"']*\bhighlight\b/i.test(attrs ?? '')
        spans.push(isHl)
        if (isHl) hlDepth++
      }
    }
  }
  // collapse whitespace, trim around breaks, cap consecutive breaks
  const res: RichSeg[] = []
  let breaks = 0
  for (const seg of out) {
    if (seg.br) {
      if (res.length && breaks < MAX_BREAKS) {
        res.push(seg)
        breaks++
      }
      continue
    }
    let text = seg.text.replace(/\s+/g, ' ')
    if (breaks > 0 || res.length === 0) text = text.replace(/^ /, '')
    if (!text) continue
    breaks = 0
    res.push({ text, highlight: seg.highlight })
  }
  while (res.length && res[res.length - 1].br) res.pop()
  const tail = res[res.length - 1]
  if (tail) tail.text = tail.text.replace(/ $/, '')
  // trailing space before a break
  for (let i = 0; i < res.length - 1; i++) if (res[i + 1].br && !res[i].br) res[i].text = res[i].text.replace(/ $/, '')
  return res.filter((s) => s.br || s.text !== '')
}
