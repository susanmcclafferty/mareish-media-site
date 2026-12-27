/* Mareish Media site script: inquiry form, room-view rail, light image protection.
   To deliver inquiries by email, set FORM_ENDPOINT to the form service address
   (for example a Formspree form URL). Left empty, the form shows a preview message.
   Newsletter: set NEWS_ENDPOINT to the email service's form address once the account exists.
   Left empty, the sign-up box shows a preview message. */
(function(){
  var FORM_ENDPOINT = "";

  var veil = document.getElementById("veil");
  var sheet = document.getElementById("sheet");
  var form = document.getElementById("inqForm");
  var err = document.getElementById("inqErr");
  var doneMsg = document.getElementById("doneMsg");
  var last = null;

  function open(work){
    last = document.activeElement;
    sheet.classList.remove("sent");
    err.textContent = "";
    form.reset();
    document.getElementById("f-work").value = work || "";
    document.getElementById("inqSub").textContent = work
      ? "About “" + work + "”. Susan replies personally."
      : "Tell Susan which work interests you. She replies personally.";
    veil.classList.add("on");
    document.getElementById("f-name").focus();
  }
  function close(){
    veil.classList.remove("on");
    if (last && last.focus) last.focus();
  }

  document.addEventListener("click", function(e){
    var q = e.target.closest("[data-inquire]");
    if (q){ e.preventDefault(); open(q.getAttribute("data-inquire")); return; }
    if (e.target.closest("[data-close]") || e.target === veil){ close(); return; }
    var b = e.target.closest("[data-rail]");
    if (b){
      var r = document.getElementById("rail");
      if (!r) return;
      var s = r.querySelector(".slide");
      r.scrollBy({left: (+b.getAttribute("data-rail")) * ((s ? s.getBoundingClientRect().width : 400) + 20), behavior: "smooth"});
    }
  });
  document.addEventListener("keydown", function(e){
    if (e.key === "Escape" && veil.classList.contains("on")) close();
    if (e.target && e.target.id === "rail" && (e.key === "ArrowRight" || e.key === "ArrowLeft")){
      e.preventDefault();
      var btn = document.querySelector('[data-rail="' + (e.key === "ArrowRight" ? 1 : -1) + '"]');
      if (btn) btn.click();
    }
  });
  document.addEventListener("contextmenu", function(e){ if (e.target.tagName === "IMG") e.preventDefault(); });

  form.addEventListener("submit", function(e){
    e.preventDefault();
    var n = form.name.value.trim(), m = form.email.value.trim();
    if (!n || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(m)){
      err.textContent = "Please add your name and a valid email address.";
      return;
    }
    if (!FORM_ENDPOINT){
      doneMsg.textContent = "Preview only: once the site is live, this inquiry will be delivered to Susan's inbox.";
      sheet.classList.add("sent");
      return;
    }
    err.textContent = "Sending…";
    fetch(FORM_ENDPOINT, {method: "POST", headers: {"Accept": "application/json"}, body: new FormData(form)})
      .then(function(r){
        if (!r.ok) throw new Error("bad status");
        err.textContent = "";
        doneMsg.textContent = "Your inquiry has been sent. Susan will reply personally.";
        sheet.classList.add("sent");
      })
      .catch(function(){
        err.textContent = "Your inquiry could not be sent. Please email info@mareishmedia.com instead.";
      });
  });

  /* ---- newsletter sign-up ---- */
  var NEWS_ENDPOINT = "";
  var NEWS_DELAY = 4000;          // milliseconds before the box appears
  var NEWS_SNOOZE_DAYS = 30;      // after "No thanks", wait this long before showing again
  var nveil = document.getElementById("nveil");
  var nsheet = document.getElementById("nsheet");
  var nform = document.getElementById("newsForm");
  var nerr = document.getElementById("newsErr");
  var nlast = null;
  function store(k, v){ try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch(e){ return null; } }
  function nopen(){
    if (!nveil) return;
    nlast = document.activeElement;
    nsheet.classList.remove("sent"); nerr.textContent = "";
    nveil.hidden = false;
    requestAnimationFrame(function(){ nveil.classList.add("on"); });
    if (window.matchMedia("(min-width:700px)").matches) document.getElementById("n-name").focus({preventScroll:true});
  }
  function nclose(snooze){
    nveil.classList.remove("on");
    setTimeout(function(){ nveil.hidden = true; }, 250);
    if (snooze) store("mm_news", "snooze:" + Date.now());
    if (nlast && nlast.focus) nlast.focus({preventScroll:true});
  }
  function shouldShow(){
    var v = store("mm_news");
    if (!v) return true;
    if (v === "joined") return false;
    var t = +v.split(":")[1] || 0;
    return Date.now() - t > NEWS_SNOOZE_DAYS * 864e5;
  }
  if (nveil){
    if (shouldShow()) setTimeout(function(){ if (!veil.classList.contains("on")) nopen(); }, NEWS_DELAY);
    document.addEventListener("click", function(e){
      if (e.target.closest("[data-news]")){ e.preventDefault(); nopen(); return; }
      if (e.target.closest("[data-nclose]") || e.target === nveil){ nclose(!nsheet.classList.contains("sent")); }
    });
    document.addEventListener("keydown", function(e){ if (e.key === "Escape" && nveil.classList.contains("on")) nclose(true); });
    nform.addEventListener("submit", function(e){
      e.preventDefault();
      var m = nform.email_address.value.trim();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(m)){ nerr.textContent = "Please add a valid email address."; return; }
      function done(msg){ nerr.textContent = ""; document.getElementById("newsDone").textContent = msg; nsheet.classList.add("sent"); store("mm_news", "joined"); }
      if (!NEWS_ENDPOINT){ done("Preview only: once the newsletter account is connected, this will add you to Susan's list."); return; }
      nerr.textContent = "Joining…";
      fetch(NEWS_ENDPOINT, {method: "POST", headers: {"Accept": "application/json"}, body: new FormData(nform)})
        .then(function(r){ if (!r.ok) throw new Error("bad status"); done("You're on the list. Please check your inbox to confirm your email."); })
        .catch(function(){ nerr.textContent = "Something went wrong. Please try again, or email info@mareishmedia.com."; });
    });
  }
})();
