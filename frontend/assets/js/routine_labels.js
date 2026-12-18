/* 12-18 루틴 분석 "성분 표기 한눈에 보기"
   루틴 결과에는 알레르기 유발 성분·향료·오일류 값이 없어서, 제품 정보 API(/api/products/{id})에서 읽어 O/X를 채워요.
   O 표기 있음 · X 표기 없음 · – 정보 부족(전성분이 없거나 불러오지 못함) */
(function () {
  var box = document.getElementById('routine-label-matrix');
  if (!box) return;
  var ids = (box.getAttribute('data-product-ids') || '').split(',').filter(Boolean);
  if (!ids.length) return;
  var KEYS = [
    ['allergen', '알레르기 유발 성분'], ['fragrance', '향료'], ['oil', '오일/유지'],
    ['essential_oil', '에센셜 오일'], ['silicone', '실리콘'], ['solubilizer', '가용화제']
  ];

  function namesOf(f, key) {
    // 값이 없으면 null(정보 부족), 표기가 없으면 [], 있으면 이름 목록
    if (!f || !f.ingredients || !f.ingredients.length) return null;
    if (key === 'allergen') return (f.allergens || []).map(function (a) { return a.allergen_name; });
    if (key === 'fragrance') {
      if (f.fragrance_status === 'listed') return (f.fragrance_names && f.fragrance_names.length) ? f.fragrance_names : ['향료'];
      return f.fragrance_status === 'not_listed' ? [] : null;
    }
    if (!f.oil_ingredients) return null;
    return f.oil_ingredients[key] || [];
  }

  function load(id) {
    return fetch('/api/products/' + encodeURIComponent(id), { headers: { 'Accept': 'application/json' } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; });
  }

  Promise.all(ids.map(load)).then(function (facts) {
    var byId = {};
    ids.forEach(function (id, i) { byId[id] = facts[i]; });
    var anyO = false;
    var body = box.querySelector('.rpt-lbl-names-body');

    KEYS.forEach(function (k) {
      var row = box.querySelector('.rpt-lbl-row[data-key="' + k[0] + '"]');
      if (!row) return;
      var lines = [];
      row.querySelectorAll('.rpt-lbl-cell').forEach(function (cell, idx) {
        var pid = cell.getAttribute('data-pid');
        var names = namesOf(byId[pid], k[0]);
        var mark = cell.querySelector('.rpt-lbl-mark');
        mark.classList.remove('is-wait');
        if (names === null) { mark.textContent = '–'; mark.className = 'rpt-lbl-mark is-na'; mark.setAttribute('aria-label', '정보 부족'); }
        else if (names.length) {
          mark.textContent = 'O'; mark.className = 'rpt-lbl-mark is-o'; mark.setAttribute('aria-label', '표기 있음');
          anyO = true;
          var head = box.querySelectorAll('.rpt-lbl-head .rpt-lbl-prod')[idx];
          lines.push({ cat: head ? head.textContent.trim() : '', img: head ? head.querySelector('img').getAttribute('src') : '', names: names });
        } else { mark.textContent = 'X'; mark.className = 'rpt-lbl-mark is-x'; mark.setAttribute('aria-label', '표기 없음'); }
      });
      if (lines.length) {
        var g = document.createElement('div'); g.className = 'rpt-lbl-names-group';
        var t = document.createElement('div'); t.className = 'rpt-lbl-names-title'; t.textContent = k[1];
        g.appendChild(t);
        lines.forEach(function (l) {
          var r = document.createElement('div'); r.className = 'rpt-lbl-names-row';
          var who = document.createElement('span'); who.className = 'rpt-lbl-names-who';
          var im = document.createElement('img'); im.src = l.img; im.alt = '';
          who.appendChild(im); who.appendChild(document.createTextNode(l.cat));
          var v = document.createElement('span'); v.className = 'rpt-lbl-names-val'; v.textContent = l.names.join(', ');
          r.appendChild(who); r.appendChild(v); g.appendChild(r);
        });
        body.appendChild(g);
      }
    });
    box.querySelector('.rpt-lbl-names').hidden = !anyO;
    box.querySelector('.rpt-lbl-empty').hidden = anyO;
  });
})();
