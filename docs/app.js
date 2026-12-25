/* Sound Recognition Prototype — showcase page behaviour (no dependencies) */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Sticky nav background on scroll ---------- */
  var nav = document.getElementById('nav');
  function onScroll() {
    if (nav) nav.classList.toggle('scrolled', window.scrollY > 10);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- Reveal elements when they enter the viewport ---------- */
  var revealEls = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
  var showInView = function () {
    revealEls.forEach(function (el) {
      if (el.classList.contains('in')) return;
      var rect = el.getBoundingClientRect();
      if (rect.top < window.innerHeight * 0.96 && rect.bottom > 0) el.classList.add('in');
    });
  };
  if ('IntersectionObserver' in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
    showInView();
    window.addEventListener('load', showInView);
  } else {
    revealEls.forEach(function (el) { el.classList.add('in'); });
  }
  window.__srReady = true;

  /* ---------- Animated waveform behind the hero ---------- */
  var canvas = document.getElementById('wave');
  if (canvas && canvas.getContext && !reduceMotion) {
    var ctx = canvas.getContext('2d');
    var dpr = 1, w = 0, h = 0, rafId = null, heroVisible = true;

    var resize = function () {
      var rect = canvas.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = rect.width;
      h = rect.height;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    var drawWave = function (T) {
      if (!w || !h) return;
      ctx.clearRect(0, 0, w, h);
      var centerY = h * 0.17;
      for (var layer = 0; layer < 3; layer++) {
        var amp = h * (0.085 - layer * 0.018);
        var freq = 0.0075 + layer * 0.0028;
        var speed = 1.1 + layer * 0.55;
        var grad = ctx.createLinearGradient(0, 0, w, 0);
        var a = 0.62 - layer * 0.14;
        grad.addColorStop(0.00, 'rgba(34,211,238,0)');
        grad.addColorStop(0.22, 'rgba(34,211,238,' + a + ')');
        grad.addColorStop(0.52, 'rgba(129,140,248,' + a + ')');
        grad.addColorStop(0.80, 'rgba(192,132,252,' + (a * 0.85) + ')');
        grad.addColorStop(1.00, 'rgba(192,132,252,0)');
        ctx.strokeStyle = grad;
        ctx.lineWidth = 2.1 - layer * 0.5;
        ctx.lineJoin = 'round';
        ctx.beginPath();
        for (var x = 0; x <= w; x += 5) {
          var u = x / w;
          var env = Math.pow(Math.sin(Math.PI * u), 1.25) * (0.8 + 0.2 * Math.sin(T * 0.6 + layer));
          var y = centerY
            + Math.sin(x * freq + T * speed + layer * 1.7) * amp * env
            + Math.sin(x * freq * 2.35 - T * speed * 1.35 + layer) * amp * 0.42 * env
            + Math.sin(x * freq * 0.55 + T * speed * 0.55 + 1) * amp * 0.5 * env;
          if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    };

    var loop = function (now) {
      drawWave(now / 1000);
      rafId = window.requestAnimationFrame(loop);
    };

    var start = function () {
      if (rafId === null && heroVisible && !document.hidden) {
        rafId = window.requestAnimationFrame(loop);
      }
    };
    var stop = function () {
      if (rafId !== null) {
        window.cancelAnimationFrame(rafId);
        rafId = null;
      }
    };

    resize();
    drawWave(0);
    start();

    window.addEventListener('resize', function () {
      resize();
      if (rafId === null) drawWave(performance.now() / 1000);
    });
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) stop(); else start();
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        heroVisible = entries[0].isIntersecting;
        if (heroVisible) start(); else stop();
      }, { threshold: 0 }).observe(canvas);
    }
  }

  /* ---------- Lightbox for plots ---------- */
  var dialog = document.getElementById('lightbox');
  var dialogImg = document.getElementById('lightbox-img');
  var dialogCap = document.getElementById('lightbox-cap');
  if (dialog && dialog.showModal) {
    document.querySelectorAll('.zoom').forEach(function (btn) {
      btn.addEventListener('click', function () {
        dialogImg.src = btn.getAttribute('data-full') || '';
        dialogImg.alt = btn.getAttribute('data-caption') || '';
        dialogCap.textContent = btn.getAttribute('data-caption') || '';
        dialog.showModal();
      });
    });
    dialog.addEventListener('click', function (event) {
      if (event.target === dialog) dialog.close();
    });
  }

  /* ---------- Copy terminal commands ---------- */
  var copyBtn = document.getElementById('copy-cmd');
  var codeBlock = document.getElementById('term-code');
  if (copyBtn && codeBlock && navigator.clipboard) {
    copyBtn.addEventListener('click', function () {
      var text = codeBlock.innerText.replace(/^\$\s?/gm, '');
      navigator.clipboard.writeText(text).then(function () {
        copyBtn.textContent = 'Copied!';
        window.setTimeout(function () { copyBtn.textContent = 'Copy'; }, 1800);
      }).catch(function () { /* clipboard unavailable: do nothing */ });
    });
  }
})();
