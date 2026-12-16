(function () {
  "use strict";
  var script = document.getElementById("tool-data");
  if (!script) return;
  var data;
  try { data = JSON.parse(script.textContent); } catch (e) { return; }
  var id = data.id;
  var $ = function (s) { return document.querySelector(s); };
  var esc = function (s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };

  // ---------- Visa-free checker ----------
  if (id === "visa-free") {
    var sel = $("#visa-country");
    var grouped = {};
    data.countries.forEach(function (c) { (grouped[c.region] = grouped[c.region] || []).push(c.name); });
    Object.keys(grouped).forEach(function (region) {
      var og = document.createElement("optgroup");
      og.label = region;
      grouped[region].sort().forEach(function (name) {
        var o = document.createElement("option");
        o.value = name; o.textContent = name; og.appendChild(o);
      });
      sel.appendChild(og);
    });
    var others = ["Albania","Algeria","Angola","Bangladesh","Bolivia","Cambodia","Cameroon","Colombia","Congo","Costa Rica","Croatia","Cuba","Ecuador","Egypt","Ethiopia","Fiji","Ghana","India","Iran","Iraq","Israel","Kazakhstan","Kenya","Kuwait","Laos","Lebanon","Malaysia","Morocco","Myanmar","Nepal","Nigeria","Oman","Pakistan","Panama","Peru","Philippines","Qatar","Saudi Arabia","Sri Lanka","Sudan","Syria","Tanzania","Thailand","Tunisia","Turkey","Uganda","Uruguay","Venezuela","Yemen"];
    var sep = document.createElement("option");
    sep.value = ""; sep.textContent = "— Not in the list below —"; sep.disabled = true;
    sel.appendChild(sep);
    others.filter(function (n) { return data.countries.indexOf(n) === -1; }).forEach(function (n) {
      var o = document.createElement("option"); o.value = n; o.textContent = n; sel.appendChild(o);
    });

    var facts = $("#visa-facts");
    var p = data.policy;
    facts.innerHTML =
      '<div class="fact"><div class="num">' + p.hours + 'h</div><div class="lbl">Max stay</div></div>' +
      '<div class="fact"><div class="num">' + p.countries_count + '</div><div class="lbl">Eligible countries</div></div>' +
      '<div class="fact"><div class="num">' + p.ports_count + '</div><div class="lbl">Entry ports</div></div>' +
      '<div class="fact"><div class="num">' + p.provinces_count + '</div><div class="lbl">Provinces</div></div>';

    function daysBetween(a, b) { return Math.round((b - a) / 86400000); }
    $("#visa-check").addEventListener("click", function () {
      var country = sel.value, entry = $("#visa-entry").value, exit = $("#visa-exit").value;
      var out = $("#visa-result");
      if (!country || !entry || !exit) {
        out.className = "result warn";
        out.innerHTML = "<h4>Nearly there</h4><p>Please choose your nationality and both travel dates.</p>";
        return;
      }
      var eligible = data.countries.some(function (c) { return c.name === country; });
      var d1 = new Date(entry + "T00:00:00"), d2 = new Date(exit + "T00:00:00");
      var days = daysBetween(d1, d2);
      var result = "";
      if (!eligible) {
        result = '<h4>You\'ll need a visa</h4><p><strong>' + esc(country) + '</strong> is not among the ' + p.countries_count + ' countries eligible for the 240-hour visa-free transit. You will need a tourist visa in advance.</p>';
        out.className = "result warn";
      } else if (days <= 0 || isNaN(days)) {
        result = '<h4>Check your dates</h4><p>Your exit date must be after your entry date.</p>';
        out.className = "result warn";
      } else if (days <= p.days) {
        result = '<h4>✓ You qualify — ' + days + ' day' + (days > 1 ? "s" : "") + ' planned</h4>' +
          '<p>As a <strong>' + esc(country) + '</strong> national you\'re eligible for up to <strong>' + p.hours + ' hours (10 days)</strong> visa-free. Your ' + days + '-day plan fits.</p>' +
          '<ul><li>You must hold a confirmed onward ticket to a <strong>third country or region</strong> with a fixed date and seat.</li>' +
          '<li>You can enter via any of the ' + p.ports_count + ' ports in ' + p.provinces_count + ' provinces and travel within those areas.</li>' +
          '<li>Work, study and journalism are not covered — those need a visa.</li></ul>';
        out.className = "result ok";
      } else {
        result = '<h4>Over the limit</h4><p>You qualify as a <strong>' + esc(country) + '</strong> national, but ' + days + ' days exceeds the <strong>10-day (240-hour)</strong> maximum. Shorten your stay to 10 days or apply for a tourist visa.</p>';
        out.className = "result warn";
      }
      result += '<p style="margin-top:14px;font-size:13px;opacity:.85">' + esc(p.note) + '</p>';
      out.innerHTML = result;
    });
  }

  // ---------- Payment setup ----------
  if (id === "payment-setup") {
    var KEY = "cs-payment-checks";
    var saved = {};
    try { saved = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { saved = {}; }
    var groups = [
      { title: "Alipay 支付宝", key: "alipay", steps: data.alipay_steps },
      { title: "WeChat Pay 微信支付", key: "wechat", steps: data.wechat_steps }
    ];
    var container = $("#pay-checks");
    groups.forEach(function (g) {
      var col = document.createElement("div");
      var html = "<h3>" + esc(g.title) + "</h3>";
      g.steps.forEach(function (step, i) {
        var k = g.key + "-" + i;
        var checked = saved[k] ? " checked" : "";
        html += '<label class="check-item' + (saved[k] ? " done" : "") + '" data-key="' + k + '">' +
          '<input type="checkbox"' + checked + '><span>' + esc(step) + "</span></label>";
      });
      col.innerHTML = html;
      container.appendChild(col);
    });
    var backupCol = document.createElement("div");
    var bh = "<h3>Backup plan</h3>";
    data.backup.forEach(function (step, i) {
      var k = "backup-" + i, checked = saved[k] ? " checked" : "";
      bh += '<label class="check-item' + (saved[k] ? " done" : "") + '" data-key="' + k + '">' +
        '<input type="checkbox"' + checked + '><span>' + esc(step) + "</span></label>";
    });
    backupCol.innerHTML = bh;
    container.appendChild(backupCol);

    function update() {
      var boxes = document.querySelectorAll(".check-item input");
      var done = 0;
      boxes.forEach(function (b) { if (b.checked) done++; });
      var total = boxes.length;
      var out = $("#pay-result");
      if (done === total) {
        out.className = "result ok";
        out.innerHTML = "<h4>✓ All set</h4><p>You've ticked off every step. You're ready to pay like a local — just remember to carry a little cash as a backup.</p>";
      } else {
        out.className = "result";
        out.innerHTML = "<p><strong>" + done + " of " + total + "</strong> steps done. Progress saves automatically in this browser.</p>";
      }
    }
    document.querySelectorAll(".check-item").forEach(function (label) {
      var cb = label.querySelector("input");
      cb.addEventListener("change", function () {
        label.classList.toggle("done", cb.checked);
        saved[label.getAttribute("data-key")] = cb.checked;
        try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {}
        update();
      });
    });
    var fees = $("#pay-fees");
    var f = data.fees;
    fees.innerHTML = "<h4>Fees & limits at a glance</h4>" +
      "<div>• " + esc(f.under_200_cny) + "</div>" +
      "<div>• " + esc(f.over_200_cny) + "</div>" +
      "<div>• " + esc(f.verified_limits) + "</div>" +
      "<div>• " + esc(f.unverified_limits) + "</div>" +
      "<div style='margin-top:10px'><strong>Supported cards:</strong> " + esc(data.cards_supported.join(", ")) + "</div>";
    update();
  }

  // ---------- Budget ----------
  if (id === "budget") {
    var ts = $("#budget-tier"), ss = $("#budget-style");
    Object.keys(data.tiers).forEach(function (k) {
      var o = document.createElement("option"); o.value = k; o.textContent = data.tiers[k].label; ts.appendChild(o);
    });
    Object.keys(data.styles).forEach(function (k) {
      var o = document.createElement("option"); o.value = k; o.textContent = data.styles[k].label; ss.appendChild(o);
    });
    ss.value = "comfort";
    $("#budget-note").textContent = data.note;
    $("#budget-check").addEventListener("click", function () {
      var tier = data.tiers[ts.value], style = data.styles[ss.value];
      var days = Math.max(1, parseInt($("#budget-days").value, 10) || 1);
      var people = Math.max(1, parseInt($("#budget-people").value, 10) || 1);
      var hotel = tier[style.hotel_key];
      var food = Math.round(tier.food * style.food_mult);
      var transport = tier.transport;
      var entry = Math.round(tier.entry * style.entry_mult);
      var perDay = hotel + food + transport + entry;
      var total = perDay * days * people;
      var usd = Math.round(total / 7.2);
      var out = $("#budget-result");
      out.className = "result ok";
      out.innerHTML = "<h4>≈ ¥" + total.toLocaleString() + " total <span style='font-size:14px;font-weight:400'>(about US$" + usd.toLocaleString() + ")</span></h4>" +
        "<p>For <strong>" + people + " traveller" + (people > 1 ? "s" : "") + "</strong>, <strong>" + days + " days</strong>, " + esc(style.label.toLowerCase()) + " style in a " + esc(tier.label.toLowerCase()) + ".</p>" +
        "<ul><li>Accommodation: ¥" + (hotel * days * people).toLocaleString() + "</li>" +
        "<li>Food: ¥" + (food * days * people).toLocaleString() + "</li>" +
        "<li>Transport: ¥" + (transport * days * people).toLocaleString() + "</li>" +
        "<li>Attractions: ¥" + (entry * days * people).toLocaleString() + "</li></ul>" +
        "<p style='margin-top:12px;font-size:13px;opacity:.85'>Per person per day: ≈ ¥" + perDay.toLocaleString() + ". Excludes international flights and shopping.</p>";
    });
  }

  // ---------- Phrasebook ----------
  if (id === "phrasebook") {
    var tabs = $("#phrase-tabs"), list = $("#phrase-list");
    function speak(text) {
      if (!("speechSynthesis" in window)) return;
      window.speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance(text);
      u.lang = "zh-CN"; u.rate = 0.85;
      var voices = window.speechSynthesis.getVoices();
      var zh = voices.find(function (v) { return /zh/i.test(v.lang); });
      if (zh) u.voice = zh;
      window.speechSynthesis.speak(u);
    }
    function render(idx) {
      document.querySelectorAll(".phrase-tab").forEach(function (t, i) { t.classList.toggle("active", i === idx); });
      list.innerHTML = "";
      data.categories[idx].phrases.forEach(function (ph) {
        var row = document.createElement("div");
        row.className = "phrase-item";
        row.innerHTML = '<div class="phrase-zh">' + esc(ph.zh) + '</div>' +
          '<div class="phrase-pinyin">' + esc(ph.pinyin) + '</div>' +
          '<div class="phrase-en">' + esc(ph.en) + '</div>' +
          '<div class="phrase-play">🔊</div>';
        row.addEventListener("click", function () { speak(ph.zh); });
        list.appendChild(row);
      });
    }
    data.categories.forEach(function (cat, i) {
      var t = document.createElement("div");
      t.className = "phrase-tab"; t.textContent = cat.name;
      t.addEventListener("click", function () { render(i); });
      tabs.appendChild(t);
    });
    render(0);
    if ("speechSynthesis" in window) { window.speechSynthesis.getVoices(); }
  }

  // ---------- Dietary card ----------
  if (id === "dietary-card") {
    var box = $("#diet-options"), card = $("#diet-card");
    data.options.forEach(function (opt) {
      var l = document.createElement("label");
      l.className = "diet-opt";
      l.innerHTML = '<input type="checkbox" value="' + opt.id + '"><span>' + esc(opt.en) + "</span>";
      box.appendChild(l);
    });
    function renderCard() {
      var picked = Array.prototype.slice.call(box.querySelectorAll("input:checked")).map(function (i) { return i.value; });
      var html = '<div class="diet-head">' + esc(data.header) + "</div>";
      if (!picked.length) {
        html += '<div class="diet-empty">Select your needs above — your card will appear here in Chinese.</div>';
      } else {
        data.options.forEach(function (opt) {
          if (picked.indexOf(opt.id) !== -1) {
            html += '<div class="diet-line">' + esc(opt.zh) + "<small>" + esc(opt.en) + "</small></div>";
          }
        });
      }
      html += '<div class="diet-foot">' + esc(data.footer) + "</div>";
      card.innerHTML = html;
    }
    box.addEventListener("change", renderCard);
    renderCard();
    $("#diet-print").addEventListener("click", function () { window.print(); });
  }
})();
