/* UI for the in-browser merge demo. No network calls, no storage: files are read in this tab only. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var state = { result: null, sourceName: '', sourceKind: '' };

  var SAMPLE_BRANCHES = [
    { name: 'Cairo', rows: [
      ['Date', 'Item', 'Qty', 'Price'],
      ['2026-10-01', 'Folders', 3, 12],
      ['2026-10-02', 'Pens', 2, 15],
      ['2026-10-03', 'Pens', 6, 15],
      ['2026-10-04', 'Pens', 9, 10],
      ['2026-10-05', 'Pens', 2, 12]
    ] },
    { name: 'Giza', rows: [
      ['التاريخ', 'الصنف', 'الكمية', 'السعر'],
      ['2026-10-02', 'Markers', 2, 10],
      ['2026-10-03', 'Pens', 9, 12],
      ['2026-10-04', 'Pens', 2, 10],
      ['2026-10-05', 'Pens', 7, 10],
      ['2026-10-06', 'Notebooks', 1, 15]
    ] },
    { name: 'Alex', rows: [
      ['Item', 'Price', 'Qty', 'Date'],
      ['Notebooks', 12, 7, '2026-10-01'],
      ['Notebooks', 15, 2, '2026-10-02'],
      ['Folders', 15, 3, '2026-10-03'],
      ['Pens', 15, 4, '2026-10-04']
    ] }
  ];

  var SAMPLE_MESSY = [
    { name: 'فرع القاهرة', rows: [
      ['التاريخ', 'الصنف', 'الكمية', 'السعر'],
      ['2026-10-01', 'أقلام', '\u0663', 15],
      ['2026-10-02', 'ورق', 2, '12'],
      [null, null, null, null],
      ['2026-10-03', 'دبابيس', 5, 4]
    ] },
    { name: 'فرع الجيزة', rows: [
      ['Date', 'Item', 'Qty', 'Price'],
      ['2026-10-02', 'Notebooks', 1, 15],
      ['', '', '', ''],
      ['2026-10-04', 'Pens', 10, 2.5]
    ] },
    { name: 'ملاحظات', rows: [
      ['ملاحظة'],
      ['الشيت ده مش بيانات مبيعات']
    ] }
  ];

  function fmtNum(n) {
    if (n === null || n === undefined || n === '') return '—';
    var r = Math.round(n * 100) / 100;
    return r.toLocaleString('en-US', { maximumFractionDigits: 2 });
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }

  function buildTable(headers, rows, opts) {
    var wrap = el('div', 'table-wrap');
    var t = el('table');
    var thead = el('thead'), tr = el('tr');
    headers.forEach(function (h) { tr.appendChild(el('th', null, h)); });
    thead.appendChild(tr); t.appendChild(thead);
    var tb = el('tbody');
    rows.forEach(function (r) {
      var row = el('tr');
      r.forEach(function (v, i) {
        var cell = el('td', (i >= 2 ? 'num' : null), v);
        row.appendChild(cell);
      });
      tb.appendChild(row);
    });
    t.appendChild(tb); wrap.appendChild(t);
    return wrap;
  }

  function render(result, sourceName, sourceKind) {
    state.result = result;
    state.sourceName = sourceName;
    state.sourceKind = sourceKind;

    $('results').hidden = false;
    $('statIn').textContent = fmtNum(result.totalIn);
    $('statMerged').textContent = fmtNum(result.merged);
    $('statSkipped').textContent = fmtNum(result.skippedBlank);
    $('statTotal').textContent = fmtNum(result.grandTotal);
    $('statBranches').textContent = fmtNum(result.branchCount);

    $('sourceLine').textContent = 'المصدر: ' + sourceName;

    var sheetBox = $('sheetChips');
    sheetBox.innerHTML = '';
    result.sheets.forEach(function (s) {
      var chip = el('div', 'chip');
      chip.appendChild(el('strong', null, s.name));
      chip.appendChild(el('span', null, fmtNum(s.rows) + ' صف · ' + fmtNum(s.total)));
      if (s.missing) chip.appendChild(el('em', null, s.missing + ' صف ناقص كمية أو سعر'));
      sheetBox.appendChild(chip);
    });
    var ignoredBox = $('ignoredLine');
    if (result.ignoredSheets.length) {
      ignoredBox.hidden = false;
      ignoredBox.textContent = 'شيتات اتخطت: ' + result.ignoredSheets.map(function (s) {
        return s.name + ' (' + s.reason + ')';
      }).join('، ');
    } else {
      ignoredBox.hidden = true;
    }

    var preview = result.rows.slice(0, 200);
    $('mergedTable').innerHTML = '';
    $('mergedTable').appendChild(buildTable(
      ['الفرع', 'التاريخ', 'الصنف', 'الكمية', 'السعر', 'الإجمالي'],
      preview.map(function (r) { return [r.branch, r.date, r.item, fmtNum(r.qty), fmtNum(r.price), fmtNum(r.total)]; })
    ));
    $('previewNote').textContent = result.rows.length > preview.length
      ? 'بيتعرض أول 200 صف من ' + fmtNum(result.rows.length) + '. الملف اللي بتنزله فيه كل الصفوف.'
      : 'كل الصفوف معروضة (' + fmtNum(result.rows.length) + ').';

    var mergedWrap = $('mergedTable').querySelector('.table-wrap');
    if (mergedWrap) $('scrollHint').hidden = !(mergedWrap.scrollWidth > mergedWrap.clientWidth + 1);

    $('summaryTable').innerHTML = '';
    $('summaryTable').appendChild(buildTable(
      ['الفرع', 'عدد الصفوف', 'الإجمالي'],
      result.summary.map(function (s) {
        return [s.branch === 'ALL' ? 'الإجمالي' : s.branch, fmtNum(s.rows), fmtNum(s.total)];
      })
    ));
  }

  function readWorkbook(data) {
    var wb = XLSX.read(data, { type: 'array', cellDates: true });
    return wb.SheetNames.map(function (name) {
      var ws = wb.Sheets[name];
      var rows = XLSX.utils.sheet_to_json(ws, { header: 1, raw: true, blankrows: true, defval: null });
      return { name: name, rows: rows };
    });
  }

  function runSheets(sheets, label, kind) {
    var result = MergeCore.mergeSheets(sheets);
    render(result, label, kind);
    $('results').scrollIntoView({ behavior: 'smooth', block: 'start' });
    return result;
  }

  function handleFile(file) {
    if (!file) return;
    if (file.size > 5 * 1024 * 1024) {
      $('fileMeta').textContent = 'الملف أكبر من 5 ميجا. النسخة التجريبية بتقرأ لحد 5 ميجا.';
      return;
    }
    $('fileMeta').textContent = 'بقرأ: ' + file.name + ' (' + Math.round(file.size / 1024) + ' كيلو)…';
    var reader = new FileReader();
    reader.onload = function (e) {
      try {
        var sheets = readWorkbook(new Uint8Array(e.target.result));
        $('fileMeta').textContent = 'الملف اتقرأ جوه المتصفح: ' + file.name;
        runSheets(sheets, file.name, 'file');
      } catch (err) {
        $('fileMeta').textContent = 'مش عارف أقرا الملف ده. متأكد إنه إكسل أو CSV؟';
      }
    };
    reader.onerror = function () { $('fileMeta').textContent = 'حصلت مشكلة في قراءة الملف.'; };
    reader.readAsArrayBuffer(file);
  }

  function download() {
    if (!state.result) return;
    var r = state.result;
    var wb = XLSX.utils.book_new();
    var all = [['branch', 'date', 'item', 'qty', 'price', 'total']].concat(
      r.rows.map(function (x) { return [x.branch, x.date, x.item, x.qty, x.price, x.total]; })
    );
    var sum = [['branch', 'rows', 'total']].concat(
      r.summary.map(function (s) { return [s.branch, s.rows, s.total]; })
    );
    XLSX.utils.book_append_sheet(wb, XLSX.utils.aoa_to_sheet(all), 'All');
    XLSX.utils.book_append_sheet(wb, XLSX.utils.aoa_to_sheet(sum), 'Summary');
    XLSX.writeFile(wb, 'merged-report.xlsx');
  }

  function wire() {
    $('btnSample').addEventListener('click', function () {
      $('fileMeta').textContent = '';
      runSheets(SAMPLE_BRANCHES, 'البيانات التجريبية (3 فروع)', 'sample');
    });
    $('btnSampleMessy').addEventListener('click', function () {
      $('fileMeta').textContent = '';
      runSheets(SAMPLE_MESSY, 'ملف تجريبي فيه صفوف فاضية وأرقام نصية', 'sample-messy');
    });
    $('fileInput').addEventListener('change', function (e) {
      handleFile(e.target.files && e.target.files[0]);
    });
    $('btnDownload').addEventListener('click', download);

    var params = new URLSearchParams(location.search);
    if (params.get('sample') === '1') runSheets(SAMPLE_BRANCHES, 'البيانات التجريبية (3 فروع)', 'sample');
    if (params.get('sample') === '2') runSheets(SAMPLE_MESSY, 'ملف تجريبي فيه صفوف فاضية وأرقام نصية', 'sample-messy');
  }

  window.__demo = { state: state, runSample: function () { return runSheets(SAMPLE_BRANCHES, 'البيانات التجريبية (3 فروع)', 'sample'); },
    runMessy: function () { return runSheets(SAMPLE_MESSY, 'ملف تجريبي فيه صفوف فاضية وأرقام نصية', 'sample-messy'); } };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
  else wire();
})();
