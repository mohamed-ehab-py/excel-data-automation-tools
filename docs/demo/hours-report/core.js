/* Weekly hours core: same rules as hours_report.py.
   Reads employee, date, in, out (HH:MM). Rows with a missing/invalid time,
   an exit at or before the entry, or an unreadable date go to review. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.HoursCore = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  function toMinutes(v) {
    if (v === null || v === undefined || v === '') return null;
    if (v instanceof Date) return v.getHours() * 60 + v.getMinutes();
    if (typeof v === 'number') {
      if (v >= 0 && v < 1) return Math.round(v * 1440) % 1440;
      return null;
    }
    var s = String(v).trim();
    var m = s.match(/^(\d{1,2})\s*[:.]\s*(\d{2})$/);
    if (!m) return null;
    var h = parseInt(m[1], 10), mi = parseInt(m[2], 10);
    if (h > 23 || mi > 59) return null;
    return h * 60 + mi;
  }

  function dateKey(v) {
    if (v instanceof Date) {
      return v.getFullYear() + '-' + String(v.getMonth() + 1).padStart(2, '0') + '-' + String(v.getDate()).padStart(2, '0');
    }
    var s = String(v == null ? '' : v).trim();
    var m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/);
    if (!m) return null;
    return m[1] + '-' + String(m[2]).padStart(2, '0') + '-' + String(m[3]).padStart(2, '0');
  }

  function isoWeek(v) {
    var k = dateKey(v);
    if (!k) return null;
    var p = k.split('-');
    var d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]));
    if (isNaN(d.getTime())) return null;
    var day = d.getUTCDay() || 7;
    d.setUTCDate(d.getUTCDate() + 4 - day);
    var yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
    var week = Math.ceil(((d - yearStart) / 86400000 + 1) / 7);
    return d.getUTCFullYear() + '-W' + String(week).padStart(2, '0');
  }

  function buildReport(rows) {
    rows = rows || [];
    if (!rows.length) return { error: 'الشيت فاضي' };
    var header = rows[0] || [];
    var totals = {}, order = [], review = [], counted = 0, n = 0;
    for (var r = 1; r < rows.length; r++) {
      var row = rows[r] || [];
      var empty = row.every(function (v) { return v === null || v === undefined || String(v).trim() === ''; });
      if (empty) continue;
      n++;
      var emp = row[0] == null ? '' : String(row[0]).trim();
      var wk = isoWeek(row[1]);
      var a = toMinutes(row[2]), b = toMinutes(row[3]);
      if (a === null || b === null || b <= a || !wk) {
        review.push([emp, dateKey(row[1]) || String(row[1] == null ? '' : row[1]), row[2] == null ? '' : String(row[2]), row[3] == null ? '' : String(row[3])]);
        continue;
      }
      var key = emp + '|' + wk;
      if (!totals[key]) { totals[key] = { employee: emp, week: wk, minutes: 0 }; order.push(key); }
      totals[key].minutes += (b - a);
      counted++;
    }
    var list = order.map(function (k) { return totals[k]; });
    list.sort(function (x, y) {
      if (x.employee !== y.employee) return x.employee < y.employee ? -1 : 1;
      return x.week < y.week ? -1 : x.week > y.week ? 1 : 0;
    });
    var totalMinutes = 0;
    var out = list.map(function (x) {
      totalMinutes += x.minutes;
      return { employee: x.employee, week: x.week, hours: Math.round(x.minutes / 60 * 100) / 100 };
    });
    return {
      header: header.map(function (h) { return h == null ? '' : String(h); }),
      rows: out, review: review,
      rowsIn: n, counted: counted, reviewCount: review.length,
      employeeWeeks: out.length,
      totalHours: Math.round(totalMinutes / 60 * 100) / 100
    };
  }

  return { buildReport: buildReport, toMinutes: toMinutes, isoWeek: isoWeek, dateKey: dateKey };
});
