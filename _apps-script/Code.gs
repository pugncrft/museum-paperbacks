/**
 * MUSEUM PAPERBACKS 読者アンケート受信（Google Apps Script・ウェブアプリ）
 *
 * - スプレッドシートの「拡張機能 → Apps Script」に貼って使う（コンテナバインド）。
 * - 保存するもの：受信日時、作品名、Q1〜Q5の回答。
 * - 保存しないもの：IPアドレス、ブラウザ情報、リファラー、氏名、メールアドレス。
 * - シート「回答」に1件1行で追記。シート「作品」に載っている作品名だけを受け付ける
 *   （新作は、このシートに1行足すだけ。スクリプトの再デプロイは不要）。
 */

var SHEET_ANSWERS = '回答';
var SHEET_BOOKS = '作品';
var HEADERS = ['受信日時', '作品名', 'Q1 どこで知ったか', 'Q1 その他', 'Q2 この版を選んだ理由',
               'Q2 その他', 'Q3 お住まいの国・地域', 'Q4 次に読みたい作品', 'Q5 ひとこと', 'Q6 本の状態', 'Q6 気になる点'];
var INITIAL_BOOKS = ['こころ', '人間失格', '檸檬', '山月記', '羅生門'];

// ページ（form.js / 作品別ページ）の選択肢と、完全に同じ文字列にすること。
var Q1_OPTIONS = ['Instagram', 'Threads', 'Amazonで題名を検索して', '知人の紹介', '書店・図書館',
                   '日本語学習のコミュニティ（読書会、Redditなど）', '補習授業校・日本人会', 'その他'];
var Q2_OPTIONS = ['装丁・デザイン', '巻頭解説', '縦書きの日本語で読める', '価格', 'すぐ届く', '有名な作品だから', 'その他'];
var Q3_OPTIONS = ['日本', 'ドイツ', 'イギリス', 'アメリカ', 'オーストラリア', 'ポーランド', 'その他'];

var Q6_OPTIONS = ['問題なし', '気になる点あり'];

var LIMIT_SHORT = 100;   // 短い記入欄の上限（文字）
var LIMIT_LONG = 1000;   // 長い記入欄の上限（文字）
var LIMIT_NOTE = 500;    // Q6 気になる点の上限（文字）
var LIMIT_BOOK = 40;
var MIN_ELAPSED_MS = 3000; // 表示から送信までの最短時間
var MAX_BODY = 8000;       // 受け取る本文の上限（文字）

/** 初回に1回だけ手動で実行する（権限の許可と、シートの作成のため）。 */
function setup() {
  ensureSheets_();
  Logger.log('準備ができました。シート「' + SHEET_ANSWERS + '」「' + SHEET_BOOKS + '」を作りました。');
}

/**
 * 保存の動作確認用（手動で実行）。テスト用の1行を「回答」シートに追加する。確認したら、その行を削除する。
 */
function testSubmit() {
  var res = doPost({ postData: { contents: JSON.stringify({
    book: INITIAL_BOOKS[0], q1: 'その他', q1o: 'テスト送信', q2: ['価格'], q3: '日本', q6: '気になる点あり', q6o: 'テスト（裏表紙の下端）',
    q4: '', q5: 'これはテストです。削除してください。', website: '', t: 10000 } ) } });
  Logger.log(res.getContent());
}

/** 動作確認用。ブラウザでウェブアプリのURLを開くと、{"ok":true,...} が表示される。 */
function doGet() {
  return json_({ ok: true, service: 'museum-paperbacks-survey' });
}

function doPost(e) {
  try {
    var raw = (e && e.postData && e.postData.contents) ? String(e.postData.contents) : '';
    if (!raw || raw.length > MAX_BODY) return json_({ ok: false, error: 'bad_request' });
    var data = JSON.parse(raw);
    var r = validate_(data);
    if (r.silent) return json_({ ok: true });          // 罠・短すぎる時間：保存せず、成功を装う
    if (!r.ok) return json_({ ok: false, error: r.error });
    return save_(r.values);
  } catch (err) {
    return json_({ ok: false, error: 'bad_request' });
  }
}

function validate_(d) {
  if (!d || typeof d !== 'object' || Array.isArray(d)) return { ok: false, error: 'invalid' };

  // スパム対策（保存せず、成功を装う）
  if (d.website !== undefined && d.website !== null && String(d.website) !== '') return { silent: true };
  var t = Number(d.t);
  if (!isFinite(t) || t < MIN_ELAPSED_MS) return { silent: true };

  var book = text_(d.book, LIMIT_BOOK);
  if (book === null || !book || allowedBooks_().indexOf(book) < 0) return { ok: false, error: 'invalid_book' };

  var q1 = text_(d.q1, 60);
  if (q1 === null || (q1 && Q1_OPTIONS.indexOf(q1) < 0)) return { ok: false, error: 'invalid_q1' };
  var q1o = '';
  if (q1 === 'その他') { q1o = text_(d.q1o, LIMIT_SHORT, true); if (q1o === null) return { ok: false, error: 'too_long' }; }

  var q2 = [];
  if (d.q2 !== undefined && d.q2 !== null) {
    if (!Array.isArray(d.q2) || d.q2.length > Q2_OPTIONS.length) return { ok: false, error: 'invalid_q2' };
    for (var i = 0; i < d.q2.length; i++) {
      var v = text_(d.q2[i], 60);
      if (v === null || Q2_OPTIONS.indexOf(v) < 0) return { ok: false, error: 'invalid_q2' };
      if (q2.indexOf(v) < 0) q2.push(v);
    }
  }
  var q2o = '';
  if (q2.indexOf('その他') >= 0) { q2o = text_(d.q2o, LIMIT_SHORT, true); if (q2o === null) return { ok: false, error: 'too_long' }; }

  var q3 = text_(d.q3, 60);
  if (q3 === null || (q3 && Q3_OPTIONS.indexOf(q3) < 0)) return { ok: false, error: 'invalid_q3' };

  var q4 = text_(d.q4, LIMIT_SHORT, true);
  if (q4 === null) return { ok: false, error: 'too_long' };
  var q5 = text_(d.q5, LIMIT_LONG, false);
  if (q5 === null) return { ok: false, error: 'too_long' };

  var q6 = text_(d.q6, 60);
  if (q6 === null || (q6 && Q6_OPTIONS.indexOf(q6) < 0)) return { ok: false, error: 'invalid_q6' };
  var q6o = '';
  if (q6 === '気になる点あり') { q6o = text_(d.q6o, LIMIT_NOTE, false); if (q6o === null) return { ok: false, error: 'too_long' }; }

  if (!q1 && q2.length === 0 && !q3 && !q4 && !q5 && !q6) return { ok: false, error: 'empty' };

  var stamp = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd HH:mm:ss');
  return { ok: true, values: [stamp, book, q1, q1o, q2.join('、'), q2o, q3, q4, q5, q6, q6o] };
}

/**
 * 文字列を整える。文字列でなければ ''（未入力）。上限を超えたら null（保存しない）。
 * singleLine が true なら、改行を空白にする。
 */
function text_(v, max, singleLine) {
  if (v === undefined || v === null) return '';
  if (typeof v !== 'string') return null;
  var s = v.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').replace(/\r\n?/g, '\n');
  if (singleLine) s = s.replace(/\n+/g, ' ');
  s = s.replace(/^\s+|\s+$/g, '');
  if (s.length > max) return null;
  return s;
}

function save_(values) {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return json_({ ok: false, error: 'busy' });
  try {
    var sheet = ensureSheets_();
    var row = sheet.getLastRow() + 1;
    var range = sheet.getRange(row, 1, 1, HEADERS.length);
    range.setNumberFormat('@');            // 数式として解釈されないよう、すべて文字列で保存
    range.setValues([values]);
    SpreadsheetApp.flush();
  } finally {
    lock.releaseLock();
  }
  return json_({ ok: true });
}

function ensureSheets_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();

  var books = ss.getSheetByName(SHEET_BOOKS);
  if (!books) {
    books = ss.insertSheet(SHEET_BOOKS);
    books.getRange(1, 1).setValue('作品名（ここに載っている作品だけ受け付けます。新作は1行足してください）');
    var rows = INITIAL_BOOKS.map(function (b) { return [b]; });
    books.getRange(2, 1, rows.length, 1).setValues(rows);
    books.setColumnWidth(1, 360);
  }

  var sheet = ss.getSheetByName(SHEET_ANSWERS);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_ANSWERS, 0);
    // 新規スプレッドシートの空の初期シート（「シート1」または「Sheet1」）は、片付ける
    ['シート1', 'Sheet1'].forEach(function (n) {
      var s0 = ss.getSheetByName(n);
      if (s0 && s0.getLastRow() === 0 && ss.getSheets().length > 2) ss.deleteSheet(s0);
    });
  }
  if (sheet.getLastRow() === 0) {
    sheet.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]).setFontWeight('bold');
    sheet.setFrozenRows(1);
  } else {
    // 列を後から足したときのため：見出しが空の列にだけ、見出しを書く（既存の見出しは変えない）
    var head = sheet.getRange(1, 1, 1, HEADERS.length).getValues()[0];
    for (var c = 0; c < HEADERS.length; c++) {
      if (!head[c]) sheet.getRange(1, c + 1).setValue(HEADERS[c]).setFontWeight('bold');
    }
  }
  return sheet;
}

function allowedBooks_() {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_BOOKS);
  if (!sheet) { ensureSheets_(); sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_BOOKS); }
  var n = sheet.getLastRow() - 1;
  if (n < 1) return [];
  return sheet.getRange(2, 1, n, 1).getValues().map(function (r) { return String(r[0]).replace(/^\s+|\s+$/g, ''); });
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
