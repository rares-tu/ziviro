/* Ziviro – Webshop-Logik (statisch, alle Prozesse gemockt; keine Daten verlassen den Browser) */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  /* ---------- Speicher (localStorage mit Rückfall auf Arbeitsspeicher) ---------- */
  var memory = {};
  var store = {
    get: function (k, d) {
      try { var v = window.localStorage.getItem(k); return v === null ? d : JSON.parse(v); }
      catch (e) { return k in memory ? memory[k] : d; }
    },
    set: function (k, v) {
      try { window.localStorage.setItem(k, JSON.stringify(v)); } catch (e) { memory[k] = v; }
    },
    remove: function (k) {
      try { window.localStorage.removeItem(k); } catch (e) { delete memory[k]; }
    }
  };

  /* ---------- Live-Region für Statusmeldungen ---------- */
  function announce(msg) {
    var live = document.getElementById("live");
    if (!live) return;
    live.textContent = "";
    window.setTimeout(function () { live.textContent = msg; }, 50);
  }

  /* ---------- Produktkatalog ---------- */
  var PRODUCTS = {
    "plus-monat": { name: "Ziviro Plus – Monatsabo", price: 1.99, period: "pro Monat", type: "abo", group: "abo" },
    "pro-monat": { name: "Ziviro Pro – Monatsabo", price: 4.99, period: "pro Monat", type: "abo", group: "abo" },
    "lifetime": { name: "Ziviro Lifetime", price: 99.0, period: "einmalig", type: "inhalt" }
  };
  var VAT = 0.2;
  function euro(n) { return n.toLocaleString("de-AT", { style: "currency", currency: "EUR" }); }

  function getCart() { return store.get("zv_cart", []).filter(function (id) { return PRODUCTS[id]; }); }
  function setCart(c) { store.set("zv_cart", c); updateCartCount(); }

  function updateCartCount() {
    var n = getCart().length;
    var els = document.querySelectorAll("[data-cart-count]");
    for (var i = 0; i < els.length; i++) els[i].textContent = String(n);
    var links = document.querySelectorAll("[data-cart-link]");
    for (var j = 0; j < links.length; j++) links[j].setAttribute("aria-label", "Warenkorb, " + n + (n === 1 ? " Artikel" : " Artikel"));
  }

  function addToCart(id) {
    var p = PRODUCTS[id]; if (!p) return;
    var cart = getCart();
    if (cart.indexOf(id) !== -1) { announce(p.name + " ist bereits im Warenkorb."); return; }
    var replaced = null;
    if (p.group) {
      cart = cart.filter(function (x) {
        if (PRODUCTS[x].group === p.group) { replaced = PRODUCTS[x].name; return false; }
        return true;
      });
    }
    cart.push(id); setCart(cart);
    announce(p.name + " wurde in den Warenkorb gelegt." + (replaced ? " Es ist nur ein Abo möglich, daher wurde „" + replaced + "“ ersetzt." : "") + " Artikel im Warenkorb: " + cart.length + ".");
  }

  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest("[data-add]");
    if (btn) { addToCart(btn.getAttribute("data-add")); }
    var free = ev.target.closest("[data-free-download]");
    if (free) {
      var status = document.getElementById("free-status");
      status.hidden = false;
      status.textContent = "Simulation: Der Download von Ziviro Free würde jetzt starten. Es wurde keine Datei übertragen.";
    }
  });

  /* ---------- Warenkorbseite ---------- */
  function renderCart() {
    var root = document.getElementById("cart-root");
    if (!root) return;
    var cart = getCart();
    var tbody = document.getElementById("cart-items");
    var empty = document.getElementById("cart-empty");
    var filled = document.getElementById("cart-filled");
    tbody.innerHTML = "";
    if (!cart.length) { empty.hidden = false; filled.hidden = true; return; }
    empty.hidden = true; filled.hidden = false;
    var total = 0, hasContent = false;
    cart.forEach(function (id) {
      var p = PRODUCTS[id]; total += p.price; if (p.type === "inhalt") hasContent = true;
      var tr = document.createElement("tr");
      var th = document.createElement("th"); th.scope = "row"; th.textContent = p.name;
      var tdP = document.createElement("td"); tdP.textContent = p.period;
      var tdV = document.createElement("td"); tdV.className = "num"; tdV.textContent = euro(p.price);
      var tdA = document.createElement("td");
      var b = document.createElement("button"); b.type = "button"; b.className = "btn btn-secondary btn-small";
      b.textContent = "Entfernen"; b.setAttribute("aria-label", p.name + " entfernen");
      b.addEventListener("click", function () {
        setCart(getCart().filter(function (x) { return x !== id; }));
        renderCart(); announce(p.name + " wurde entfernt.");
        var target = filled.hidden ? empty.querySelector("a") : document.getElementById("cart-heading");
        if (target) target.focus();
      });
      tdA.appendChild(b);
      tr.appendChild(th); tr.appendChild(tdP); tr.appendChild(tdV); tr.appendChild(tdA); tbody.appendChild(tr);
    });
    var net = total / (1 + VAT);
    document.getElementById("sum-net").textContent = euro(net);
    document.getElementById("sum-vat").textContent = euro(total - net);
    document.getElementById("sum-total").textContent = euro(total);
    var dc = document.getElementById("digital-consent");
    if (dc) dc.hidden = !hasContent;
  }

  /* ---------- Formularvalidierung (barrierefrei) ---------- */
  function validate(form, rules) {
    var errors = [];
    rules.forEach(function (r) {
      var el = form.querySelector("#" + r.id);
      var errEl = document.getElementById(r.id + "-error");
      var msg = "";
      if (el && !el.closest("[hidden]")) {
        var val = el.type === "checkbox" ? el.checked : (el.type === "radio" ? !!form.querySelector("input[name='" + el.name + "']:checked") : el.value.trim());
        if (r.required && !val) msg = r.msg;
        else if (r.email && val && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(val)) msg = r.emailMsg;
      }
      if (errEl) errEl.textContent = msg;
      if (el && el.type !== "radio") el.setAttribute("aria-invalid", msg ? "true" : "false");
      if (msg) errors.push({ id: r.id, msg: msg });
    });
    var summary = form.querySelector(".error-summary");
    if (summary) {
      var list = summary.querySelector("ul");
      list.innerHTML = "";
      errors.forEach(function (e) {
        var li = document.createElement("li"); var a = document.createElement("a");
        a.href = "#" + e.id; a.textContent = e.msg;
        a.addEventListener("click", function (ev) { ev.preventDefault(); var t = document.getElementById(e.id); if (t) t.focus(); });
        li.appendChild(a); list.appendChild(li);
      });
      summary.hidden = errors.length === 0;
      if (errors.length) {
        summary.querySelector("h2").textContent = errors.length === 1 ? "Bitte 1 Eingabe korrigieren:" : "Bitte " + errors.length + " Eingaben korrigieren:";
        summary.focus();
      }
    }
    return errors.length === 0;
  }

  /* Checkout */
  var checkout = document.getElementById("checkout-form");
  if (checkout) {
    checkout.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var ok = validate(checkout, [
        { id: "co-name", required: true, msg: "Bitte geben Sie Ihren Namen ein." },
        { id: "co-email", required: true, email: true, msg: "Bitte geben Sie Ihre E-Mail-Adresse ein.", emailMsg: "Die E-Mail-Adresse ist ungültig. Beispiel: name@beispiel.at" },
        { id: "co-street", required: true, msg: "Bitte geben Sie Straße und Hausnummer ein." },
        { id: "co-zip", required: true, msg: "Bitte geben Sie die Postleitzahl ein." },
        { id: "co-city", required: true, msg: "Bitte geben Sie den Ort ein." },
        { id: "co-pay-card", required: true, msg: "Bitte wählen Sie eine Zahlungsart." },
        { id: "co-license", required: true, msg: "Bitte bestätigen Sie die Lizenzbedingungen." }
      ]);
      if (!ok) return;
      var cart = getCart();
      var nr = "ZV-" + new Date().getFullYear() + "-" + Math.floor(100000 + Math.random() * 899999);
      var early = document.getElementById("co-early");
      var box = document.getElementById("order-success");
      document.getElementById("order-nr").textContent = nr;
      document.getElementById("order-mail").textContent = document.getElementById("co-email").value.trim();
      var ul = document.getElementById("order-list"); ul.innerHTML = "";
      cart.forEach(function (id) { var li = document.createElement("li"); li.textContent = PRODUCTS[id].name + " – " + euro(PRODUCTS[id].price); ul.appendChild(li); });
      document.getElementById("order-delivery").textContent = "Lizenzschlüssel bzw. Downloads würden jetzt bereitgestellt (simuliert).";
      setCart([]);
      document.getElementById("cart-root").hidden = true;
      box.hidden = false;
      var h = box.querySelector("h2"); h.focus();
      announce("Bestellung " + nr + " wurde simuliert abgeschlossen.");
    });
  }

  /* Kontaktformular */
  var contact = document.getElementById("contact-form");
  if (contact) {
    contact.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var ok = validate(contact, [
        { id: "ct-name", required: true, msg: "Bitte geben Sie Ihren Namen ein." },
        { id: "ct-email", required: true, email: true, msg: "Bitte geben Sie Ihre E-Mail-Adresse ein.", emailMsg: "Die E-Mail-Adresse ist ungültig. Beispiel: name@beispiel.at" },
        { id: "ct-topic", required: true, msg: "Bitte wählen Sie ein Thema." },
        { id: "ct-msg", required: true, msg: "Bitte schreiben Sie uns eine Nachricht." }
      ]);
      if (!ok) return;
      contact.hidden = true;
      var s = document.getElementById("contact-success"); s.hidden = false; s.querySelector("h2").focus();
    });
    var contactFields = contact.querySelector("#contact-fields");
    if (contactFields) contactFields.disabled = false;
  }

  /* Newsletter */
  var nl = document.getElementById("newsletter-form");
  if (nl) {
    nl.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var ok = validate(nl, [
        { id: "nl-email", required: true, email: true, msg: "Bitte geben Sie Ihre E-Mail-Adresse ein.", emailMsg: "Die E-Mail-Adresse ist ungültig. Beispiel: name@beispiel.at" },
        { id: "nl-consent", required: true, msg: "Bitte bestätigen Sie die Einwilligung." }
      ]);
      if (!ok) return;
      document.getElementById("nl-status").textContent = "Fast geschafft! Sie erhalten nun eine E-Mail mit Bestätigungslink (simuliert).";
      nl.reset();
    });
  }

  /* ---------- Cookie-/Speicher-Einwilligung ---------- */
  var banner = document.getElementById("consent");
  function applyConsent(c) {
    if (c && c.analytics) mockAnalytics();
  }
  function mockAnalytics() {
    /* Simulation einer selbst gehosteten Webanalyse (Matomo). Es werden KEINE Daten übertragen. */
    if (window.console) console.info("[Simulation] Webanalyse aktiv – Seitenaufruf würde anonymisiert gezählt:", location.pathname);
  }
  function saveConsent(analytics) {
    var c = { necessary: true, analytics: !!analytics, date: new Date().toISOString(), version: 1 };
    store.set("zv_consent", c);
    if (!analytics) store.remove("zv_analytics_mock");
    banner.hidden = true;
    applyConsent(c);
    announce(analytics ? "Einstellungen gespeichert: Webanalyse erlaubt." : "Einstellungen gespeichert: nur notwendige Speicherung.");
    var target = document.getElementById("inhalt"); if (target) target.focus();
  }
  if (banner) {
    var consent = store.get("zv_consent", null);
    var stat = document.getElementById("consent-analytics");
    if (!consent) banner.hidden = false; else { applyConsent(consent); }
    document.getElementById("consent-reject").addEventListener("click", function () { saveConsent(false); });
    document.getElementById("consent-accept").addEventListener("click", function () { saveConsent(true); });
    document.getElementById("consent-save").addEventListener("click", function () { saveConsent(stat.checked); });
    var openers = document.querySelectorAll("[data-consent-open]");
    for (var i = 0; i < openers.length; i++) {
      openers[i].addEventListener("click", function () {
        var c = store.get("zv_consent", null); stat.checked = !!(c && c.analytics);
        banner.hidden = false; banner.querySelector("h2").focus();
      });
    }
  }

  /* ---------- Gewohnheiten-Demo mit Abhak-Ton ---------- */
  var demo = document.getElementById("demo");
  if (demo) {
    var boxes = demo.querySelectorAll("input[type=checkbox]");
    var prog = document.getElementById("demo-progress");
    var out = document.getElementById("demo-status");
    var streakEl = document.getElementById("demo-streak");
    var soundBtn = document.getElementById("demo-sound");
    var audio = document.getElementById("demo-audio");
    var BASE_STREAK = 12;
    soundBtn.addEventListener("click", function () {
      soundBtn.setAttribute("aria-pressed", soundBtn.getAttribute("aria-pressed") === "true" ? "false" : "true");
    });
    function update(changed) {
      var done = 0; for (var i = 0; i < boxes.length; i++) if (boxes[i].checked) done++;
      prog.value = done; prog.textContent = done + " von " + boxes.length;
      var all = done === boxes.length;
      streakEl.textContent = String(all ? BASE_STREAK + 1 : BASE_STREAK);
      out.textContent = all ? "Alles erledigt! Die Erfolgsserie steigt auf " + (BASE_STREAK + 1) + " Tage." : done + " von " + boxes.length + " Gewohnheiten heute erledigt.";
      if (changed && changed.checked && soundBtn.getAttribute("aria-pressed") === "true" && audio) {
        try { audio.currentTime = 0; var pr = audio.play(); if (pr && pr.catch) pr.catch(function () {}); } catch (e) {}
      }
    }
    for (var k = 0; k < boxes.length; k++) boxes[k].addEventListener("change", function (e) { update(e.target); });
    update();
  }

  /* ---------- Sanftes Einblenden beim Scrollen ---------- */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    for (var r = 0; r < reveals.length; r++) io.observe(reveals[r]);
  } else {
    for (var q = 0; q < reveals.length; q++) reveals[q].classList.add("is-in");
  }
  /* Fokus in ausgeblendeten Bereichen: sofort sichtbar machen */
  document.addEventListener("focusin", function (ev) { var el = ev.target.closest && ev.target.closest(".reveal"); if (el) el.classList.add("is-in"); });



  updateCartCount();
  renderCart();
})();
