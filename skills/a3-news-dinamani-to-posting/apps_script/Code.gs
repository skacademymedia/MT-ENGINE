/**
 * A3 News Skill durable ledger. Run only through the Apps Script Execution API.
 * One ScriptLock serializes every read/check/append and quota claim. Configure
 * script property A3_NE_LEDGER_SPREADSHEET_ID to a dedicated private ledger.
 */
const A3_SCHEMA = 'a3-news-skill-ledger-v1';
const A3_TAB = 'A3_NE_LEDGER';
const A3_TZ = 'Asia/Kolkata';
const A3_LEASE_MS = 15 * 60 * 1000;
const A3_PRODUCTION_SHEET_ID = '130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4';
const A3_HEADERS = [
  'EVENT_AT_UTC', 'OPERATING_DATE_IST', 'EVENT_TYPE', 'RUN_ID', 'SLOT',
  'FINGERPRINT', 'STORY_ORDINAL', 'FENCING_TOKEN', 'IDEMPOTENCY_KEY',
  'SOURCE_URL', 'PAYLOAD_JSON'
];

function runLedgerCommand(command) {
  if (!command || typeof command.op !== 'string') throw new Error('Invalid ledger command');
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sheet = a3Sheet_();
    const props = PropertiesService.getScriptProperties();
    switch (command.op) {
      case 'ping':
        return {ready: true, schema: A3_SCHEMA, lock: 'SCRIPT_LOCK', timezone: A3_TZ,
          spreadsheetId: props.getProperty('A3_NE_LEDGER_SPREADSHEET_ID'),
          spreadsheetTitle: SpreadsheetApp.openById(props.getProperty('A3_NE_LEDGER_SPREADSHEET_ID')).getName(), tab: A3_TAB,
          eventRows: Math.max(0, sheet.getLastRow() - 1)};
      case 'acquire': return a3Acquire_(sheet, props, command);
      case 'release': return a3Release_(sheet, props, command);
      case 'begin': return a3Begin_(sheet, props, command);
      case 'state': return a3State_(sheet, command.date);
      case 'reserve': return a3Reserve_(sheet, props, command);
      case 'transition': return a3Transition_(sheet, props, command);
      default: throw new Error('Unsupported ledger command');
    }
  } finally {
    lock.releaseLock();
  }
}

function a3Sheet_() {
  const spreadsheetId = PropertiesService.getScriptProperties().getProperty('A3_NE_LEDGER_SPREADSHEET_ID');
  if (!spreadsheetId) throw new Error('Ledger spreadsheet binding is not configured');
  if (spreadsheetId === A3_PRODUCTION_SHEET_ID) throw new Error('Production registry cannot be used as News Skill ledger');
  const spreadsheet = SpreadsheetApp.openById(spreadsheetId);
  if (spreadsheet.getName().indexOf('A3 NEWS SKILL LEDGER - PRIVATE') !== 0) {
    throw new Error('Ledger spreadsheet must use the private News Skill ledger title');
  }
  let sheet = spreadsheet.getSheetByName(A3_TAB);
  if (!sheet) sheet = spreadsheet.insertSheet(A3_TAB);
  if (sheet.getLastRow() === 0) {
    sheet.getRange(1, 1, 1, A3_HEADERS.length).setValues([A3_HEADERS]);
    SpreadsheetApp.flush();
  } else {
    const headers = sheet.getRange(1, 1, 1, A3_HEADERS.length).getValues()[0];
    if (JSON.stringify(headers) !== JSON.stringify(A3_HEADERS)) throw new Error('Ledger header contract mismatch');
  }
  return sheet;
}

function a3Append_(sheet, event) {
  sheet.appendRow([
    new Date().toISOString(), event.date, event.type, event.runId || '', event.slot || '',
    event.fingerprint || '', event.storyOrdinal || '', event.fence || '',
    event.idempotencyKey || '', event.sourceUrl || '', JSON.stringify(event.payload || {})
  ]);
  SpreadsheetApp.flush();
}

function a3Date_(value) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) throw new Error('Invalid IST operating date');
  return value;
}

function a3AssertLease_(props, command, extend) {
  const date = a3Date_(command.date);
  const key = 'A3_LEASE_' + date;
  const raw = props.getProperty(key);
  const active = raw ? JSON.parse(raw) : null;
  if (!active || active.runId !== command.runId || active.slot !== command.slot ||
      String(active.fence) !== String(command.fence) || active.expiresAt <= Date.now()) {
    throw new Error('Writer lease or fencing token expired');
  }
  if (extend) {
    active.expiresAt = Date.now() + A3_LEASE_MS;
    props.setProperty(key, JSON.stringify(active));
  }
  return active;
}

function a3Acquire_(sheet, props, command) {
  const date = a3Date_(command.date);
  if (!/^T[1-4]$/.test(command.slot || '') || !command.runId) throw new Error('Invalid run identity');
  const key = 'A3_LEASE_' + date;
  const raw = props.getProperty(key);
  const active = raw ? JSON.parse(raw) : null;
  if (active && active.expiresAt > Date.now() &&
      (active.runId !== command.runId || active.slot !== command.slot)) return {acquired: false};
  let fence = active && active.runId === command.runId && active.slot === command.slot && active.expiresAt > Date.now()
    ? Number(active.fence) : Number(props.getProperty('A3_FENCE_COUNTER') || '0') + 1;
  if (!Number.isSafeInteger(fence) || fence < 1) throw new Error('Invalid fencing counter');
  props.setProperty('A3_FENCE_COUNTER', String(Math.max(fence, Number(props.getProperty('A3_FENCE_COUNTER') || '0'))));
  const lease = {runId: command.runId, slot: command.slot, fence: fence, expiresAt: Date.now() + A3_LEASE_MS};
  props.setProperty(key, JSON.stringify(lease));
  a3Append_(sheet, {date: date, type: 'LEASE_ACQUIRED', runId: command.runId, slot: command.slot,
    fence: fence, payload: {expiresAt: lease.expiresAt}});
  return {acquired: true, fence: fence, expiresAt: lease.expiresAt};
}

function a3Release_(sheet, props, command) {
  const lease = a3AssertLease_(props, command, false);
  lease.expiresAt = 0;
  props.setProperty('A3_LEASE_' + command.date, JSON.stringify(lease));
  a3Append_(sheet, {date: command.date, type: 'LEASE_RELEASED', runId: command.runId,
    slot: command.slot, fence: command.fence});
  return {released: true};
}

function a3Begin_(sheet, props, command) {
  a3AssertLease_(props, command, true);
  a3Append_(sheet, {date: command.date, type: 'RUN_STARTED', runId: command.runId,
    slot: command.slot, fence: command.fence});
  return {started: true};
}

function a3NormalizeDateCell_(value, timeZone) {
  if (value instanceof Date && !isNaN(value.getTime())) {
    return Utilities.formatDate(value, timeZone, 'yyyy-MM-dd');
  }
  if (typeof value === 'number' && isFinite(value)) {
    // Sheets stores date-only cells as serial days from 1899-12-30.
    // Normalize the calendar day without applying a second timezone shift.
    const serialDate = new Date(Date.UTC(1899, 11, 30) + Math.floor(value) * 86400000);
    return Utilities.formatDate(serialDate, 'UTC', 'yyyy-MM-dd');
  }
  return String(value || '');
}

function a3RowsForDate_(sheet, date) {
  if (sheet.getLastRow() < 2) return [];
  const spreadsheetTimeZone = sheet.getParent().getSpreadsheetTimeZone();
  return sheet.getRange(2, 1, sheet.getLastRow() - 1, A3_HEADERS.length).getValues()
    .filter(function(row) {
      return a3NormalizeDateCell_(row[1], spreadsheetTimeZone) === date;
    });
}


function a3State_(sheet, dateValue) {
  const date = a3Date_(dateValue);
  const rows = a3RowsForDate_(sheet, date);
  const stories = {};
  rows.forEach(function(row) {
    const fingerprint = String(row[5] || '');
    if (!fingerprint) return;
    if (!stories[fingerprint]) stories[fingerprint] = {ordinal: Number(row[6]), state: 'RESERVED', uncertain: false};
    const type = String(row[2]);
    if (type === 'STORY_RESERVED') stories[fingerprint].state = 'RESERVED';
    else if (type === 'STATE') {
      const payload = JSON.parse(String(row[10] || '{}'));
      stories[fingerprint].state = String(payload.state || 'UNKNOWN');
      stories[fingerprint].uncertain = stories[fingerprint].state.indexOf('UNCERTAIN') === 0 ||
        stories[fingerprint].state.indexOf('HELD_') === 0;
    }
  });
  return {date: date, reservedCount: Object.keys(stories).length,
    fingerprints: Object.keys(stories), stories: stories,
    uncertain: Object.keys(stories).some(function(key) { return stories[key].uncertain; })};
}

function a3Reserve_(sheet, props, command) {
  const lease = a3AssertLease_(props, command, true);
  const date = a3Date_(command.date);
  if (!/^[0-9a-f]{64}$/.test(command.fingerprint || '') ||
      !/^https:\/\/www\.dinamani\.com\//.test(command.sourceUrl || '') ||
      !/^[0-9a-f]{64}$/.test(command.sourceBodySha256 || '')) throw new Error('Story reservation evidence is invalid');
  const state = a3State_(sheet, date);
  if (state.stories[command.fingerprint]) {
    return {reserved: true, existing: true, storyOrdinal: state.stories[command.fingerprint].ordinal,
      state: state.stories[command.fingerprint].state};
  }
  if (state.reservedCount >= 5) return {reserved: false, reason: 'Daily story quota is full'};
  const ordinal = state.reservedCount + 1;
  a3Append_(sheet, {date: date, type: 'STORY_RESERVED', runId: command.runId,
    slot: command.slot, fingerprint: command.fingerprint, storyOrdinal: ordinal,
    fence: lease.fence, idempotencyKey: date + ':' + command.fingerprint,
    sourceUrl: command.sourceUrl, payload: {sourceGuid: String(command.sourceGuid || ''),
      sourceBodySha256: command.sourceBodySha256}});
  return {reserved: true, existing: false, storyOrdinal: ordinal, state: 'RESERVED'};
}

function a3Transition_(sheet, props, command) {
  const lease = a3AssertLease_(props, command, true);
  if (!/^[0-9a-f]{64}$/.test(command.fingerprint || '') || !command.state ||
      !Number.isInteger(Number(command.storyOrdinal))) throw new Error('Invalid ledger transition');
  const state = a3State_(sheet, command.date);
  if (!state.stories[command.fingerprint]) throw new Error('Story reservation was not found');
  if (Number(state.stories[command.fingerprint].ordinal) !== Number(command.storyOrdinal)) throw new Error('Story ordinal changed');
  const evidence = command.evidence && typeof command.evidence === 'object' ? command.evidence : {};
  a3Append_(sheet, {date: command.date, type: 'STATE', runId: command.runId,
    slot: command.slot, fingerprint: command.fingerprint, storyOrdinal: command.storyOrdinal,
    fence: lease.fence, idempotencyKey: command.date + ':' + command.fingerprint,
    sourceUrl: String(evidence.source_url || ''), payload: {state: String(command.state), evidence: evidence}});
  return {transitioned: true};
}


// Temporary one-time property bootstrap; removed after Script Properties is set.
function a3InitializePrivateLedgerBinding() {
  const props = PropertiesService.getScriptProperties();
  const key = 'A3_NE_LEDGER_SPREADSHEET_ID';
  const expected = '1ficc7KLDpoW4px6TP6l6yZqxlPK3Zo_jhT_4Jjf1eT0';
  const current = props.getProperty(key);
  if (current && current !== expected) throw new Error('Existing private ledger binding differs from approved resource');
  if (!current) props.setProperty(key, expected);
  return {configured: props.getProperty(key) === expected};
}
