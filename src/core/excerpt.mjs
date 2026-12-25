// Quotations are stored exactly as the repository wrote them, Markdown included.
// Readers get the words; the link beside each quotation leads to the raw line.
const LINK = /!?\[((?:[^[\]]|\[[^\]]*\])*)\]\((?:[^()\s]|\([^()]*\))*(?:\s+"[^"]*")?\)/g;
const ENTITIES = { '&nbsp;': ' ', '&lt;': '<', '&gt;': '>', '&amp;': '&', '&quot;': '"', '&#39;': "'" };

const CODE = /(`+)(.+?)\1/g;
const CUT = /((?:^|\s)…(?:\s|$))/;

// A cut can fall inside a code span and leave one half of its pair. Read as a start, that half turns
// text into code and code into text. It shows: such "code" begins or ends with a space or holds a link.
const oddities = text => (text.replace(CODE, '').match(/`/g)?.length ?? 0)
  + [...text.matchAll(CODE)].filter(([, , body]) => /^\s|\s$|\]\(/.test(body)).length;

// Beside a cut, drop the half that makes the rest read best. Where nothing was cut, nothing is dropped.
function mended(text) {
  const pieces = text.split(CUT);
  const withoutFirst = piece => piece.replace('`', '');
  const withoutLast = piece => piece.replace(/`(?=[^`]*$)/, '');
  return pieces.map((piece, at) => {
    if (at % 2 || !piece.includes('`')) return piece;
    const [cutBefore, cutAfter] = [at > 0, at < pieces.length - 1];
    const ways = [piece, cutBefore && withoutFirst(piece), cutAfter && withoutLast(piece), cutBefore && cutAfter && withoutLast(withoutFirst(piece))];
    return ways.filter(way => way !== false).reduce((best, way) => (oddities(way) < oddities(best) ? way : best));
  }).join('');
}

export function plainExcerpt(text) {
  let out = mended(String(text ?? '').trim());
  const row = /^\|/.test(out);
  const code = [];
  // Code spans are set aside first: what looks like Markdown inside them is not.
  out = out.replace(CODE, (_all, _ticks, body) => `\u0001${code.push(body.trim()) - 1}\u0001`);
  out = out.replace(/^\s*(?:>\s*)+/, '').replace(/^(?:[-*+]|\d+[.)]|#{1,6})\s+/, '').replace(/^\[[ xX]\]\s+/, '');
  for (let pass = 0; pass < 2; pass += 1) out = out.replace(LINK, '$1');
  out = out.replace(/\[\^[^\]]+\]/g, '')
    .replace(/<(https?:\/\/[^>\s]+)>/g, '$1')
    .replace(/<\/?[a-z][^>]*>/gi, ' ')
    .replace(/\bhttps?:\/\/(?:www\.)?([^\s)]+)/g, '$1')
    .replace(/(\*\*|__)(?=\S)(.+?)(?<=\S)\1/g, '$2')
    .replace(/(^|[\s(])[*_](?=\S)([^*_]+)(?<=\S)[*_](?=[\s).,:;!?]|$)/g, '$1$2')
    // A quotation cut in the middle can hold one half of a bold pair.
    .replace(/\*\*/g, '')
    .replace(/&(?:nbsp|lt|gt|amp|quot|#39);/g, entity => ENTITIES[entity]);
  if (row) out = out.split(/(?<!\\)\|/).map(cell => cell.trim()).filter(Boolean).join(' · ');
  return out.replace(/\\([|*_`[\]()#\\])/g, '$1')
    .replace(/\u0001(\d+)\u0001/g, (_all, index) => code[index])
    .replace(/\s+/g, ' ').trim();
}
