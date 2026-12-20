// 탐색 첫 화면에 보이는 제품 중 광고 사진인 39개만 같은 제품의 제품 단독 사진으로 바꿔 보여 준다 (데이터의 image_url은 그대로 둔다)
(function () {
  var MAP = {
    'A00000020459416ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0020/A00000020459414ko.jpg',  // 1194 AHC 프로 샷 콜라 쥬비네이션 리프팅 세럼
    'A00000024671701ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0024/A00000024671703ko.jpg',  // 281 보호 하이퍼 말차 올인원 로션
    'A00000022972304ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0022/A00000022972301ko.jpg',  // 891 LBB 보습 진정 쿨링 피부장벽 토너
    'A00000024378718ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0024/A00000024378710ko.jpg',  // 1862 CKD 레티노콜라겐 괄사 리프팅 세럼
    'A00000023654374ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0023/A00000023654306ko.jpg',  // 122 VT 리들샷 포맨 올인원
    'A00000021955430ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0021/A00000021955418ko.jpg',  // 568 구달 어성초 무기자차 선크림
    'A00000016579723ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0016/A00000016579713ko.jpg',  // 421 넘버즈인 1번 클렌징 오일
    'A00000100553004ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0100/A00000100553003ko.jpg',  // 1667 LBB 탄력 리프팅 세럼
    'A00000025708314ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0025/A00000025708304ko.jpg',  // 176 그라펜 포어올킬 클린로션
    'A00000025098036ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0025/A00000025098012ko.jpg',  // 429 넘버즈인 3번 클렌징 오일
    'A00000022424917ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0022/A00000022424904ko.png',  // 1472 NDP 히알루로닉 세럼
    'A00000024840123ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0024/A00000024840102ko.jpg',  // 330 네오젠 넥스트 글로우 수분 크림
    'A00000024475633ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0024/A00000024475619ko.jpg',  // 441 뉴트로지나 딥클린 클렌징 오일
    'A00000022824836ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0022/A00000022824807ko.jpg',  // 503 뉴트로지나 딥클린 클렌징로션
    'A00000020764042ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0020/A00000020764010ko.jpg',  // 412 닥터지 그린딥 포어 클렌징밤
    'A00000014802332ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0014/A00000014802322ko.jpg',  // 381 닥터지 약산성 클렌징 젤 폼
    'A00000026740521ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0026/A00000026740520ko.png',  // 525 더페이스샵 미감수 클렌징 티슈
    'A00000025729618ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0025/A00000025729604ko.jpg',  // 366 듀이트리 하이 아미노 젤 클렌저
    'A00000014558137ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0014/A00000014558105ko.jpg',  // 398 라곰 셀럽 마이크로 폼 클렌저
    'A00000020165017ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0020/A00000020165018ko.jpg',  // 726 구달 어성초 히알루론 수딩 토너
    'A00000025708409ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0025/A00000025708404ko.jpg',  // 771 그라펜 포어올킬 미스트토너
    'A00000020474514ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0020/A00000020474511ko.jpg',  // 1445 AHC 프로샷 글루타 브라이트 세럼
    'A00000018954415ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0018/A00000018954408ko.jpg',  // 1409 VT 리들샷 300 에센스
    'A00000014766109ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0014/A00000014766103ko.jpg',  // 205 AHC 온리 포맨 로션
    'A00000014921138ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0014/A00000014921111ko.jpg',  // 126 AHC 온리포맨 올인원 에센스
    'A00000014921426ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0014/A00000014921418ko.jpg',  // 147 AHC 온리포맨 포어 프레쉬 올인원
    'A00000026198409ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0026/A00000026198405ko.jpg',  // 298 AHC 프로샷 온리 포맨 노세범 올인원
    'A00000100183314ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0100/A00000100183301ko.png',  // 97 넘버즈인 3번 화잘먹 로션
    'A00000022320757ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0022/A00000022320713ko.jpg',  // 567 AHC 마스터즈 아쿠아리치 선크림
    'A00000018298940ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0018/A00000018298902ko.jpg',  // 609 AHC 마스터즈 에어리치 선스틱
    'A00000025021307ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0025/A00000025021301ko.jpg',  // 677 AHC 마스터즈 틴티드 메쉬 선쿠션
    'A00000021955628ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0021/A00000021955629ko.jpg',  // 550 구달 어성초 톤업 선크림
    'A00000018278231ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0018/A00000018278201ko.jpg',  // 602 구달 어성초 쿨링 선스틱
    'A00000023194422ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0023/A00000023194402ko.png',  // 616 그라펜 선포켓 오일 컷 스틱
    'A00000021996938ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0021/A00000021996903ko.jpg',  // 622 네이처리퍼블릭 알로에 선스틱
    'A00000025361404ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0025/A00000025361407ko.png',  // 623 니베아 실키 유브이 스틱
    'A00000010787412ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0010/A00000010787407ko.jpg',  // 624 닥터아토 실키 포켓 선 스틱
    'A00000025364417ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0025/A00000025364404ko.jpg',  // 615 닥터자르트 에브리 선데이 선스틱
    'A00000018016261ko': 'https://image.oliveyoung.co.kr/cfimages/cf-goods/uploads/images/thumbnails/400/10/0000/0018/A00000018016218ko.jpg'  // 555 닥터지 그린 마일드 업 선 플러스
  };
  var KEYS = Object.keys(MAP);

  function swap(img) {
    var src = img.getAttribute('src') || '';
    for (var i = 0; i < KEYS.length; i++) {
      if (src.indexOf(KEYS[i]) !== -1) {
        img.setAttribute('src', MAP[KEYS[i]]);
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
