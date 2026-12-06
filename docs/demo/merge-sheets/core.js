/* Merge core: takes sheets of raw cell arrays and returns one merged table + per-sheet summary.
   Runs the same in the browser and in Node (used by the test script). */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MergeCore = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  var ALIASES = {
    date: 'date', 'التاريخ': 'date', 'تاريخ': 'date', 'تاريخ الفاتورة': 'date',
    item: 'item', 'الصنف': 'item', 'صنف': 'item', 'المنتج': 'item', product: 'item',
    qty: 'qty', quantity: 'qty', 'الكمية': 'qty', 'كمية': 'qty', 'العدد': 'qty',
    price: 'price', 'السعر': 'price', 'سعر': 'price', 'سعر الوحدة': 'price',
    unit_price: 'price', 'unit price': 'price'
  };

  var OUT_HEADERS = ['branch', 'date', 'item', 'qty', 'price', 'total'];

  function norm(v) {
    return String(v == null ? '' : v).trim().toLowerCase().replace(/\s+/g, ' ');
  }

  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  function formatDate(v) {
    if (v == null || v === '') return '';
    if (v instanceof Date && !isNaN(v.getTime())) {
      return v.getFullYear() + '-' + pad2(v.getMonth() + 1) + '-' + pad2(v.getDate());
    }
    return String(v).trim();
  }

  function num(v) {
    if (v === null || v === undefined || v === '') return null;
    if (typeof v === 'number') return isFinite(v) ? v : null;
    var s = String(v).trim()
      .replace(/[\u0660-\u0669]/g, function (d) { return String(d.charCodeAt(0) - 0x0660); })
      .replace(/[\u06F0-\u06F9]/g, function (d) { return String(d.charCodeAt(0) - 0x06F0); })
      .replace(/[,\u066C\u060C\s]/g, '');
    if (s === '') return null;
    var n = Number(s);
    return isFinite(n) ? n : null;
  }

  function isBlankRow(r) {
    return !r || r.every(function (v) {
      return v === null || v === undefined || String(v).trim() === '';
    });
  }

  function mergeSheets(sheets) {
    var rows = [], skipped = 0, sheetsInfo = [], totalIn = 0, ignoredSheets = [];

    sheets.forEach(function (sheet) {
      var data = (sheet.rows || []).slice();
      // trailing blank rows are padding, not data (matches how the Python version sees the same file)
      while (data.length > 1 && isBlankRow(data[data.length - 1])) data.pop();
      if (!data.length) { ignoredSheets.push({ name: sheet.name, reason: 'شيت فاضي' }); return; }
      if (isBlankRow(data[0])) { ignoredSheets.push({ name: sheet.name, reason: 'أول صف فاضي، مفيش عناوين' }); return; }
      var header = data[0] || [];
      var cols = header.map(function (h) { return ALIASES[norm(h)] || null; });
      var known = cols.filter(Boolean);
      if (known.length === 0) { ignoredSheets.push({ name: sheet.name, reason: 'مفيش عناوين معروفة في أول صف' }); return; }

      var kept = 0, sum = 0, missing = 0;
      for (var i = 1; i < data.length; i++) {
        var r = data[i] || [];
        if (isBlankRow(r)) { skipped++; continue; }
        var d = {};
        for (var c = 0; c < cols.length; c++) if (cols[c]) d[cols[c]] = r[c];
        var qty = num(d.qty), price = num(d.price);
        if (qty === null || price === null) missing++;
        var lineTotal = (qty === null ? 0 : qty) * (price === null ? 0 : price);
        rows.push({
          branch: sheet.name,
          date: formatDate(d.date),
          item: d.item == null ? '' : String(d.item).trim(),
          qty: qty,
          price: price,
          total: lineTotal
        });
        kept++; sum += lineTotal; totalIn++;
      }
      sheetsInfo.push({ name: sheet.name, rows: kept, total: sum, missing: missing });
    });

    var summary = sheetsInfo.map(function (s) {
      return { branch: s.name, rows: s.rows, total: s.total };
    });
    var grandTotal = summary.reduce(function (a, s) { return a + s.total; }, 0);
    summary.push({ branch: 'ALL', rows: rows.length, total: grandTotal });

    return {
      headers: OUT_HEADERS,
      rows: rows,
      summary: summary,
      sheets: sheetsInfo,
      ignoredSheets: ignoredSheets,
      totalIn: totalIn,
      merged: rows.length,
      skippedBlank: skipped,
      grandTotal: grandTotal,
      branchCount: sheetsInfo.length
    };
  }

  return {
    ALIASES: ALIASES,
    OUT_HEADERS: OUT_HEADERS,
    mergeSheets: mergeSheets,
    num: num,
    formatDate: formatDate
  };
});
