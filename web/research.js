/* Standalone research comparison: intentionally independent from Three.js and app.js. */
(() => {
  const results = {
    clean: { fixed:[81.6,0.99,82.7,88.9], learned:[85.9,0.91,86.6,92.3] },
    degraded: { fixed:[72.8,1.84,67.2,75.0], learned:[76.8,1.88,69.4,78.3] },
    shift: { fixed:[68.3,1.64,58.5,70.9], learned:[61.1,1.46,51.8,66.6] },
    silent_rf: { fixed:[48.0,1.58,39.1,53.1], learned:[51.9,1.61,43.4,58.0] }
  };
  const text = {
    ar: {
      fixed:'الدمج الثابت (مرجع)', learned:'الدمج المتعلّم',
      shift:'في تغيّر الظروف، تفوّق الدمج الثابت في الرصد عند العتبة المختارة على التحقق.',
      learnedWin:'في هذا الظرف، حقق الدمج المتعلّم رصدًا أعلى عند العتبة المختارة على التحقق.'
    },
    en: {
      fixed:'Fixed fusion (reference)', learned:'Learned fusion',
      shift:'Under distribution shift, fixed fusion detected more at the validation-selected threshold.',
      learnedWin:'In this condition, learned fusion detected more at the validation-selected threshold.'
    }
  };
  function update() {
    const select = document.getElementById('researchConditionSelect');
    if (!select || !results[select.value]) return;
    const result = results[select.value];
    const fixedIds = ['researchFixedDetection','researchFixedFar','researchFixedFroc1','researchFixedFroc2'];
    const learnedIds = ['researchLearnedDetection','researchLearnedFar','researchLearnedFroc1','researchLearnedFroc2'];
    fixedIds.forEach((id,i) => { const el=document.getElementById(id); if(el) el.textContent=i===1?result.fixed[i].toFixed(2):result.fixed[i].toFixed(1)+'%'; });
    learnedIds.forEach((id,i) => { const el=document.getElementById(id); if(el) el.textContent=i===1?result.learned[i].toFixed(2):result.learned[i].toFixed(1)+'%'; });
    const lang = document.documentElement.lang === 'en' ? 'en' : 'ar';
    const takeaway = document.getElementById('researchTakeaway');
    if (takeaway) takeaway.textContent = select.value==='shift' || result.learned[0]<result.fixed[0] ? text[lang].shift : text[lang].learnedWin;
  }
  function init() {
    const select = document.getElementById('researchConditionSelect');
    if (!select) return;
    select.addEventListener('change', update);
    const language = document.getElementById('languageToggle');
    if (language) language.addEventListener('click', () => window.setTimeout(update, 0));
    update();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once:true});
  else init();
})();
