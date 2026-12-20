// 시연용 제품 8개만 제품 단독 사진으로 바꿔 보여 준다 (데이터의 image_url은 그대로 둔다)
(function () {
  var MAP = {
    'A00000018579309ko': '391.jpg',  // 아비브 아크네 폼 클렌저 어성초 폼
    'A00000023749122ko': '780.jpg',  // 코스노리 판테놀 베리어 토너
    'A00000020430624ko': '1775.jpg', // 넘버즈인 1번 수딩세럼
    'A00000023749337ko': '124.jpg',  // 코스노리 판테놀 베리어 에멀전
    'A00000024056226ko': '551.jpg',  // 풀리 쌀 세라 수분 선크림
    'A00000100587601ko': '15.jpg',   // 리덴스 톤앤스팟 글루타치온 글로우 토너
    'A00000012550718ko': '945.jpg',  // 라운드랩 1025 독도 토너
    'A00000025769814ko': '1095.jpg'  // 달바 비타 캡슐 세럼 나이아신아마이드 5퍼센트
  };
  var BASE = '/static/img/demo_products/';
  var KEYS = Object.keys(MAP);

  function swap(img) {
    var src = img.getAttribute('src') || '';
    if (src.indexOf(BASE) === 0) return;
    for (var i = 0; i < KEYS.length; i++) {
      if (src.indexOf(KEYS[i]) !== -1) {
        img.setAttribute('src', BASE + MAP[KEYS[i]]);
        img.style.objectFit = 'contain';
        img.style.background = '#FFFFFF';
        return;
      }
    }
  }
  function scan(root) {
    if (!root || !root.querySelectorAll) return;
    if (root.tagName === 'IMG') swap(root);
    root.querySelectorAll('img').forEach(swap);
  }

  scan(document);
  document.addEventListener('DOMContentLoaded', function () { scan(document); });
  new MutationObserver(function (list) {
    list.forEach(function (m) {
      if (m.type === 'attributes') swap(m.target);
      m.addedNodes && m.addedNodes.forEach(scan);
    });
  }).observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ['src'] });
})();
