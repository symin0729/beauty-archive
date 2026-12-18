// 정해진 행동 이름만 전달해요. 사용자 입력과 제품 정보는 보내지 않아요.
(function () {
  const events = new Set(['click_compare_product', 'click_routine_analysis', 'click_replace_preview', 'click_bottom_nav', 'click_add_to_vanity', 'vanity_add_success', 'view_routine_result', 'view_replace_result', 'view_compare_result']);
  window.beautyTrack = function (name) {
    if (!events.has(name)) return;
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({event: name});
  };
  document.addEventListener('submit', function (event) {
    const form = event.target;
    const action = new URL(event.submitter?.getAttribute('formaction') || form.action, location.href).pathname;
    const names = {'/compare': 'click_compare_product', '/analysis/routine': 'click_routine_analysis', '/analysis/replace': 'click_replace_preview'};
    if (names[action]) window.beautyTrack(names[action]);
  }, true);
  document.addEventListener('click', function (event) {
    const add = event.target.closest('[data-add-to-vanity], #pick-tray-submit, [data-add-to-slot][data-owned="0"]');
    if (add && !add.disabled) window.beautyTrack('click_add_to_vanity');
    if (event.target.closest('.bottom-tab .tab-item')) window.beautyTrack('click_bottom_nav');
    if (event.target.closest('.btn-detail-compare')) window.beautyTrack('click_compare_product');
  }, true);
  document.querySelectorAll('[data-beauty-result]').forEach(function (el) {
    window.beautyTrack(el.dataset.beautyResult);
  });
})();
