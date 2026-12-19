/**
 * Thursday JAM requests: the small web app behind the public site's Requests board.
 *
 * It lives inside the "Thursday JAM requests" Google Sheet (Extensions > Apps Script) and is deployed as a
 * web app (Execute as: Me, Who has access: Anyone). The public site reads the board from it and sends new
 * requests to it. The Claude version of the site reads and writes the same sheet through the Google Sheets
 * connector, so there is one board in both places.
 *
 * The design team moves a request along by changing its Status cell in the sheet (or in the Claude version).
 */

const SHEET_ID = '1a2nyfobjAy31KmHolX4LfD3RIyyVcXY_I_mva5CDhRI';
const TAB = 'Requests';
const NCOLS = 13; // ID, Sent, Kind, Request, Name, Link, Status, Jam date, Note, Status changed, History, From, Sender
const STATUS = {'Received': 'new', 'In review': 'review', 'Picked for a jam': 'picked', 'Jammed on': 'jammed', 'Solved': 'done', 'Not this time': 'closed'};
const STEP = Object.keys(STATUS).reduce((o, k) => (o[STATUS[k]] = k, o), {});

function sheet_() { return SpreadsheetApp.openById(SHEET_ID).getSheetByName(TAB); }
function out_(obj) { return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON); }
/* plain text only, one line, capped */
function clean_(v, max) { return String(v == null ? '' : v).replace(/[\u0000-\u001F\u007F]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max); }
/* a value that starts like a formula is stored as text */
function cell_(v) { v = String(v == null ? '' : v); return /^[=+\-@']/.test(v) ? "'" + v : v; }
function iso_(d) { return (d || new Date()).toISOString(); }
function history_(s) {
  return String(s || '').split(';').map(x => x.trim().split('@')).filter(p => STEP[p[0]] && !isNaN(Date.parse(p[1])))
    .map(p => ({s: p[0], at: Date.parse(p[1])}));
}

/* the board: newest first, first names only, no sender ids */
function rows_() {
  const sh = sheet_(), n = sh.getLastRow() - 1;
  if (n < 1) return [];
  return sh.getRange(2, 1, n, NCOLS).getDisplayValues()
    .filter(r => r[0] && r[3] && r[4])
    .map(r => ({
      id: r[0], at: Date.parse(r[1]) || 0, kind: r[2] === 'Something to try' ? 'try' : 'problem', text: r[3],
      name: r[4].trim().split(/\s+/)[0], link: /^https:\/\/\S+$/.test(r[5]) ? r[5] : '',
      status: STATUS[r[6]] || 'new', date: /^\d{4}-\d{2}-\d{2}$/.test(r[7]) ? r[7] : '', note: r[8],
      changed: Date.parse(r[9]) || 0, history: history_(r[10])
    }))
    .sort((a, b) => b.at - a.at).slice(0, 300);
}

function doGet(e) {
  const cache = CacheService.getScriptCache(), hit = cache.get('list');
  if (hit) return ContentService.createTextOutput(hit).setMimeType(ContentService.MimeType.JSON);
  const body = JSON.stringify({ok: true, at: Date.now(), rows: rows_()});
  try { cache.put('list', body, 20); } catch (err) { /* over the cache size limit: serve uncached */ }
  return ContentService.createTextOutput(body).setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  let b;
  try { b = JSON.parse((e && e.postData && e.postData.contents) || '{}'); } catch (err) { return out_({ok: false, error: 'bad_request'}); }
  if (b.action !== 'send') return out_({ok: false, error: 'bad_request'});
  if (b.website) return out_({ok: true, id: 'x' + Date.now().toString(36), at: Date.now()}); // spam trap: looks sent, is dropped
  if (typeof b.t === 'number' && b.t < 2500) return out_({ok: false, error: 'too_fast'});

  const text = clean_(b.text, 240), name = clean_(b.name, 40), client = clean_(b.client, 40);
  let link = b.kind === 'try' ? clean_(b.link, 300) : '';
  if (link && !/^https:\/\/\S+$/.test(link)) link = '';
  if (text.length < 3 || !name) return out_({ok: false, error: 'missing'});

  /* a few requests a minute for the whole site, and six an hour from one browser */
  const cache = CacheService.getScriptCache();
  const bump = (key, max, secs) => { const n = Number(cache.get(key) || 0) + 1; if (n > max) return false; cache.put(key, String(n), secs); return true; };
  if (!bump('m' + Math.floor(Date.now() / 60000), 15, 120)) return out_({ok: false, error: 'busy'});
  if (client && !bump('c' + client, 6, 3600)) return out_({ok: false, error: 'slow_down'});

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const id = Utilities.getUuid().replace(/-/g, '').slice(0, 10), now = iso_();
    sheet_().appendRow([id, now, b.kind === 'try' ? 'Something to try' : 'Problem', cell_(text), cell_(name), cell_(link),
      'Received', '', '', now, 'new@' + now, 'Website', cell_(client)]);
    cache.remove('list');
    return out_({ok: true, id: id, at: Date.parse(now)});
  } finally {
    lock.releaseLock();
  }
}

/* when someone changes a Status in the sheet, note when; a request typed straight into the sheet gets an ID */
function onEdit(e) {
  const r = e.range, sh = r.getSheet();
  if (sh.getName() !== TAB || r.getLastRow() < 2) return;
  const c0 = r.getColumn(), c1 = r.getLastColumn(), now = iso_();
  for (let row = Math.max(2, r.getRow()); row <= r.getLastRow(); row++) {
    const v = sh.getRange(row, 1, 1, NCOLS).getDisplayValues()[0];
    if (!v[0] && v[3] && c0 <= 4 && 4 <= c1) {
      sh.getRange(row, 1, 1, 2).setValues([[Utilities.getUuid().replace(/-/g, '').slice(0, 10), now]]);
      if (!v[6]) sh.getRange(row, 7).setValue('Received');
      if (!v[11]) sh.getRange(row, 12).setValue('Sheet');
      sh.getRange(row, 10, 1, 2).setValues([[now, 'new@' + now]]);
      continue;
    }
    if (v[0] && c0 <= 7 && 7 <= c1 && STATUS[v[6]]) {
      sh.getRange(row, 10, 1, 2).setValues([[now, (v[10] ? v[10] + '; ' : '') + STATUS[v[6]] + '@' + now]]);
    }
  }
  CacheService.getScriptCache().remove('list');
}
