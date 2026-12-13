/* نسخة تجريبية ثابتة: بيانات محلية داخل المتصفح، من غير أي سيرفر أو قاعدة بيانات. */
(function () {
  if (window.__demoClient) return;

  var DB = { organizations: [], memberships: [], items: [], customers: [], transactions: [] };
  var seq = 0;
  function uid(p) {
    seq += 1;
    var rnd = Math.random().toString(36).slice(2, 8);
    return p + "-" + Date.now().toString(36) + "-" + seq.toString(36) + rnd;
  }
  function nowIso() { return new Date().toISOString(); }

  var DEMO_USER = { id: "demo-user-0001", email: "demo@example.com", aud: "authenticated", role: "authenticated" };

  function defaults(table, row) {
    var r = {};
    for (var k in row) r[k] = row[k];
    if (!r.id) r.id = uid(table.slice(0, 3));
    if (!r.created_at) r.created_at = nowIso();
    if (table === "items" && r.is_active === undefined) r.is_active = true;
    if (table === "transactions") {
      if (r.quantity === undefined || r.quantity === null) r.quantity = 1;
      if (r.unit_price_minor === undefined || r.unit_price_minor === null) r.unit_price_minor = 0;
      if (r.discount_minor === undefined || r.discount_minor === null) r.discount_minor = 0;
      if (r.total_minor === undefined || r.total_minor === null) {
        r.total_minor = Number(r.quantity) * Number(r.unit_price_minor) - Number(r.discount_minor);
      }
      if (r.notes === undefined) r.notes = null;
    }
    return r;
  }

  function match(row, col, op, val) {
    var a = row[col];
    if (op === "eq") return a === val || String(a) === String(val);
    if (op === "neq") return !(a === val || String(a) === String(val));
    if (op === "in") return Array.isArray(val) && val.some(function (v) { return a === v || String(a) === String(v); });
    if (op === "is") return val === null ? a === null || a === undefined : a === val;
    if (op === "gte") return a !== null && a !== undefined && a >= val;
    if (op === "lte") return a !== null && a !== undefined && a <= val;
    if (op === "gt") return a !== null && a !== undefined && a > val;
    if (op === "lt") return a !== null && a !== undefined && a < val;
    return true;
  }

  function cmp(a, b) {
    if (typeof a === "boolean" || typeof b === "boolean") return (a ? 1 : 0) - (b ? 1 : 0);
    if (typeof a === "number" && typeof b === "number") return a - b;
    var sa = a === null || a === undefined ? "" : String(a);
    var sb = b === null || b === undefined ? "" : String(b);
    try { return sa.localeCompare(sb, "ar"); } catch (e) { return sa < sb ? -1 : sa > sb ? 1 : 0; }
  }

  function clone(r) { var o = {}; for (var k in r) o[k] = r[k]; return o; }

  function makeQuery(table) {
    var st = { op: "select", filters: [], orders: [], limit: null, single: false, maybe: false, payload: null, returning: false };

    var api = {
      select: function () { if (st.op === "insert" || st.op === "update") st.returning = true; return api; },
      insert: function (rows) { st.op = "insert"; st.payload = rows; return api; },
      update: function (patch) { st.op = "update"; st.payload = patch; return api; },
      upsert: function (rows) { st.op = "insert"; st.payload = rows; return api; },
      delete: function () { st.op = "delete"; return api; },
      eq: function (c, v) { st.filters.push([c, "eq", v]); return api; },
      neq: function (c, v) { st.filters.push([c, "neq", v]); return api; },
      in: function (c, v) { st.filters.push([c, "in", v]); return api; },
      is: function (c, v) { st.filters.push([c, "is", v]); return api; },
      gte: function (c, v) { st.filters.push([c, "gte", v]); return api; },
      lte: function (c, v) { st.filters.push([c, "lte", v]); return api; },
      gt: function (c, v) { st.filters.push([c, "gt", v]); return api; },
      lt: function (c, v) { st.filters.push([c, "lt", v]); return api; },
      order: function (c, opts) { st.orders.push([c, !(opts && opts.ascending === false)]); return api; },
      limit: function (n) { st.limit = n; return api; },
      range: function () { return api; },
      single: function () { st.single = true; return api; },
      maybeSingle: function () { st.maybe = true; return api; },
      then: function (res, rej) { return Promise.resolve(exec()).then(res, rej); },
      catch: function (rej) { return Promise.resolve(exec()).catch(rej); }
    };

    function filterRows(rows) {
      return rows.filter(function (r) {
        return st.filters.every(function (f) { return match(r, f[0], f[1], f[2]); });
      });
    }

    function sortRows(rows) {
      if (!st.orders.length) return rows;
      return rows.slice().sort(function (a, b) {
        for (var i = 0; i < st.orders.length; i++) {
          var c = st.orders[i][0], asc = st.orders[i][1];
          var d = cmp(a[c], b[c]);
          if (d !== 0) return asc ? d : -d;
        }
        return 0;
      });
    }

    function exec() {
      var tbl = DB[table] || (DB[table] = []);
      if (st.op === "select") {
        var rows = sortRows(filterRows(tbl.map(clone)));
        if (st.limit !== null && st.limit !== undefined) rows = rows.slice(0, st.limit);
        if (st.single) {
          if (rows.length === 1) return { data: rows[0], error: null };
          return { data: null, error: { message: "البيانات التجريبية: مفيش صف مطابق", code: "PGRST116" } };
        }
        if (st.maybe) return { data: rows.length ? rows[0] : null, error: null };
        return { data: rows, error: null };
      }
      if (st.op === "insert") {
        var list = Array.isArray(st.payload) ? st.payload : [st.payload];
        var inserted = list.map(function (r) { return defaults(table, r); });
        for (var i = 0; i < inserted.length; i++) tbl.push(inserted[i]);
        return { data: st.returning ? inserted.map(clone) : null, error: null };
      }
      if (st.op === "update") {
        var targets = filterRows(tbl);
        for (var j = 0; j < targets.length; j++) {
          for (var k in st.payload) targets[j][k] = st.payload[k];
          if (table === "transactions" && st.payload.unit_price_minor !== undefined) {
            targets[j].total_minor = Number(targets[j].quantity) * Number(targets[j].unit_price_minor) - Number(targets[j].discount_minor || 0);
          }
        }
        return { data: st.returning ? targets.map(clone) : null, error: null };
      }
      if (st.op === "delete") {
        var keep = [], removed = [];
        for (var m = 0; m < tbl.length; m++) {
          if (st.filters.every(function (f) { return match(tbl[m], f[0], f[1], f[2]); })) removed.push(tbl[m]);
          else keep.push(tbl[m]);
        }
        DB[table] = keep;
        return { data: st.returning ? removed.map(clone) : null, error: null };
      }
      return { data: null, error: null };
    }

    return api;
  }

  function rpc(name, args) {
    args = args || {};
    if (name === "create_organization") {
      var org = defaults("organizations", {
        name: args.p_name || "منشأة تجريبية",
        sector_type: args.p_sector_type || "clinic_beauty",
        currency: args.p_currency || "EGP",
        timezone: args.p_timezone || "Africa/Cairo"
      });
      DB.organizations.push(org);
      DB.memberships.push(defaults("memberships", {
        organization_id: org.id,
        user_id: DEMO_USER.id,
        email: DEMO_USER.email,
        role: "owner"
      }));
      return Promise.resolve({ data: { id: org.id }, error: null });
    }
    if (name === "list_staff") {
      var rows = DB.memberships
        .filter(function (m) { return m.organization_id === args.o; })
        .map(function (m) { return { user_id: m.user_id, email: m.email, role: m.role, created_at: m.created_at }; });
      return Promise.resolve({ data: rows, error: null });
    }
    if (name === "add_staff_by_email") {
      var email = String(args.e || "").toLowerCase();
      var exists = DB.memberships.some(function (m) { return m.organization_id === args.o && String(m.email).toLowerCase() === email; });
      if (exists) return Promise.resolve({ data: null, error: { message: "duplicate key", code: "23505" } });
      DB.memberships.push(defaults("memberships", {
        organization_id: args.o, user_id: uid("user"), email: email, role: args.r || "staff"
      }));
      return Promise.resolve({ data: null, error: null });
    }
    return Promise.resolve({ data: null, error: { message: "البيانات التجريبية: العملية " + name + " مش مدعومة هنا", code: "DEMO" } });
  }

  var session = { access_token: "demo-token", token_type: "bearer", user: DEMO_USER };

  var client = {
    from: function (table) { return makeQuery(table); },
    rpc: rpc,
    auth: {
      getUser: function () { return Promise.resolve({ data: { user: DEMO_USER }, error: null }); },
      getSession: function () { return Promise.resolve({ data: { session: session }, error: null }); },
      signInWithPassword: function () { return Promise.resolve({ data: { user: DEMO_USER, session: session }, error: null }); },
      signUp: function () { return Promise.resolve({ data: { user: DEMO_USER, session: session }, error: null }); },
      signOut: function () { return Promise.resolve({ error: null }); },
      onAuthStateChange: function () {
        return { data: { subscription: { unsubscribe: function () {} } } };
      },
      setSession: function () { return Promise.resolve({ data: { session: session }, error: null }); },
      refreshSession: function () { return Promise.resolve({ data: { session: session }, error: null }); }
    },
    channel: function () {
      return { on: function () { return this; }, subscribe: function () { return this; }, unsubscribe: function () {} };
    },
    removeChannel: function () { return Promise.resolve(); }
  };

  window.__demoClient = function () { return client; };
  window.__demoDb = DB;

  /* شارة ثابتة توضح إن البيانات تجريبية */
  function badge() {
    if (document.getElementById("demo-badge")) return;
    var el = document.createElement("div");
    el.id = "demo-badge";
    el.setAttribute("dir", "rtl");
    el.textContent = "نسخة تجريبية — بيانات وهمية";
    el.style.cssText = [
      "position:fixed", "bottom:14px", "left:14px", "z-index:2147483647",
      "background:#0f172a", "color:#fbbf24", "font:600 12px/1.6 system-ui,-apple-system,'Segoe UI',Tahoma,sans-serif",
      "padding:6px 12px", "border-radius:9999px", "box-shadow:0 6px 18px rgba(15,23,42,.28)",
      "pointer-events:none", "opacity:.92"
    ].join(";");
    document.body.appendChild(el);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", badge);
  else badge();
})();
