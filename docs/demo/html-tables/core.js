/* HTML tables core: same rules as html_tables_to_excel.py.
   Every <table> in a saved HTML file becomes one sheet. Cell text is
   whitespace-collapsed and plain numbers (thousands separators removed)
   become real numbers. Simple tables; no merged-cell handling. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.HtmlTablesCore = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  function normText(s) {
    return String(s).replace(/\s+/g, ' ').trim();
  }

  function decode(s) {
    return s.replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'");
  }

  function toNumber(v) {
    var s = String(v).replace(/,/g, '').trim();
    if (s !== '' && /^-?\d+(\.\d+)?$/.test(s)) return Number(s);
    return v;
  }

  function parseTables(html) {
    html = String(html == null ? '' : html);
    var tables = [], stack = [], row = null, cell = null;
    var re = /<\/?([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>/g;
    var m, last = 0;

    function flushText(txt) {
      if (cell !== null && txt) cell += decode(txt);
    }
    function currentTable() { return stack.length ? stack[stack.length - 1] : null; }

    while ((m = re.exec(html)) !== null) {
      flushText(html.slice(last, m.index));
      last = re.lastIndex;
      var tag = m[1].toLowerCase();
      var closing = m[0].charAt(1) === '/';
      if (tag === 'table') {
        if (!closing) {
          var t = { rows: [] };
          tables.push(t); stack.push(t);
          row = null; cell = null;
        } else {
          var done = stack.pop();
          if (done && row && row.length) { done.rows.push(row); }
          row = null; cell = null;
        }
      } else if (currentTable() && tag === 'tr') {
        if (!closing) {
          if (row && row.length) currentTable().rows.push(row);
          row = [];
        } else if (row) {
          if (row.length) currentTable().rows.push(row);
          row = null;
        }
      } else if (currentTable() && (tag === 'td' || tag === 'th')) {
        if (!closing) {
          cell = '';
        } else if (cell !== null) {
          if (!row) row = [];
          row.push(toNumber(normText(cell)));
          cell = null;
        }
      }
    }
    if (row && row.length && currentTable()) currentTable().rows.push(row);

    var totalRows = 0, totalCells = 0, numericCells = 0;
    tables.forEach(function (t) {
      totalRows += t.rows.length;
      t.rows.forEach(function (r) {
        totalCells += r.length;
        r.forEach(function (c) { if (typeof c === 'number') numericCells++; });
      });
    });
    return {
      tables: tables.map(function (t, i) {
        var cols = 0;
        t.rows.forEach(function (r) { if (r.length > cols) cols = r.length; });
        return { index: i + 1, rows: t.rows, rowCount: t.rows.length, colCount: cols };
      }),
      tableCount: tables.length, totalRows: totalRows,
      totalCells: totalCells, numericCells: numericCells
    };
  }

  return { parseTables: parseTables, toNumber: toNumber };
});
