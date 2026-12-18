/**
 * analysis_report.js - 바텀 시트, 세그먼트 탭, ⓘ 팝오버, 펼치기 동작
 */
(function() {
  'use strict';

  function initSheets() {
    var triggers = document.querySelectorAll('[data-open-sheet]');
    triggers.forEach(function(btn) {
      btn.addEventListener('click', function(e) {
        e.preventDefault();
        var sheetId = btn.getAttribute('data-open-sheet');
        var sheet = document.getElementById(sheetId);
        if (sheet) {
          sheet.classList.add('is-open');
          document.body.classList.add('rpt-sheet-locked');
        }
      });
    });

    var closes = document.querySelectorAll('[data-close-sheet], .rpt-sheet-backdrop, .rpt-sheet-handle');
    closes.forEach(function(el) {
      el.addEventListener('click', function() {
        var sheet = el.closest('.rpt-sheet-container');
        if (sheet) {
          sheet.classList.remove('is-open');
          if (!document.querySelector('.rpt-sheet-container.is-open')) {
            document.body.classList.remove('rpt-sheet-locked');
          }
        }
      });
    });

    // Escape key to close
    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape') {
        var openSheet = document.querySelector('.rpt-sheet-container.is-open');
        if (openSheet) {
          openSheet.classList.remove('is-open');
          document.body.classList.remove('rpt-sheet-locked');
        }
      }
    });
  }

  function initProductTabsInSheet() {
    var chips = document.querySelectorAll('.rpt-sheet-product-chip');
    chips.forEach(function(chip) {
      chip.addEventListener('click', function() {
        var sheet = chip.closest('.rpt-sheet-container');
        if (!sheet) return;
        var targetIdx = chip.getAttribute('data-product-idx');
        sheet.querySelectorAll('.rpt-sheet-product-chip').forEach(function(c) {
          c.classList.toggle('is-active', c === chip);
        });
        sheet.querySelectorAll('.rpt-product-detail-pane').forEach(function(pane) {
          pane.hidden = pane.getAttribute('data-product-idx') !== targetIdx;
        });
      });
    });
  }

  function initSegmentTabs() {
    var tabs = document.querySelectorAll('.rpt-seg-btn');
    tabs.forEach(function(tab) {
      tab.addEventListener('click', function() {
        var seg = tab.closest('.rpt-seg-tabs');
        if (!seg) return;
        var targetId = tab.getAttribute('data-seg-target');
        var container = seg.parentElement;
        seg.querySelectorAll('.rpt-seg-btn').forEach(function(t) {
          var on = t === tab;
          t.classList.toggle('is-active', on);
          t.setAttribute('aria-selected', String(on));
        });
        container.querySelectorAll('.rpt-seg-pane').forEach(function(p) {
          p.hidden = p.id !== targetId;
        });
      });
    });
  }

  function initExpandToggles() {
    var expandBtns = document.querySelectorAll('[data-expand-target]');
    expandBtns.forEach(function(btn) {
      btn.addEventListener('click', function() {
        var targetId = btn.getAttribute('data-expand-target');
        var target = document.getElementById(targetId);
        if (target) {
          var isExpanded = target.classList.contains('is-expanded');
          target.classList.toggle('is-expanded', !isExpanded);
          btn.textContent = !isExpanded ? (btn.getAttribute('data-collapse-text') || '접기') : (btn.getAttribute('data-expand-text') || '나머지 성분 펼치기');
        }
      });
    });
  }

  function initInfoPopovers() {
    var triggers = document.querySelectorAll('.rpt-info-trigger');
    var popover = document.getElementById('rpt-info-popover');
    if (!popover) {
      popover = document.createElement('div');
      popover.id = 'rpt-info-popover';
      popover.className = 'rpt-info-popover';
      popover.hidden = true;
      popover.innerHTML = '<div class="rpt-info-popover-inner"><strong class="rpt-info-popover-title"></strong><p class="rpt-info-popover-desc"></p></div><button type="button" class="rpt-info-popover-close" aria-label="닫기">✕</button>';
      document.body.appendChild(popover);
      popover.querySelector('.rpt-info-popover-close').addEventListener('click', function() {
        popover.hidden = true;
      });
    }

    triggers.forEach(function(trig) {
      trig.addEventListener('click', function(e) {
        e.stopPropagation();
        var title = trig.getAttribute('data-info-title');
        var desc = trig.getAttribute('data-info-desc');
        popover.querySelector('.rpt-info-popover-title').textContent = title;
        popover.querySelector('.rpt-info-popover-desc').textContent = desc;
        
        var rect = trig.getBoundingClientRect();
        popover.style.top = (rect.bottom + window.scrollY + 6) + 'px';
        var left = rect.left + window.scrollX - 100;
        if (left < 10) left = 10;
        if (left + 260 > window.innerWidth) left = window.innerWidth - 270;
        popover.style.left = left + 'px';
        popover.hidden = false;
      });
    });

    document.addEventListener('click', function(e) {
      if (!popover.hidden && !popover.contains(e.target) && !e.target.closest('.rpt-info-trigger')) {
        popover.hidden = true;
      }
    });
  }

  function initFuncToggles() {
    var toggles = document.querySelectorAll('.rpt-func-toggle');
    toggles.forEach(function(btn) {
      btn.addEventListener('click', function() {
        var targetId = btn.getAttribute('data-toggle-target');
        var panel = document.getElementById(targetId);
        if (!panel) return;
        var isHidden = panel.hidden;
        panel.hidden = !isHidden;
        btn.setAttribute('aria-expanded', String(isHidden));
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function() {
    initSheets();
    initProductTabsInSheet();
    initSegmentTabs();
    initExpandToggles();
    initInfoPopovers();
    initFuncToggles();
  });
})();
