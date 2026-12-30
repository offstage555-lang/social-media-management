/**
 * INPUT MASTER SYNC  v1.2  (Main Manager kit)
 *
 * Keeps the INPUT folder and the INPUT MASTER SHEET in step, from three directions:
 *   1. Folder drop  : a file put in 01_VIDEO / 02_EDITED / 03_PHOTO / 04_LINK (or loose in INPUT)
 *                     gets a row in "All Inputs" (loose files are first moved to the right folder).
 *   2. Chat         : the Main Manager posts to this web app (input_master.py); rows and files land here.
 *   3. Sheet        : a row typed into "All Inputs" gets an ID, and is filed in a folder
 *                     (shortcut for a Drive file, a link card for a web link or a note).
 * References rule: the References tab holds ONLY ideas the owner approved.  An agent proposes an idea
 * in "Idea Proposals" (source, how we make our version, why it works); when the owner sets Status to
 * "Approved" the sync copies it to References.  Nothing else writes to References.
 * Also: every change of a "Current decision" in the Strategy tab is copied to "Strategy Log"
 * (old value, new value, when, via), and Account Brief / AI Questions edits are time-stamped.
 *
 * Install (done by the Main Manager with clasp, bound to the sheet):
 *   1. The IDs below are PLACEHOLDERS (this repo is public). `input_master.py script` writes a filled copy into
 *      accounts/<account>/input_master/ (git-ignored); push THAT copy with clasp. Or run configure('<json>') once:
 *      the IDs then live in Script Properties (IM_CFG) and this file never changes.
 *   2. Run setup() once and allow access.  It adds: a 5-minute sync, an on-edit logger, and shows a one-time
 *      init code (also in Executions > Logs).
 *   3. Deploy as web app: execute as me, Who has access: "Anyone".  Then within 60 minutes run
 *      `input_master.py init` and type the init code: only someone who saw setup() can register the token.
 * No secrets live in this file.  The token sits in Script Properties only and is never sent in a URL (POST only).
 */

const CFG_DEFAULT = {
  SHEET_ID: '<SHEET_ID>',
  ROOT: '<INPUT_FOLDER_ID>',
  FOLDERS: {
    Video:  { id: '<01_VIDEO_FOLDER_ID>', name: '01_VIDEO' },
    Edited: { id: '<02_EDITED_FOLDER_ID>', name: '02_EDITED' },
    Photo:  { id: '<03_PHOTO_FOLDER_ID>', name: '03_PHOTO' },
    Link:   { id: '<04_LINK_FOLDER_ID>', name: '04_LINK' }
  },
  TZ: '',            // empty = the Account Brief 'Timezone' answer, else the script's own timezone (D-27)
  MAX_UPLOAD_MB: 35
};
const CFG = (function () {
  try {
    const raw = PropertiesService.getScriptProperties().getProperty('IM_CFG');
    if (raw) { const c = JSON.parse(raw); c.TZ = c.TZ || CFG_DEFAULT.TZ || accountTz_(c.SHEET_ID); c.MAX_UPLOAD_MB = c.MAX_UPLOAD_MB || CFG_DEFAULT.MAX_UPLOAD_MB; return c; }
  } catch (e) {}
  CFG_DEFAULT.TZ = CFG_DEFAULT.TZ || accountTz_(CFG_DEFAULT.SHEET_ID);
  return CFG_DEFAULT;
})();
// The account's own timezone (D-27: no fixed zone in code): Account Brief 'Timezone', else the script's timezone.
function accountTz_(sheetId) {
  try {
    const sh = SpreadsheetApp.openById(sheetId).getSheetByName('Account Brief');
    const v = sh ? sh.getDataRange().getValues() : [];
    for (let i = 1; i < v.length; i++) if (String(v[i][1]).trim().toLowerCase() === 'timezone' && String(v[i][2]).trim()) return String(v[i][2]).trim();
  } catch (e) {}
  return Session.getScriptTimeZone() || 'Etc/UTC';
}
// Account profile rows (D-27): one per question of 02_Common_Teams/onboarding/questions.json (section, field).
// smm.onboard reads the answers from here first and asks the owner only what is still empty. Keep the two in step.
const PROFILE_FIELDS = [
  ['0. Account profile', 'Brand name'],
  ['0. Account profile', 'Platforms we run'],
  ['0. Account profile', 'Hosts (name | keywords | hashtags)'],
  ['0. Account profile', 'Host in every video'],
  ['0. Account profile', 'Niche (one line)'],
  ['0. Account profile', 'Niche rules pack'],
  ['0. Account profile', 'Audience regions'],
  ['0. Account profile', 'Owner language'],
  ['0. Account profile', 'Language'],
  ['0. Account profile', 'Other languages'],
  ['0. Account profile', 'Timezone'],
  ['0. Account profile', 'Posting window'],
  ['0. Account profile', 'Posts per day'],
  ['0. Account profile', 'Approval mode'],
  ['0. Account profile', 'Keep the computer awake while posting'],
  ['0. Account profile', 'Episode link goes to'],
  ['0. Account profile', 'Episode link URL'],
  ['0. Account profile', 'Guest tag/collab permission by'],
  ['0. Account profile', 'How an enquiry should reach you'],
  ['0. Account profile', '90-day goal'],
  ['0. Platform: instagram', 'Instagram handle'],
  ['0. Platform: instagram', 'Instagram account type'],
  ['0. Platform: instagram', 'Instagram competitors'],
  ['0. Platform: youtube', 'YouTube channel name'],
  ['0. Platform: youtube', 'YouTube handle'],
  ['0. Platform: youtube', 'YouTube competitors'],
  ['0. Platform: youtube', 'YouTube sender'],
  ['0. Platform: youtube', 'Long video slot'],
  ['0. Platform: youtube', 'Default privacy'],
  ['0. Platform: youtube', 'Channel id'],
  ['0. Platform: youtube', 'Playlists'],
  ['0. Platform: facebook', 'Facebook page name'],
  ['0. Platform: facebook', 'Facebook page id'],
  ['0. Platform: facebook', 'Facebook sender'],
  ['0. Platform: facebook', 'Facebook regions'],
  ['0. Platform: facebook', 'Facebook ramp'],
  ['0. Platform: facebook', 'Facebook competitors'],
  ['0. Platform: linkedin', 'LinkedIn leading profile'],
  ['0. Platform: linkedin', 'LinkedIn company page'],
  ['0. Platform: linkedin', 'LinkedIn page id'],
  ['0. Platform: linkedin', 'LinkedIn sender'],
  ['0. Platform: linkedin', 'LinkedIn Page sender'],
  ['0. Platform: linkedin', 'LinkedIn polls'],
  ['0. Platform: linkedin', 'LinkedIn host approves'],
  ['0. Platform: linkedin', 'LinkedIn newsletter'],
  ['0. Platform: linkedin', 'LinkedIn competitors'],
  ['0. Platform: x', 'X handle'],
  ['0. Platform: others', 'Other platforms']
];
function ensureProfileFields_() {
  const sh = sh_(TAB.BRIEF); if (!sh) return 0;
  const have = {}; sh.getDataRange().getValues().forEach(r => { have[s_(r[1]).toLowerCase()] = true; });
  let n = 0;
  PROFILE_FIELDS.forEach(f => { if (!have[f[1].toLowerCase()]) { sh.appendRow([f[0], f[1], '', '', '', '']); n++; } });
  return n;
}
// Run once from the editor with the real IDs (kept in Script Properties, never in git).
function configure(json) {
  const c = JSON.parse(json);
  if (!c.SHEET_ID || !c.ROOT || !c.FOLDERS) throw new Error('need SHEET_ID, ROOT and FOLDERS');
  props_().setProperty('IM_CFG', JSON.stringify(c));
  return 'saved';
}

const TAB = { INPUTS: 'All Inputs', BRIEF: 'Account Brief', STRAT: 'Strategy', LOG: 'Strategy Log',
              REFS: 'References', COMP: 'Competitors', ASK: 'AI Questions',
              IDEAS: 'Idea Proposals', SOURCES: 'Content Sources', RULES: 'Rulebook',
              LAUNCH: 'Start Here', LIVE: 'Live Activity' };   // v2.0 (C-57): Let's Begin + live updates
const PREFIX = { Video: 'VID', Edited: 'EDT', Audio: 'AUD', Photo: 'PHO', Link: 'LNK', Text: 'TXT', Document: 'DOC', Other: 'OTH' };
// All Inputs columns (1-based)
const C = { ID: 1, DATE: 2, TYPE: 3, TITLE: 4, WHY: 5, USE: 6, CAT: 7, URL: 8, FOLDER: 9, VIA: 10,
            STATUS: 11, NOTES: 12, FILEID: 13, SYNCED: 14 };
const NCOL = 14;

/* ---------------- helpers ---------------- */
function ss_() { return SpreadsheetApp.openById(CFG.SHEET_ID); }
function sh_(name) { return ss_().getSheetByName(name); }
function now_() { return Utilities.formatDate(new Date(), CFG.TZ, 'yyyy-MM-dd HH:mm'); }
function today_() { return Utilities.formatDate(new Date(), CFG.TZ, 'yyyy-MM-dd'); }
function props_() { return PropertiesService.getScriptProperties(); }
function s_(v) { return v === null || v === undefined ? '' : String(v).trim(); }

function typeFromMime_(mime) {
  mime = s_(mime);
  if (mime.indexOf('video/') === 0) return 'Video';
  if (mime.indexOf('audio/') === 0) return 'Audio';
  if (mime.indexOf('image/') === 0) return 'Photo';
  if (mime === MimeType.GOOGLE_DOCS || mime === MimeType.PDF || mime.indexOf('text/') === 0 ||
      mime.indexOf('officedocument') >= 0 || mime === MimeType.GOOGLE_SHEETS || mime === MimeType.GOOGLE_SLIDES) return 'Document';
  return 'Other';
}
function folderKey_(type) {
  if (type === 'Video' || type === 'Audio') return 'Video';         // the owner's recordings (02_EDITED is his model's output)
  if (type === 'Edited' && CFG.FOLDERS.Edited) return 'Edited';
  return type === 'Photo' ? 'Photo' : 'Link';
}
function folder_(type) { return DriveApp.getFolderById(CFG.FOLDERS[folderKey_(type)].id); }
function folderName_(type) { return CFG.FOLDERS[folderKey_(type)].name; }

function driveIdFromUrl_(url) {
  url = s_(url);
  if (!/google\.com/.test(url)) return '';
  let m = url.match(/\/d\/([A-Za-z0-9_-]{20,})/) || url.match(/[?&]id=([A-Za-z0-9_-]{20,})/);
  return m ? m[1] : '';
}
function platformFromUrl_(url) {
  url = s_(url).toLowerCase();
  const map = [['instagram.', 'Instagram'], ['youtu', 'YouTube'], ['pinterest.', 'Pinterest'], ['pin.it', 'Pinterest'],
               ['tiktok.', 'TikTok'], ['linkedin.', 'LinkedIn']];
  for (const [k, v] of map) if (url.indexOf(k) >= 0) return v;
  return url ? 'Website' : '';
}
function isHttp_(url) { return /^https?:\/\//i.test(s_(url)); }

// The highest ID per sheet+prefix is read once per run and then counted up in memory (no full column read per file).
const ID_MAX_ = {};
function nextId_(sheet, col, prefix) {
  const key = sheet.getSheetId() + ':' + col + ':' + prefix;
  if (ID_MAX_[key] === undefined) {
    const last = sheet.getLastRow();
    let max = 0;
    if (last >= 2) {
      sheet.getRange(2, col, last - 1, 1).getValues().forEach(r => {
        const m = s_(r[0]).match(new RegExp('^' + prefix + '-(\\d+)$'));
        if (m) max = Math.max(max, parseInt(m[1], 10));
      });
    }
    ID_MAX_[key] = max;
  }
  ID_MAX_[key] += 1;
  return prefix + '-' + ('000' + ID_MAX_[key]).slice(-4);
}
function rows_(name) {
  const sh = sh_(name), last = sh.getLastRow(), lc = sh.getLastColumn();
  if (last < 2) return { sh: sh, head: sh.getRange(1, 1, 1, lc).getValues()[0], rows: [] };
  const v = sh.getRange(1, 1, last, lc).getValues();
  return { sh: sh, head: v[0], rows: v.slice(1) };
}
function lastDataRow_(sheet, col) {
  const last = sheet.getLastRow();
  if (last < 2) return 1;
  const v = sheet.getRange(2, col, last - 1, 1).getValues();
  for (let i = v.length - 1; i >= 0; i--) if (s_(v[i][0])) return i + 2;
  return 1;
}
function appendRow_(sheet, keyCol, values) {
  const r = lastDataRow_(sheet, keyCol) + 1;
  sheet.getRange(r, 1, 1, values.length).setValues([values]);
  return r;
}
function withLock_(fn) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(25000)) throw new Error('busy, try again');
  try { return fn(); } finally { lock.releaseLock(); }
}

/* ---------------- sync: folders -> sheet, sheet -> folders ---------------- */
function syncAll() {
  return withLock_(() => {
    const out = { sorted: sortRootDrops_(), scanned: scanFolders_(), filed: fileSheetRows_() };
    out.refs = mirrorReferences_();
    out.strategy = logStrategyChanges_('Sheet', 'Owner (sheet)', '');
    return out;
  });
}

// Loose files dropped straight into INPUT go to the right type folder.
function sortRootDrops_() {
  let n = 0;
  const it = DriveApp.getFolderById(CFG.ROOT).getFiles();
  while (it.hasNext()) {
    const f = it.next();
    if (f.getId() === CFG.SHEET_ID) continue;
    let mime = f.getMimeType();
    if (mime === MimeType.SHORTCUT) { try { mime = DriveApp.getFileById(f.getTargetId()).getMimeType(); } catch (e) {} }
    f.moveTo(folder_(typeFromMime_(mime)));
    n++;
  }
  return n;
}

function knownFileIds_() {
  const d = rows_(TAB.INPUTS), set = {};
  d.rows.forEach(r => { const id = s_(r[C.FILEID - 1]); if (id) set[id] = true;
                         const u = driveIdFromUrl_(r[C.URL - 1]); if (u) set[u] = true; });
  return set;
}

function walk_(folder, cb) {
  const fi = folder.getFiles();
  while (fi.hasNext()) cb(fi.next());
  const sub = folder.getFolders();
  while (sub.hasNext()) walk_(sub.next(), cb);
}

// New files found in the four folders get a row.
function scanFolders_() {
  const known = knownFileIds_(), sheet = sh_(TAB.INPUTS);
  const add = [];
  Object.keys(CFG.FOLDERS).forEach(key => {
    walk_(DriveApp.getFolderById(CFG.FOLDERS[key].id), f => {
      const id = f.getId();
      if (known[id]) return;                                         // known by id: no mime or target lookup at all
      let target = '', mime = f.getMimeType();
      if (mime === MimeType.SHORTCUT) { target = f.getTargetId(); if (known[target]) return; try { mime = DriveApp.getFileById(target).getMimeType(); } catch (e) {} }
      const type = key === 'Link' ? typeFromMime_(mime) : key;
      add.push([nextId_(sheet, C.ID, PREFIX[type] || 'OTH'), now_(), type, f.getName(), '', '', '', f.getUrl(), CFG.FOLDERS[key].name,
                'Folder drop', 'New', '', target || id, now_()]);
      known[id] = true;
    });
  });
  if (add.length) {                                                  // one write for all new rows
    const r = lastDataRow_(sheet, C.ID) + 1;
    sheet.getRange(r, 1, add.length, NCOL).setValues(add);
  }
  return add.length;
}

// Rows typed into the sheet (or sent from chat without a file) get an ID and a place in a folder.
function fileSheetRows_(onlyRow) {
  const d = rows_(TAB.INPUTS), sheet = d.sh;
  let n = 0;
  const vals = d.rows.map(r => r.slice(0, NCOL).concat(new Array(Math.max(0, NCOL - r.length)).fill('')));
  let dirty = false;
  d.rows.forEach((r, i) => {
    const row = i + 2;
    if (onlyRow && row !== onlyRow) return;
    if (s_(r[C.FILEID - 1]) && s_(r[C.ID - 1])) return;               // already filed: nothing to do
    const url = s_(r[C.URL - 1]), title = s_(r[C.TITLE - 1]), why = s_(r[C.WHY - 1]);
    if (!url && !title && !why) return;
    const status = s_(r[C.STATUS - 1]);
    let id = s_(r[C.ID - 1]), type = s_(r[C.TYPE - 1]);
    const set = {};
    const did = driveIdFromUrl_(url);
    let file = null;
    if (did) { try { file = DriveApp.getFileById(did); } catch (e) { set[C.NOTES] = 'Could not open this Drive link (share it with the system account).'; } }
    if (!type) type = file ? typeFromMime_(file.getMimeType()) : (isHttp_(url) ? 'Link' : 'Text');
    if (!id) {
      id = nextId_(sheet, C.ID, PREFIX[type] || 'OTH');
      set[C.ID] = id;
      set[C.TYPE] = type; set[C.DATE] = now_();
      if (!s_(r[C.VIA - 1])) set[C.VIA] = 'Sheet';
      if (!status) set[C.STATUS] = 'New';
    }
    if (!s_(r[C.FILEID - 1]) && status !== 'Ignore') {
      if (file) {
        if (!inInputTree_(file)) folder_(type).createShortcut(file.getId());
        set[C.FILEID] = file.getId(); set[C.FOLDER] = folderName_(type);
      } else if (!did) {
        const card = makeCard_(id, type, title, url, why, s_(r[C.USE - 1]));
        set[C.FILEID] = card.getId(); set[C.FOLDER] = CFG.FOLDERS.Link.name;
        if (!url) set[C.URL] = card.getUrl();
      }
      set[C.SYNCED] = now_();
    }
    Object.keys(set).forEach(c => { vals[i][Number(c) - 1] = set[c]; dirty = true; });
    if (Object.keys(set).length) n++;
  });
  if (dirty && vals.length) sheet.getRange(2, 1, vals.length, NCOL).setValues(vals);   // one write, not one per cell
  return n;
}

function inInputTree_(file) {
  const ids = {}; ids[CFG.ROOT] = true;
  Object.keys(CFG.FOLDERS).forEach(k => ids[CFG.FOLDERS[k].id] = true);
  const p = file.getParents();
  while (p.hasNext()) if (ids[p.next().getId()]) return true;
  return false;
}

// A small Google Doc in 04_LINK so every web link or note can be found in Drive too.
function makeCard_(id, type, title, url, why, use) {
  const name = id + ' ' + (title || (url ? url.replace(/^https?:\/\//, '').slice(0, 60) : 'note'));
  const doc = DocumentApp.create(name);
  const b = doc.getBody();
  b.appendParagraph(title || name).setHeading(DocumentApp.ParagraphHeading.HEADING2);
  if (url) { const p = b.appendParagraph(url); p.setLinkUrl(url); }
  if (why) b.appendParagraph('Why: ' + why);
  if (use) b.appendParagraph('Use for: ' + use);
  b.appendParagraph('Input ID: ' + id + '   Type: ' + type + '   Added: ' + now_());
  doc.saveAndClose();
  const f = DriveApp.getFileById(doc.getId());
  f.moveTo(DriveApp.getFolderById(CFG.FOLDERS.Link.id));
  return f;
}

// Inputs marked as a competitor also appear in the Competitors tab (fixed list, never auto-removed).
function mirrorReferences_() {
  const d = rows_(TAB.INPUTS), comp = rows_(TAB.COMP);
  const haveComp = {}; comp.rows.forEach(r => { if (s_(r[2])) haveComp[s_(r[2]).toLowerCase()] = true; if (s_(r[0])) haveComp[s_(r[0]).toLowerCase()] = true; });
  let n = 0;
  d.rows.forEach(r => {
    const id = s_(r[C.ID - 1]), cat = s_(r[C.CAT - 1]), url = s_(r[C.URL - 1]);
    if (!id) return;
    if (cat === 'Competitor' && url && !haveComp[url.toLowerCase()]) {
      const m = url.match(/instagram\.com\/([A-Za-z0-9_.]+)/);
      appendRow_(comp.sh, 1, [m ? '@' + m[1] : s_(r[C.TITLE - 1]), platformFromUrl_(url), url, s_(r[C.WHY - 1]), '', today_(), s_(r[C.VIA - 1]) || 'Sheet']);
      haveComp[url.toLowerCase()] = true; n++;
    }
  });
  return n + approveIdeas_();
}

// Idea Proposals: Approved -> copied to References once.  Other decisions just get a date.
// Idea Proposals columns: 1 ID, 2 Proposed on, 3 Proposed by, 4 Source link, 5 Platform, 6 Creator, 7 Found in,
// 8 What it is, 9 How we will make our version, 10 Why it should work, 11 Format, 12 Status, 13 Owner comment, 14 Decided on, 15 Ref ID
function approveIdeas_() {
  const d = rows_(TAB.IDEAS), refs = sh_(TAB.REFS);
  let n = 0;
  d.rows.forEach((r, i) => {
    const row = i + 2, status = s_(r[11]);
    if (!s_(r[0]) && (s_(r[3]) || s_(r[7]))) {           // typed by hand: give it an ID
      d.sh.getRange(row, 1, 1, 3).setValues([[nextId_(d.sh, 1, 'IDEA'), now_(), s_(r[2]) || 'Owner (sheet)']]);
      if (!status) d.sh.getRange(row, 12).setValue('Pending');
    }
    if (status && status !== 'Pending' && !s_(r[13])) d.sh.getRange(row, 14).setValue(now_());
    if (status === 'Approved' && !s_(r[14])) {
      const ideaId = s_(d.sh.getRange(row, 1).getValue());
      const refId = nextId_(refs, 1, 'REF');
      appendRow_(refs, 1, [refId, today_(), s_(r[3]), s_(r[4]) || platformFromUrl_(r[3]), s_(r[5]), s_(r[10]),
                           s_(r[7]), s_(r[8]), s_(r[9]), ideaId, '', s_(r[12])]);
      d.sh.getRange(row, 15).setValue(refId);
      n++;
    }
  });
  return n;
}

/* ---------------- strategy history ---------------- */
// Compares Strategy with the last saved snapshot and logs every change.  Works for typing, pasting and API edits.
function logStrategyChanges_(via, by, reason) {
  const d = rows_(TAB.STRAT), log = sh_(TAB.LOG);
  const snap = JSON.parse(props_().getProperty('STRAT_SNAPSHOT') || 'null');
  const cur = {};
  d.rows.forEach((r, i) => { const t = s_(r[0]); if (t) cur[t] = { dec: s_(r[1]), row: i + 2 }; });
  let n = 0;
  if (snap) {
    Object.keys(cur).forEach(t => {
      const old = snap[t] === undefined ? '' : snap[t];
      if (cur[t].dec !== old) {
        appendRow_(log, 1, [now_(), t, old, cur[t].dec, reason || '', via, by]);
        d.sh.getRange(cur[t].row, 4, 1, 3).setValues([[today_(), by, via]]);
        n++;
      }
    });
  }
  const save = {}; Object.keys(cur).forEach(t => save[t] = cur[t].dec);
  props_().setProperty('STRAT_SNAPSHOT', JSON.stringify(save));
  return n;
}

function onEditInstalled(e) {
  try {
    const sh = e.range.getSheet(), name = sh.getName(), row = e.range.getRow(), col = e.range.getColumn();
    if (row < 2) return;
    if (name === TAB.STRAT && col <= 2 && e.range.getLastColumn() >= 2) {
      withLock_(() => logStrategyChanges_('Sheet', 'Owner (sheet)', ''));
    } else if (name === TAB.IDEAS) {
      withLock_(() => approveIdeas_());
    } else if (name === TAB.BRIEF && col <= 3 && e.range.getLastColumn() >= 3) {
      for (let r = row; r <= e.range.getLastRow(); r++) sh.getRange(r, 5, 1, 2).setValues([['Owner (sheet)', now_()]]);
    } else if (name === TAB.ASK && col <= 5 && e.range.getLastColumn() >= 5) {
      for (let r = row; r <= e.range.getLastRow(); r++)
        if (s_(sh.getRange(r, 5).getValue())) sh.getRange(r, 6, 1, 2).setValues([['Answered', now_()]]);
    }
  } catch (err) { console.error(err); }
}

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Input Master').addItem('Sync now', 'syncAll').addToUi();
}

/* ---------------- setup ---------------- */
function setup() {
  if (/^</.test(CFG.SHEET_ID)) throw new Error('IDs are placeholders: run configure(json) or push the filled copy from accounts/<a>/input_master/');
  const ss = ss_();
  ScriptApp.getProjectTriggers().forEach(t => {
    if (['syncAll', 'onEditInstalled'].indexOf(t.getHandlerFunction()) >= 0) ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('syncAll').timeBased().everyMinutes(5).create();
  ScriptApp.newTrigger('onEditInstalled').forSpreadsheet(ss).onEdit().create();
  props_().setProperty('SETUP_AT', String(Date.now()));
  const nonce = Utilities.getUuid().replace(/-/g, '').slice(0, 10);
  props_().setProperty('INIT_NONCE', nonce);
  Logger.log('Input Master init code (valid 60 minutes, type it into input_master.py init): ' + nonce);
  try { SpreadsheetApp.getUi().alert('Input Master init code (60 minutes): ' + nonce); } catch (e) {}
  ensureLaunchTabs_();
  ensureProfileFields_();                              // D-27: the account profile questions, asked once
  logStrategyChanges_('Setup', 'System', 'Snapshot');  // first run only saves the snapshot
  return syncAll();
}

/* ---------------- web app (chat side) ---------------- */
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function same_(a, b) {                                   // constant-time compare: no timing hint about the token
  a = String(a || ''); b = String(b || '');
  let d = a.length ^ b.length;
  for (let i = 0; i < Math.max(a.length, b.length); i++) d |= (a.charCodeAt(i % (a.length || 1)) || 0) ^ (b.charCodeAt(i % (b.length || 1)) || 0);
  return d === 0 && a.length > 0;
}
function authOk_(token) { const t = props_().getProperty('INPUT_TOKEN'); return !!t && same_(token, t); }

// No token in URLs: GET only says where to go (reads are POST {action: "read"}).
function doGet(e) {
  return json_({ ok: false, error: 'use POST with action "read" (input_master.py v1.2)' });
}

function readAll_() {
  const out = {};
  [TAB.LAUNCH, TAB.RULES, TAB.BRIEF, TAB.STRAT, TAB.LOG, TAB.INPUTS, TAB.IDEAS, TAB.REFS, TAB.COMP, TAB.SOURCES, TAB.ASK].forEach(name => {
    if (!sh_(name)) return;
    const d = rows_(name);
    out[name] = d.rows.filter(r => r.some(c => s_(c))).map(r => {
      const o = {}; d.head.forEach((h, i) => { if (s_(h)) o[s_(h)] = r[i] instanceof Date ? Utilities.formatDate(r[i], CFG.TZ, 'yyyy-MM-dd HH:mm') : r[i]; });
      return o;
    });
  });
  out.read_at = now_();
  return out;
}

function doPost(e) {
  let b;
  try { b = JSON.parse(e.postData.contents); } catch (err) { return json_({ ok: false, error: 'bad json' }); }
  try {
    if (b.action === 'init') return json_(init_(b.token, b.nonce));
    if (!authOk_(b.token)) return json_({ ok: false, error: 'unauthorized' });
    if (b.action === 'read') return json_({ ok: true, data: readAll_() });
    const fn = { add_input: addInput_, set_strategy: setStrategy_, set_brief: setBrief_, ask: ask_, answer: answer_,
                 add_competitor: addCompetitor_, update_input: updateInput_,
                 propose_idea: proposeIdea_, decide_idea: decideIdea_, add_source: addSource_, add_rule: addRule_, sync: () => syncAll(),
                 launch_ack: launchAck_, log_activity: logActivity_ }[b.action];
    if (!fn) return json_({ ok: false, error: 'unknown action' });
    return json_({ ok: true, result: withLockMaybe_(b.action, () => fn(b)) });
  } catch (err) { return json_({ ok: false, error: String(err) }); }
}
function withLockMaybe_(action, fn) { return action === 'sync' ? fn() : withLock_(fn); }

// First token wins, and only within 60 minutes of setup().
function init_(token, nonce) {
  const p = props_();
  if (p.getProperty('INPUT_TOKEN')) return { ok: false, error: 'token already set' };
  const at = Number(p.getProperty('SETUP_AT') || 0);
  if (!at || Date.now() - at > 60 * 60 * 1000) return { ok: false, error: 'run setup() again, then init within 60 minutes' };
  if (!same_(nonce, p.getProperty('INIT_NONCE'))) return { ok: false, error: 'wrong init code (the one setup() showed)' };
  if (!token || String(token).length < 24) return { ok: false, error: 'token too short' };
  p.setProperty('INPUT_TOKEN', String(token));
  p.deleteProperty('INIT_NONCE');
  return { ok: true };
}

function addInput_(b) {
  const sheet = sh_(TAB.INPUTS);
  let type = s_(b.type), url = s_(b.url), fileId = '', folder = '';
  if (b.file && b.file.b64) {
    const bytes = Utilities.base64Decode(b.file.b64);
    if (bytes.length > CFG.MAX_UPLOAD_MB * 1024 * 1024) throw new Error('file too big for chat upload; put it in the Drive folder');
    const blob = Utilities.newBlob(bytes, b.file.mime || 'application/octet-stream', b.file.name || 'upload');
    if (!type) type = typeFromMime_(blob.getContentType());
    const f = folder_(type).createFile(blob);
    fileId = f.getId(); url = f.getUrl(); folder = folderName_(type);
  }
  if (!type) type = isHttp_(url) ? (driveIdFromUrl_(url) ? '' : 'Link') : 'Text';
  if (!type && driveIdFromUrl_(url)) { try { type = typeFromMime_(DriveApp.getFileById(driveIdFromUrl_(url)).getMimeType()); } catch (e) { type = 'Other'; } }
  const id = nextId_(sheet, C.ID, PREFIX[type] || 'OTH');
  appendRow_(sheet, C.ID, [id, now_(), type, s_(b.title), s_(b.why) || s_(b.text), s_(b.use_for), s_(b.category), url, folder,
                           s_(b.via) || 'Chat', s_(b.status) || 'New', s_(b.notes), fileId, fileId ? now_() : '']);
  const sh2 = sh_(TAB.INPUTS);
  fileSheetRows_(lastDataRow_(sh2, C.ID));    // only the new row: the shortcut or link card (the 5-minute sync does the rest)
  if (s_(b.category) === 'Competitor') mirrorReferences_();
  return { id: id, url: url };
}

function setStrategy_(b) {
  const topic = s_(b.topic); if (!topic) throw new Error('topic needed');
  logStrategyChanges_('Sheet', 'Owner (sheet)', '');  // record any hand edits first
  const d = rows_(TAB.STRAT);
  let row = 0, old = '';
  d.rows.forEach((r, i) => { if (s_(r[0]).toLowerCase() === topic.toLowerCase()) { row = i + 2; old = s_(r[1]); } });
  const by = s_(b.by) || 'Owner (chat)', via = s_(b.via) || 'Chat';
  const vals = [s_(b.decision), b.details !== undefined ? s_(b.details) : (row ? s_(d.sh.getRange(row, 3).getValue()) : ''), today_(), by, via];
  if (row) d.sh.getRange(row, 2, 1, 5).setValues([vals]);
  else row = appendRow_(d.sh, 1, [topic].concat(vals));
  appendRow_(sh_(TAB.LOG), 1, [now_(), topic, old, s_(b.decision), s_(b.reason), via, by]);
  // keep the snapshot in step so the sync does not log this change twice
  const snap = JSON.parse(props_().getProperty('STRAT_SNAPSHOT') || '{}'); snap[topic] = s_(b.decision);
  props_().setProperty('STRAT_SNAPSHOT', JSON.stringify(snap));
  return { topic: topic, old: old, now: s_(b.decision) };
}

function setBrief_(b) {
  const field = s_(b.field); if (!field) throw new Error('field needed');
  const d = rows_(TAB.BRIEF);
  let row = 0;
  d.rows.forEach((r, i) => { if (s_(r[1]).toLowerCase() === field.toLowerCase()) row = i + 2; });
  const by = s_(b.by) || 'Owner (chat)';
  if (row) d.sh.getRange(row, 3).setValue(s_(b.answer));
  else row = appendRow_(d.sh, 2, [s_(b.section) || '10. Anything else', field, s_(b.answer), '', '', '']);
  d.sh.getRange(row, 5, 1, 2).setValues([[by, now_()]]);
  return { field: field, row: row };
}

function ask_(b) {
  const sh = sh_(TAB.ASK), id = nextId_(sh, 1, 'Q');
  appendRow_(sh, 1, [id, now_(), s_(b.question), s_(b.why), '', 'Open', '', '']);
  return { id: id };
}

function answer_(b) {
  const d = rows_(TAB.ASK);
  let row = 0; d.rows.forEach((r, i) => { if (s_(r[0]) === s_(b.qid)) row = i + 2; });
  if (!row) throw new Error('question not found');
  d.sh.getRange(row, 5, 1, 4).setValues([[s_(b.answer), s_(b.status) || 'Answered', now_(), s_(b.saved_to)]]);
  return { qid: s_(b.qid) };
}

function addCompetitor_(b) {
  const sh = sh_(TAB.COMP);
  appendRow_(sh, 1, [s_(b.handle), s_(b.platform) || platformFromUrl_(b.link), s_(b.link), s_(b.why), s_(b.notes), today_(), s_(b.via) || 'Chat']);
  return { handle: s_(b.handle) };
}

function updateInput_(b) {
  const d = rows_(TAB.INPUTS);
  let row = 0; d.rows.forEach((r, i) => { if (s_(r[C.ID - 1]) === s_(b.id)) row = i + 2; });
  if (!row) throw new Error('input not found');
  if (b.status !== undefined) d.sh.getRange(row, C.STATUS).setValue(s_(b.status));
  if (b.notes !== undefined) d.sh.getRange(row, C.NOTES).setValue(s_(b.notes));
  if (b.use_for !== undefined) d.sh.getRange(row, C.USE).setValue(s_(b.use_for));
  return { id: s_(b.id) };
}

// An agent proposes an idea.  It waits as Pending until the owner decides.
function proposeIdea_(b) {
  if (!s_(b.link) && !s_(b.what)) throw new Error('link or what needed');
  if (!s_(b.how) || !s_(b.why)) throw new Error('how and why are required: say how we make our version and why it should work');
  const sh = sh_(TAB.IDEAS), id = nextId_(sh, 1, 'IDEA');
  appendRow_(sh, 1, [id, now_(), s_(b.by) || 'AI', s_(b.link), s_(b.platform) || platformFromUrl_(b.link), s_(b.creator),
                     s_(b.found_in), s_(b.what), s_(b.how), s_(b.why), s_(b.format), 'Pending', '', '', '']);
  return { id: id };
}

// Records the owner's decision (said in chat).  Approved ideas go to References.
function decideIdea_(b) {
  const d = rows_(TAB.IDEAS);
  let row = 0; d.rows.forEach((r, i) => { if (s_(r[0]) === s_(b.id)) row = i + 2; });
  if (!row) throw new Error('idea not found');
  const st = s_(b.status);
  if (['Approved', 'Changes asked', 'Rejected', 'Pending'].indexOf(st) < 0) throw new Error('status must be Approved, Changes asked, Rejected or Pending');
  d.sh.getRange(row, 12, 1, 3).setValues([[st, s_(b.comment), st === 'Pending' ? '' : now_()]]);
  approveIdeas_();
  return { id: s_(b.id), status: st, ref: s_(d.sh.getRange(row, 15).getValue()) };
}

function addSource_(b) {
  const sh = sh_(TAB.SOURCES);
  appendRow_(sh, 1, [s_(b.source), s_(b.platform) || platformFromUrl_(b.link), s_(b.link), s_(b.what), today_(), s_(b.by) || 'Owner (chat)', s_(b.notes)]);
  return { source: s_(b.source) };
}

// Rulebook: owner's rules as numbered clauses.  A changed rule gets a new clause; the old one is marked Replaced.
// Columns: 1 Clause, 2 Area, 3 Rule, 4 Owner's intent, 5 Added on, 6 Source, 7 Status, 8 Replaces
function addRule_(b) {
  if (!s_(b.rule)) throw new Error('rule text needed');
  const d = rows_(TAB.RULES);
  const id = nextId_(d.sh, 1, 'C').replace(/^C-0+(\d\d)/, 'C-$1');
  const rep = s_(b.replaces);
  if (rep) {
    let found = false;
    d.rows.forEach((r, i) => { if (s_(r[0]) === rep) { d.sh.getRange(i + 2, 7).setValue('Replaced'); found = true; } });
    if (!found) throw new Error('clause to replace not found: ' + rep);
  }
  appendRow_(d.sh, 1, [id, s_(b.area), s_(b.rule), s_(b.why), today_(), s_(b.source) || 'Owner, chat', 'Active', rep]);
  return { clause: id, replaced: rep };
}

/* ---------------- v2.0 Let's Begin + Live Activity (owner clause C-57) ---------------- */
const LAUNCH_FIELDS = [
  ['Instagram handle', '', 'Your Instagram username, without @'],
  ['Company / brand', '', 'Name as people know it'],
  ['Website', '', 'Main website'],
  ['Main goal', '', 'e.g. leads for our software, podcast growth'],
  ['Mode', 'Autopilot', 'Manual = you approve every step; Autopilot = agents work alone, posts still ask you; Pause = nothing runs'],
  ["LET'S BEGIN", false, 'Tick this box when the fields above are filled'],
  ['Started at', '', 'Filled by the system'],
  ['Status', 'Waiting for LET\'S BEGIN', 'Filled by the system']];

function ensureLaunchTabs_() {
  const ss = ss_();
  let l = sh_(TAB.LAUNCH);
  if (!l) {
    l = ss.insertSheet(TAB.LAUNCH, 0);
    l.getRange(1, 1, 1, 3).setValues([['Field', 'Value', 'Notes']]).setFontWeight('bold');
    l.getRange(2, 1, LAUNCH_FIELDS.length, 3).setValues(LAUNCH_FIELDS);
    l.getRange(6, 2).setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(['Manual', 'Autopilot', 'Pause'], true).build());
    l.getRange(7, 2).insertCheckboxes();
    l.setColumnWidth(1, 170); l.setColumnWidth(2, 260); l.setColumnWidth(3, 480); l.setFrozenRows(1);
  }
  let a = sh_(TAB.LIVE);
  if (!a) {
    a = ss.insertSheet(TAB.LIVE, 1);
    a.getRange(1, 1, 1, 4).setValues([['Time', 'Who', 'What is happening', 'Status']]).setFontWeight('bold');
    a.setColumnWidth(3, 620); a.setFrozenRows(1);
  }
}

function launchRow_(field) {
  const d = rows_(TAB.LAUNCH);
  for (let i = 0; i < d.rows.length; i++) if (s_(d.rows[i][0]) === field) return i + 2;
  return 0;
}

function launchAck_(b) {
  ensureLaunchTabs_();
  const l = sh_(TAB.LAUNCH), r1 = launchRow_('Started at'), r2 = launchRow_('Status');
  if (r1 && b.started) l.getRange(r1, 2).setValue(s_(b.started));
  if (r2) l.getRange(r2, 2).setValue(s_(b.status || 'Running'));
  return { ok: true };
}

function logActivity_(b) {
  ensureLaunchTabs_();
  const a = sh_(TAB.LIVE);
  a.insertRowAfter(1);
  a.getRange(2, 1, 1, 4).setValues([[now_(), s_(b.who), s_(b.what).slice(0, 500), s_(b.status)]]);
  if (a.getLastRow() > 501) a.deleteRows(502, a.getLastRow() - 501);   // keep the newest 500 lines
  return { ok: true };
}
