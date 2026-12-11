// PokeVIO project page: benchmark tabs, figure lightbox, looping video, BibTeX copy, chart tooltips.
// Plain DOM code, no dependencies. The page stays fully readable without JavaScript.
(function () {
  'use strict';

  // ---------- Wide tables: fade the right edge while more columns can be scrolled into view ----------
  var scrollers = Array.prototype.slice.call(document.querySelectorAll('.table-container'));
  function updateScrollHints() {
    scrollers.forEach(function (el) {
      var more = el.scrollWidth - el.clientWidth - el.scrollLeft > 1;
      el.classList.toggle('is-scrollable', more);
    });
  }
  scrollers.forEach(function (el) {
    el.addEventListener('scroll', updateScrollHints, { passive: true });
  });
  window.addEventListener('resize', updateScrollHints);
  window.addEventListener('load', updateScrollHints);
  Array.prototype.forEach.call(document.querySelectorAll('details'), function (d) {
    d.addEventListener('toggle', updateScrollHints);
  });
  updateScrollHints();

  // ---------- Benchmark tabs ----------
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.pv-tabs [role="tab"]'));

  function selectTab(tab, moveFocus) {
    tabs.forEach(function (t) {
      var active = t === tab;
      t.setAttribute('aria-selected', active ? 'true' : 'false');
      t.tabIndex = active ? 0 : -1;
      t.parentElement.classList.toggle('is-active', active);
      var panel = document.getElementById(t.getAttribute('aria-controls'));
      if (panel) panel.classList.toggle('is-active', active);
    });
    if (moveFocus) tab.focus();
    updateScrollHints();
  }

  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function (e) {
      e.preventDefault();
      selectTab(tab, false);
    });
    tab.addEventListener('keydown', function (e) {
      var next = null;
      if (e.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
      else if (e.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
      else if (e.key === 'Home') next = tabs[0];
      else if (e.key === 'End') next = tabs[tabs.length - 1];
      if (next) {
        e.preventDefault();
        selectTab(next, true);
      }
    });
  });

  if (tabs.length) {
    // Open the tab named in the URL (e.g. index.html#panel-tumvi), otherwise the first one.
    var wanted = tabs.filter(function (t) { return t.getAttribute('href') === window.location.hash; })[0];
    selectTab(wanted || tabs[0], false);
  }

  // ---------- Figure lightbox ----------
  var lightbox = document.getElementById('pvLightbox');
  if (lightbox && typeof lightbox.showModal === 'function') {
    var bigImage = lightbox.querySelector('img');
    Array.prototype.forEach.call(document.querySelectorAll('a.pv-zoom'), function (link) {
      link.addEventListener('click', function (e) {
        if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; // let "open in new tab" work
        if (window.matchMedia('(max-width: 768px)').matches) return; // phones: open the image itself and pinch-zoom
        e.preventDefault();
        var thumb = link.querySelector('img');
        bigImage.src = link.href;
        bigImage.alt = thumb ? thumb.alt : '';
        lightbox.showModal();
      });
    });
    // Clicking anywhere (image, backdrop, or the close button) closes it; Esc is handled by <dialog>.
    lightbox.addEventListener('click', function () { lightbox.close(); });
  }

  // ---------- Looping videos: load and play when scrolled into view, pause when scrolled away ----------
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reduceMotion && 'IntersectionObserver' in window) {
    Array.prototype.forEach.call(document.querySelectorAll('video.pv-autoplay'), function (video) {
      var wanted = true;          // false once the visitor pauses the video themselves
      var pausedByScroll = false;
      video.addEventListener('play', function () { wanted = true; });
      video.addEventListener('pause', function () {
        if (!pausedByScroll) wanted = false;
        pausedByScroll = false;
      });
      new IntersectionObserver(function (entries) {
        var visible = entries[entries.length - 1].isIntersecting;
        if (visible && wanted && video.paused) {
          video.muted = true;     // browsers only allow unprompted playback of muted video
          var started = video.play();
          if (started && started.catch) started.catch(function () { /* blocked: the play button remains */ });
        } else if (!visible && !video.paused) {
          pausedByScroll = true;
          video.pause();
        }
      }, { threshold: 0.25 }).observe(video);
    });
  }

  // ---------- Copy BibTeX ----------
  var copyButton = document.getElementById('copyBibtex');
  var citation = document.getElementById('bibtexCitation');
  if (copyButton && citation) {
    copyButton.addEventListener('click', function () {
      var text = citation.textContent.trim();
      var done = function () {
        copyButton.textContent = 'Copied!';
        window.setTimeout(function () { copyButton.textContent = 'Copy'; }, 2000);
      };
      var fallback = function () {
        var area = document.createElement('textarea');
        area.value = text;
        area.setAttribute('readonly', '');
        area.style.position = 'fixed';
        area.style.opacity = '0';
        document.body.appendChild(area);
        area.select();
        try { document.execCommand('copy'); done(); } catch (err) { /* nothing more to try */ }
        document.body.removeChild(area);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, fallback);
      } else {
        fallback();
      }
    });
  }

  // ---------- Chart tooltips (hover and keyboard focus) ----------
  var tooltip = document.getElementById('pvTooltip');
  var rows = Array.prototype.slice.call(document.querySelectorAll('.pv-bar-row'));
  if (tooltip && rows.length) {
    var fill = function (row) {
      tooltip.textContent = '';
      var value = document.createElement('div');
      value.className = 'pv-tip-value';
      value.textContent = row.getAttribute('data-value');
      var name = document.createElement('div');
      name.className = 'pv-tip-name';
      var key = document.createElement('span');
      key.className = 'pv-tip-key' + (row.classList.contains('is-focus') ? ' is-focus' : '');
      name.appendChild(key);
      name.appendChild(document.createTextNode(row.getAttribute('data-name')));
      var detail = document.createElement('div');
      detail.textContent = row.getAttribute('data-detail');
      tooltip.appendChild(value);
      tooltip.appendChild(name);
      tooltip.appendChild(detail);
    };
    var place = function (x, y) {
      var pad = 12;
      var w = tooltip.offsetWidth;
      var h = tooltip.offsetHeight;
      var left = Math.min(x + 14, window.innerWidth - w - pad);
      var top = y - h - 12;
      if (top < pad) top = y + 18;
      tooltip.style.left = Math.max(pad, left) + 'px';
      tooltip.style.top = top + 'px';
    };
    var focusedRow = null;   // row whose tooltip was opened from the keyboard
    var hide = function () { tooltip.hidden = true; };
    var placeAtBar = function (row) {
      var bar = row.querySelector('.pv-bar').getBoundingClientRect();
      place(bar.right, bar.top);
    };

    rows.forEach(function (row) {
      row.addEventListener('pointerenter', function (e) { fill(row); tooltip.hidden = false; place(e.clientX, e.clientY); });
      row.addEventListener('pointermove', function (e) {
        if (tooltip.hidden) { fill(row); tooltip.hidden = false; }   // e.g. hidden by a scroll while the pointer stayed on the row
        place(e.clientX, e.clientY);
      });
      row.addEventListener('pointerleave', function () {
        if (focusedRow) { fill(focusedRow); placeAtBar(focusedRow); } else { hide(); }
      });
      row.addEventListener('focus', function () {
        focusedRow = row;
        fill(row);
        tooltip.hidden = false;
        placeAtBar(row);
      });
      row.addEventListener('blur', function () { focusedRow = null; hide(); });
    });
    // Focusing a row can scroll it into view: keep a keyboard tooltip attached to its bar, drop a pointer one.
    window.addEventListener('scroll', function () {
      if (focusedRow) placeAtBar(focusedRow); else hide();
    }, { passive: true });
  }
})();
