import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const copy = {
  ar: {
    workspace:'مساحة العمل', researchEyebrow:'سؤال الدراسة', researchTitle:'هل يحافظ الدمج المتعلّم على الرصد عند تغيّر الظروف؟', researchSubtitle:'قارني نقطة التشغيل ومعدل الإنذار الفعلي مع FROC عند معدل إنذار موحّد.', researchCondition:'ظرف الاختبار', researchDegraded:'ظروف متدهورة', researchShift:'تغيّر الظروف', researchSystem:'النظام', researchDetection:'الرصد عند العتبة المثبتة', researchLearned:'الدمج المتعلّم', researchFiveSeeds:'القيم الملخصة تجمع خمس بذور؛ رسم FROC المنشور يعرض البذرة 0.', researchReportLink:'التقرير الكامل ↗', researchShiftTakeaway:'في تغيّر الظروف، تفوّق الدمج الثابت في الرصد عند العتبة المختارة على التحقق.', researchLearnedTakeaway:'في هذا الظرف، حقق الدمج المتعلّم رصدًا أعلى عند العتبة المختارة على التحقق.', overview:'نظرة عامة', simulation:'المحاكاة', sensors:'الحساسات', method:'المنهجية',
    projectStatus:'مشروع بحثي', projectName:'محاكاة تجريبية', projectNote:'كل القراءات اصطناعية ولا تمثل أجهزة ميدانية.', buildLabel:'نسخة العرض', researcher:'مختبر مرصد',
    crumbLab:'مختبر الرصد', crumbDash:'لوحة المحاكاة', offlineDemo:'محاكاة محلية', eyebrow:'مختبر الاستشعار متعدد المصادر',
    title:'صورة أوضح، من إشارات متعددة.', subtitle:'استكشف كيف تتغير موثوقية الرصد عندما تتعاون الحساسات في ظروف مختلفة.',
    session:'جلسة تجريبية', sceneTitle:'المشهد ثلاثي الأبعاد', sceneSub:'بيئة اصطناعية · عرض متحرك', scenario:'السيناريو', clear:'سماء صافية', dust:'غبار كثيف', wind:'رياح وضجيج', silent:'هدف بلا RF',
    syntheticWorld:'عالم محاكاة', sector:'قطاع تجريبي', sensorNode:'عقدة حساس', syntheticTrack:'مسار اصطناعي', coverage:'نطاق توضيحي', dragHint:'اسحب لتدوير المشهد · عجلة الفأرة للتقريب',
    selectedTarget:'الهدف المحدد', tracked:'قيد التتبع', fusionConfidence:'مؤشر دمج توضيحي', runScenario:'شغّل السيناريو', airPicture:'ملخص المشهد', airPictureSub:'قراءات العرض الحالية',
    activeTracks:'مسارات اصطناعية', withinScenario:'ضمن السيناريو', alerts:'تنبيهات تجريبية', nodesOnline:'عقد العرض', recentSignals:'آخر الإشارات', clearAll:'مسح',
    researchNote:'تنبيه بحثي', researchNoteText:'المؤشرات المعروضة تعليمية واصطناعية؛ لا تتصل بحساسات أو أنظمة تشغيلية.',
    sensorHealth:'حالة الحساسات', sensorHealthSub:'مؤشرات جودة توضيحية على مشهد اصطناعي', allSensors:'عدد العقد: ', active:'نشط', qualityEstimate:'تقدير جودة توضيحي', signalLevel:'مستوى الإشارة', acoustic:'الصوت', thermal:'حراري', fusion:'دمج الإشارات', adaptive:'دمج تجريبي', combinedScore:'مؤشر توضيحي', model:'النموذج', demoModel:'قواعد توضيحية', fixedRef:'الدمج الثابت (مرجع)',
    signalTrend:'تغيّر جودة الإشارة', signalTrendSub:'قراءة تجريبية خلال آخر 60 ثانية', now:'الآن', methodTitle:'كيف تُقرأ اللوحة؟', methodSub:'نموذج العرض الحالي',
    methodOne:'إشارات مولّدة', methodOneText:'المشهد ينتج قياسات اصطناعية لكل قناة.', methodTwo:'تقدير الجودة', methodTwoText:'المؤشرات هنا للعرض وليست نموذجًا مدرّبًا.', methodThree:'قرار توضيحي', methodThreeText:'مؤشر الدمج لا يمثل دقة كشف ميدانية.',
    footerNote:'محاكاة تعليمية · لا تستخدم لاتخاذ قرارات تشغيلية', projectDocs:'توثيق المشروع ↗', excellent:'ممتاز', good:'جيد', medium:'متوسط', weak:'منخفض',
    alertDrone:'إشارة جوية مرصودة', alertBird:'قراءة غير حاسمة', alertTrack:'مسار اصطناعي جديد', seenNow:'الآن', seenAgo:'منذ دقيقة', paused:'المحاكاة متوقفة', resumed:'استؤنفت المحاكاة', runAdded:'أُضيفت جولة عرض جديدة',
  },
  en: {
    researchEyebrow:'Study question', researchTitle:'Does learned fusion preserve detection when conditions change?', researchSubtitle:'Compare the validation-selected operating point and realized FAR with FROC at matched false-alert rates.', researchCondition:'Test condition', researchDegraded:'Degraded conditions', researchShift:'Distribution shift', researchSystem:'System', researchDetection:'Detection at selected threshold', researchLearned:'Learned fusion', researchFiveSeeds:'Summary values pool five seeds; the published FROC figure shows seed 0.', researchReportLink:'Full report ↗', researchShiftTakeaway:'Under shift, fixed fusion detected more at the validation-selected threshold.', researchLearnedTakeaway:'In this condition, learned fusion detected more at the validation-selected threshold.', workspace:'WORKSPACE', overview:'Overview', simulation:'Simulation', sensors:'Sensors', method:'Method',
    projectStatus:'RESEARCH PROJECT', projectName:'Experimental simulation', projectNote:'All readings are synthetic, not field-device data.', buildLabel:'Demo build', researcher:'Murasid Lab',
    crumbLab:'Sensing lab', crumbDash:'Simulation dashboard', offlineDemo:'Local simulation', eyebrow:'MULTI-SENSOR AIRSPACE LAB',
    title:'A clearer picture, from many signals.', subtitle:'Explore how sensing confidence changes as channels work together under different conditions.',
    session:'Demo session', sceneTitle:'3D environment', sceneSub:'Synthetic scene · animated preview', scenario:'Scenario', clear:'Clear sky', dust:'Dense dust', wind:'Wind & noise', silent:'RF-silent target',
    syntheticWorld:'SIMULATED WORLD', sector:'DEMO SECTOR', sensorNode:'Sensor node', syntheticTrack:'Synthetic track', coverage:'Illustrative range', dragHint:'Drag to orbit · scroll to zoom',
    selectedTarget:'SELECTED OBJECT', tracked:'TRACKED', fusionConfidence:'Illustrative fusion indicator', runScenario:'Run scenario', airPicture:'Scene summary', airPictureSub:'Current demo readings',
    activeTracks:'Synthetic tracks', withinScenario:'in this scenario', alerts:'Demo alerts', nodesOnline:'Demo nodes', recentSignals:'Recent signals', clearAll:'Clear',
    researchNote:'Research note', researchNoteText:'All displayed indicators are synthetic and educational; no sensors or operational systems are connected.',
    sensorHealth:'Sensor health', sensorHealthSub:'Illustrative quality indicators on a synthetic scene', allSensors:'Nodes: ', active:'ACTIVE', qualityEstimate:'ILLUSTRATIVE QUALITY', signalLevel:'Signal level', acoustic:'Acoustic', thermal:'Thermal', fusion:'Signal fusion', adaptive:'DEMO FUSION', combinedScore:'Illustrative indicator', model:'Model', demoModel:'Rule-based demo', fixedRef:'Fixed fusion (reference)',
    signalTrend:'Signal quality over time', signalTrendSub:'Synthetic readings · last 60 seconds', now:'NOW', methodTitle:'How to read this dashboard', methodSub:'Current demo model',
    methodOne:'Generated signals', methodOneText:'The scene generates synthetic readings for each channel.', methodTwo:'Quality estimate', methodTwoText:'These indicators are illustrative, not a trained model.', methodThree:'Illustrative decision', methodThreeText:'The fusion indicator is not field detection accuracy.',
    footerNote:'Educational simulation · not for operational decisions', projectDocs:'Project docs ↗', excellent:'Excellent', good:'Good', medium:'Moderate', weak:'Low',
    alertDrone:'Air signal observed', alertBird:'Ambiguous reading', alertTrack:'Synthetic track added', seenNow:'NOW', seenAgo:'1 MIN AGO', paused:'Simulation paused', resumed:'Simulation resumed', runAdded:'A new demo round was added',
  }
};

let lang = 'ar';
let scenario = 'clear';
let nodeCount = 3;
let paused = false;
let round = 0;
let alertTotal = 2;
let qualities = { acoustic: 78, thermal: 84, rf: 89 };
let histories = { acoustic: [], thermal: [], rf: [] };
let simulationTime = 0;
const $ = (id) => document.getElementById(id);
const t = (key) => copy[lang][key] || key;

const sceneHost = $('threeScene');
let scene, camera, renderer, controls, clock;
let nodes = [];
let movers = [];
let rangeMeshes = [];
let terrainMaterial;
let rendererAvailable = false;
let fallbackFrame = 0;

function buildScene() {
  try {
    scene = new THREE.Scene();
    scene.background = new THREE.Color('#101b20');
    scene.fog = new THREE.FogExp2('#101b20', 0.018);
    camera = new THREE.PerspectiveCamera(42, sceneHost.clientWidth / sceneHost.clientHeight, 0.1, 150);
    camera.position.set(11, 12, 18);
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(sceneHost.clientWidth, sceneHost.clientHeight);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;
    sceneHost.appendChild(renderer.domElement);
    controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 0.9, 0);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.maxPolarAngle = Math.PI * 0.48;
    controls.minDistance = 8;
    controls.maxDistance = 29;
    clock = new THREE.Clock();

    scene.add(new THREE.HemisphereLight(0xc8ddd6, 0x141b1a, 2.0));
    const key = new THREE.DirectionalLight(0xf2d6ae, 2.7);
    key.position.set(-7, 15, 8);
    scene.add(key);
    const rim = new THREE.DirectionalLight(0x66d8b4, 1.0);
    rim.position.set(7, 8, -9);
    scene.add(rim);

    const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 48, 1, 1), new THREE.MeshStandardMaterial({ color: 0x23332c, roughness: 0.98, metalness: 0.01 }));
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -0.08;
    scene.add(ground);
    terrainMaterial = ground.material;
    const grid = new THREE.GridHelper(36, 36, 0x43665d, 0x30443e);
    grid.position.y = 0.015;
    grid.material.transparent = true;
    grid.material.opacity = 0.22;
    scene.add(grid);

    // Simulated perimeter and a few low-poly ridges provide depth without implying a real site.
    const boundaryPoints = [new THREE.Vector3(-14, 0.05, -5), new THREE.Vector3(-8, 0.05, -4.4), new THREE.Vector3(-1, 0.05, -5.1), new THREE.Vector3(6, 0.05, -4.3), new THREE.Vector3(14, 0.05, -4.8)];
    const boundary = new THREE.Line(new THREE.BufferGeometry().setFromPoints(boundaryPoints), new THREE.LineDashedMaterial({ color: 0xc89f61, dashSize: 0.45, gapSize: 0.28, transparent: true, opacity: 0.66 }));
    boundary.computeLineDistances();
    scene.add(boundary);

    for (let i = 0; i < 3; i++) nodes.push(makeNode([-8, 0, 8][i], [-1.5, -3.2, -1.3][i], i));
    const route = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-12, 4.5, 4), new THREE.Vector3(-7, 5.4, 1.2),
      new THREE.Vector3(-1, 4.1, 0.1), new THREE.Vector3(5, 5.6, -1.2),
      new THREE.Vector3(12, 4.4, -3.4),
    ]);
    const routeLine = new THREE.Line(new THREE.BufferGeometry().setFromPoints(route.getPoints(100)), new THREE.LineDashedMaterial({ color: 0xd8ac65, dashSize: 0.22, gapSize: 0.24, transparent: true, opacity: 0.40 }));
    routeLine.computeLineDistances();
    scene.add(routeLine);
    movers.push(makeMover('drone', route, 0.024, 0.05));
    movers.push(makeMover('bird', new THREE.CatmullRomCurve3([
      new THREE.Vector3(-11, 2.2, -5), new THREE.Vector3(-5, 2.8, -3.7), new THREE.Vector3(0, 2.1, -6), new THREE.Vector3(8, 2.6, -4.5), new THREE.Vector3(12, 2.0, -5.8),
    ]), 0.035, 0.47));
    movers.push(makeMover('plane', new THREE.CatmullRomCurve3([
      new THREE.Vector3(12, 7, 5), new THREE.Vector3(5, 7.4, 5.8), new THREE.Vector3(-2, 6.6, 6.2), new THREE.Vector3(-10, 7.2, 5),
    ]), 0.018, 0.23));

    controls.update();
    rendererAvailable = true;
    window.addEventListener('resize', resizeScene);
    renderer.setAnimationLoop(animateScene);
  } catch (error) {
    // WebGL can be unavailable in sandboxed browsers. Keep the scene useful with
    // a lightweight canvas projection instead of leaving an empty panel.
    console.info('WebGL unavailable; using the 2.5D canvas preview.', error.message);
    rendererAvailable = false;
    scene = null;
    terrainMaterial = null;
    sceneHost.innerHTML = '<canvas class="scene-fallback-canvas" role="img" aria-label="Illustrative 2.5D simulated airspace preview"></canvas>';
    drawFallbackScene();
    return;
  }
}

function drawFallbackScene() {
  const canvas = sceneHost.querySelector('canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.max(1, Math.round(sceneHost.clientWidth * dpr));
    canvas.height = Math.max(1, Math.round(sceneHost.clientHeight * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  resize();
  window.addEventListener('resize', resize);
  const project = (x, z, y = 0) => {
    const scale = Math.min(sceneHost.clientWidth / 38, sceneHost.clientHeight / 19);
    return [sceneHost.clientWidth * 0.51 + (x - z) * scale * 0.62,
      sceneHost.clientHeight * 0.57 + (x + z) * scale * 0.21 - y * scale * 0.66];
  };
  const line = (points, color, width = 1, dash = []) => {
    ctx.beginPath();
    points.forEach(([x, z, y], i) => { const [px, py] = project(x, z, y); i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); });
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.setLineDash(dash); ctx.stroke(); ctx.setLineDash([]);
  };
  const frame = (now) => {
    if (!canvas.isConnected) return;
    const w = sceneHost.clientWidth, h = sceneHost.clientHeight;
    ctx.clearRect(0, 0, w, h);
    const glow = ctx.createRadialGradient(w * .5, h * .68, 4, w * .5, h * .68, h * .65);
    glow.addColorStop(0, '#1e3b32'); glow.addColorStop(1, '#101a22');
    ctx.fillStyle = glow; ctx.fillRect(0, 0, w, h);

    const ground = [[-15,-7,0],[15,-7,0],[15,10,0],[-15,10,0]].map(([x,z,y])=>project(x,z,y));
    ctx.beginPath(); ground.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y)); ctx.closePath();
    ctx.fillStyle = scenario === 'dust' ? '#39342b' : '#1b302b'; ctx.fill();
    for (let x = -14; x <= 14; x += 2) line([[x,-7,0],[x,10,0]], 'rgba(145,185,166,.13)', .65);
    for (let z = -6; z <= 10; z += 2) line([[-14,z,0],[14,z,0]], 'rgba(145,185,166,.13)', .65);
    line([[-15,-4.8,.05],[-8,-4.2,.05],[-1,-5,.05],[6,-4.2,.05],[15,-4.7,.05]], 'rgba(225,183,116,.72)', 1.3, [5,4]);

    const nodePoints = [[-8,-1.5],[0,-3.2],[8,-1.3]];
    nodePoints.forEach(([x,z],i) => {
      const [px,py] = project(x,z,0);
      ctx.save(); ctx.translate(px, py);
      ctx.fillStyle = 'rgba(103,223,189,.08)'; ctx.strokeStyle = 'rgba(103,223,189,.23)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.ellipse(0, 2, 43, 14, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#25352f'; ctx.fillRect(-5,-7,10,8);
      ctx.fillStyle = '#93a69c'; ctx.fillRect(-1,-34,2,28);
      ctx.fillStyle = '#67dfbd'; ctx.shadowColor = '#67dfbd'; ctx.shadowBlur = 9;
      ctx.beginPath(); ctx.arc(0,-37,3.2,0,Math.PI*2); ctx.fill(); ctx.shadowBlur = 0;
      ctx.fillStyle = 'rgba(211,228,221,.62)'; ctx.font = '8px Inter, sans-serif'; ctx.textAlign = 'center'; ctx.fillText(`NODE 0${i+1}`,0,17);
      ctx.restore();
    });

    const pulse = (now % 9000) / 9000;
    const tracks = [
      {name:'UAV', color:'#e9b56d', pts:[[-12,4,4.5],[-7,1.2,5.4],[-1,.1,4.2],[5,-1.2,5.5],[12,-3.4,4.4]]},
      {name:'BIRD', color:'#aebdb7', pts:[[-11,-5,2.3],[-5,-3.7,2.8],[0,-6,2.1],[8,-4.5,2.7],[12,-5.8,2.1]]},
      {name:'AIR', color:'#80aebe', pts:[[12,5,7],[5,5.8,7.4],[-2,6.2,6.6],[-10,5,7.2]]},
    ];
    tracks.forEach((track,index) => {
      const pts = track.pts;
      line(pts, `${track.color}88`, 1.1, [3,4]);
      const pos = pulse * (index===1?0.8:1) + index * .29;
      const scaled = (pos % 1) * (pts.length-1), segment = Math.floor(scaled), f = scaled-segment;
      const a=pts[segment], b=pts[Math.min(segment+1,pts.length-1)];
      const p=project(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,a[2]+(b[2]-a[2])*f);
      ctx.beginPath(); ctx.arc(p[0],p[1],index===0?4:3,0,Math.PI*2); ctx.fillStyle=track.color; ctx.shadowColor=track.color; ctx.shadowBlur=10; ctx.fill(); ctx.shadowBlur=0;
    });
    ctx.fillStyle='rgba(202,220,212,.45)'; ctx.font='8px Inter, sans-serif'; ctx.textAlign='right';
    ctx.fillText('2.5D CANVAS PREVIEW',w-14,h-12);
    fallbackFrame = window.requestAnimationFrame(frame);
  };
  if (fallbackFrame) window.cancelAnimationFrame(fallbackFrame);
  fallbackFrame = window.requestAnimationFrame(frame);
}

function makeNode(x, z, index) {
  const group = new THREE.Group();
  group.position.set(x, 0, z);
  const metal = new THREE.MeshStandardMaterial({ color: 0x71877e, metalness: 0.62, roughness: 0.42 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x202e2c, metalness: 0.36, roughness: 0.7 });
  const glow = new THREE.MeshBasicMaterial({ color: 0x67dfbd, transparent: true, opacity: 0.9 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.52, 0.20, 8), dark);
  base.position.y = 0.1; group.add(base);
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.11, 1.28, 8), metal);
  mast.position.y = 0.83; group.add(mast);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.21, 0.08, 12), dark);
  collar.position.y = 1.47; group.add(collar);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.35, 0.48), new THREE.MeshStandardMaterial({ color: 0x364943, metalness: 0.4, roughness: 0.38 }));
  head.position.y = 1.68; group.add(head);
  const lens = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), glow);
  lens.position.set(0, 1.69, 0.26); group.add(lens);
  const antenna = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.03, 0.58, 6), metal);
  antenna.position.set(0, 2.14, -0.07); group.add(antenna);
  const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.052, 12, 8), glow);
  beacon.position.set(0, 2.45, -0.07); group.add(beacon);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(3.35, 0.018, 4, 90), new THREE.MeshBasicMaterial({ color: 0x67dfbd, transparent: true, opacity: 0.25 }));
  ring.rotation.x = Math.PI / 2; ring.position.y = 0.035; scene.add(ring);
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(3.45, 0.012, 3, 90), new THREE.MeshBasicMaterial({ color: 0x67dfbd, transparent: true, opacity: 0.11 }));
  ring2.rotation.x = Math.PI / 2; ring2.position.y = 0.04; ring2.scale.set(1, 0.68, 1); scene.add(ring2);
  group.userData.index = index;
  group.userData.beacon = beacon;
  scene.add(group);
  rangeMeshes.push(ring, ring2);
  return group;
}

function makeDrone() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.18, 0.58), new THREE.MeshStandardMaterial({ color: 0xd1a65f, metalness: 0.35, roughness: 0.42 }));
  g.add(body);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.105, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffd386 }));
  nose.position.set(0, 0, -0.32); g.add(nose);
  const rotors = [];
  for (const [x, z] of [[-0.72,-0.65],[0.72,-0.65],[-0.72,0.65],[0.72,0.65]]) {
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.035, 0.06), new THREE.MeshStandardMaterial({ color: 0x81928d, metalness: 0.5, roughness: 0.5 }));
    arm.position.set(x * 0.45, 0, z * 0.45); arm.rotation.y = Math.atan2(z, x); g.add(arm);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.1, 0.08, 12), new THREE.MeshStandardMaterial({ color: 0x202a2a, metalness: 0.5 }));
    hub.position.set(x, 0.05, z); g.add(hub);
    const bladeGroup = new THREE.Group(); bladeGroup.position.set(x, 0.105, z);
    const blade = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.018, 0.055), new THREE.MeshBasicMaterial({ color: 0xaabbb2, transparent: true, opacity: 0.8 }));
    bladeGroup.add(blade); g.add(bladeGroup); rotors.push(bladeGroup);
  }
  g.userData.rotors = rotors;
  return g;
}

function makeBird() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8), new THREE.MeshStandardMaterial({ color: 0xaab6aa, roughness: 0.9 }));
  body.scale.set(1.35, 0.7, 0.65); g.add(body);
  const wings = [];
  for (const sign of [-1, 1]) {
    const wing = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.035, 0.18), new THREE.MeshStandardMaterial({ color: 0x87968c, roughness: 0.9 }));
    wing.position.set(sign * 0.34, 0.015, 0); wing.rotation.z = sign * -0.16; g.add(wing); wings.push(wing);
  }
  g.userData.wings = wings;
  return g;
}

function makePlane() {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0x8ca7b2, metalness: 0.4, roughness: 0.45 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.14, 1.18, 10), mat);
  body.rotation.x = Math.PI / 2; g.add(body);
  const wing = new THREE.Mesh(new THREE.BoxGeometry(1.55, 0.035, 0.30), mat); g.add(wing);
  const tail = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.03, 0.18), mat); tail.position.z = 0.47; g.add(tail);
  const glow = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 8), new THREE.MeshBasicMaterial({ color: 0x98c7d4 }));
  glow.position.set(0, 0, -0.60); g.add(glow);
  return g;
}

function makeMover(type, path, speed, offset) {
  const mesh = type === 'drone' ? makeDrone() : type === 'bird' ? makeBird() : makePlane();
  const color = type === 'drone' ? 0xe3b56f : type === 'bird' ? 0x9eaca3 : 0x84adbd;
  const marker = new THREE.Mesh(new THREE.SphereGeometry(0.075, 12, 8), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.9 }));
  scene.add(mesh, marker);
  return { type, path, speed, offset, mesh, marker, phase: offset };
}

function resizeScene() {
  if (!rendererAvailable) return;
  const w = sceneHost.clientWidth, h = sceneHost.clientHeight;
  camera.aspect = w / Math.max(h, 1); camera.updateProjectionMatrix(); renderer.setSize(w, h);
}

const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function animateScene() {
  if (!rendererAvailable) return;
  const delta = Math.min(clock.getDelta(), 0.05);
  if (!paused && !reduceMotion) simulationTime += delta;
  controls.update();
  movers.forEach((m) => {
    if (!paused && !reduceMotion) m.phase = (m.phase + delta * m.speed) % 1;
    const p = m.path.getPointAt(m.phase);
    const p2 = m.path.getPointAt((m.phase + 0.006) % 1);
    m.mesh.position.copy(p);
    m.mesh.lookAt(p2);
    if (m.type === 'drone') {
      m.mesh.userData.rotors.forEach((rotor, i) => { rotor.rotation.y = simulationTime * (i % 2 ? 32 : -32); });
      m.mesh.position.y += Math.sin(simulationTime * 2.4) * 0.08;
    }
    if (m.type === 'bird') m.mesh.userData.wings.forEach((wing, i) => { wing.rotation.z = (i ? 1 : -1) * (0.1 + Math.sin(simulationTime * 8 + m.offset) * 0.28); });
    m.marker.position.copy(p); m.marker.position.y += 0.22;
  });
  nodes.forEach((n, i) => { n.userData.beacon.material.opacity = 0.58 + 0.32 * Math.sin(simulationTime * 2.1 + i); });
  renderer.render(scene, camera);
}

function resetCamera() {
  if (!rendererAvailable) return;
  camera.position.set(11, 12, 18); controls.target.set(0, 0.9, 0); controls.update();
}

const scenarioScores = {
  clear: { acoustic: 78, thermal: 84, rf: 89, fog: 0.018, terrain: 0x23332c },
  dust: { acoustic: 66, thermal: 47, rf: 86, fog: 0.043, terrain: 0x39332a },
  wind: { acoustic: 43, thermal: 80, rf: 75, fog: 0.024, terrain: 0x29352f },
  silent: { acoustic: 77, thermal: 83, rf: 88, fog: 0.018, terrain: 0x23332c },
};

function signalLabel(value) {
  if (lang === 'ar') return value >= 82 ? t('excellent') : value >= 65 ? t('good') : value >= 45 ? t('medium') : t('weak');
  return value >= 82 ? t('excellent') : value >= 65 ? t('good') : value >= 45 ? t('medium') : t('weak');
}

function updateLanguage() {
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
  document.body.dir = lang === 'ar' ? 'rtl' : 'ltr';
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.dataset.i18n;
    if (copy[lang][key]) el.textContent = copy[lang][key];
  });
  $('languageToggle').textContent = lang === 'ar' ? 'EN' : 'عربي';
  setTargetLabel();
  $('nodeCount').textContent = String(nodeCount).padStart(2, '0');
  $('toggleSensors').querySelector('span').textContent = `${t('allSensors')}${String(nodeCount).padStart(2, '0')}`;
  updateAlerts();
  updateQualities();
  drawChart();
  updateResearchComparison();
}

let replay = null;
let replayIdx = 0;

async function loadReplay() {
  try {
    const res = await fetch('replay.json', { cache: 'no-cache' });
    if (!res.ok) return;
    const data = await res.json();
    if (!data || !data.scenarios) return;
    replay = data;
    copy.ar.demoModel = 'إعادة تشغيل من المحاكي';
    copy.en.demoModel = 'Simulator replay';
    copy.ar.methodTwoText = 'الجودة والاحتمال من نموذج المحاكي على تشغيل اصطناعي مسجَّل (بذرة واحدة).';
    copy.en.methodTwoText = 'Quality and probability come from the simulator model on one recorded synthetic episode (single seed).';
    copy.ar.methodThreeText = 'احتمال الدمج معايَر على بيانات اصطناعية؛ لا يمثل دقة كشف ميدانية.';
    copy.en.methodThreeText = 'Fusion probability is calibrated on synthetic data; it is not field detection accuracy.';
    copy.ar.fusionConfidence = 'احتمال الدمج (محاكاة)';
    copy.en.fusionConfidence = 'Fusion probability (simulated)';
    replayIdx = 0;
    updateLanguage();
  } catch (e) { /* يبقى العرض التوضيحي */ }
}

function updateQualities() {
  const frames = replay && replay.scenarios[scenario] ? replay.scenarios[scenario].frames : null;
  const base = scenarioScores[scenario];
  const jitter = Math.sin(simulationTime * 0.5) * 2.2;
  const visible = {
    acoustic: Math.max(4, Math.min(98, Math.round(base.acoustic + jitter))),
    thermal: Math.max(4, Math.min(98, Math.round(base.thermal + Math.cos(simulationTime * 0.42) * 1.7))),
    rf: Math.max(4, Math.min(98, Math.round(base.rf + Math.sin(simulationTime * 0.31 + 1) * 1.4))),
  };
  let fusion;
  let fixedRef = null;
  if (frames) {
    // الإطار: [y, q_acoustic, q_thermal, q_rf, p_learned, p_fixed]
    const f = frames[replayIdx % frames.length];
    const pct = (v) => Math.max(1, Math.min(99, Math.round(v * 100)));
    visible.acoustic = pct(f[1]); visible.thermal = pct(f[2]); visible.rf = pct(f[3]);
    fusion = pct(f[4]);
    fixedRef = pct(f[5]);
  } else {
    const contribution = scenario === 'silent' ? [visible.acoustic, visible.thermal] : [visible.acoustic, visible.thermal, visible.rf];
    fusion = Math.round(contribution.reduce((a, b) => a + b, 0) / contribution.length);
  }
  $('fixedRefValue').textContent = fixedRef === null ? '—' : `${fixedRef}%`;
  qualities = visible;
  for (const key of ['acoustic', 'thermal', 'rf']) {
    const value = visible[key];
    $(`${key}Value`).innerHTML = `${value}<span>%</span>`;
    $(`${key}Bar`).style.width = `${value}%`;
    $(`${key}Signal`).textContent = key === 'rf' && scenario === 'silent' ? (lang === 'ar' ? 'لا يوجد بث' : 'No emission') : signalLabel(value);
    histories[key].push(value);
    if (histories[key].length > 60) histories[key].shift();
  }
  $('fusionValue').innerHTML = `${fusion}<span>%</span>`;
  $('fusionCardValue').innerHTML = `${fusion}<span>%</span>`;
  $('fusionBar').style.width = `${fusion}%`;
  $('fusionCardBar').style.width = `${fusion}%`;
  drawChart();
}

const researchResults = {
  clean:{fixed:[81.6,0.99,82.7,88.9],learned:[85.9,0.91,86.6,92.3]},
  degraded:{fixed:[72.8,1.84,67.2,75.0],learned:[76.8,1.88,69.4,78.3]},
  shift:{fixed:[68.3,1.64,58.5,70.9],learned:[61.1,1.46,51.8,66.6]},
  silent_rf:{fixed:[48.0,1.58,39.1,53.1],learned:[51.9,1.61,43.4,58.0]}
};
const researchConditionSelect=$('researchConditionSelect');
function updateResearchComparison(){
  if(!researchConditionSelect)return;
  const result=researchResults[researchConditionSelect.value];
  ['researchFixedDetection','researchFixedFar','researchFixedFroc1','researchFixedFroc2'].forEach((id,i)=>$(id).textContent=i===1?result.fixed[i].toFixed(2):result.fixed[i].toFixed(1)+'%');
  ['researchLearnedDetection','researchLearnedFar','researchLearnedFroc1','researchLearnedFroc2'].forEach((id,i)=>$(id).textContent=i===1?result.learned[i].toFixed(2):result.learned[i].toFixed(1)+'%');
  $('researchTakeaway').textContent=researchConditionSelect.value==='shift'||result.learned[0]<result.fixed[0]?copy[lang].researchShiftTakeaway:copy[lang].researchLearnedTakeaway;
}
researchConditionSelect?.addEventListener('change',updateResearchComparison);\nupdateResearchComparison();

function applyScenario() {
  scenario = $('scenarioSelect').value;
  const data = scenarioScores[scenario];
  if (rendererAvailable && scene && terrainMaterial) {
    scene.fog.density = data.fog;
    terrainMaterial.color.setHex(data.terrain);
    rangeMeshes.forEach((ring) => { ring.material.opacity = scenario === 'dust' ? 0.13 : 0.25; });
  }
  replayIdx = 0;
  updateQualities();
  setTargetLabel();
}

function setTargetLabel() {
  const labels = { clear: 'T-01', dust: 'T-02', wind: 'T-03', silent: 'T-04' };
  $('targetLabel').textContent = `UAV · ${labels[scenario] || 'T-01'}`;
}

function addAlert(kind, time = null) {
  const icon = kind === 'drone' ? '⌁' : kind === 'bird' ? '◌' : '✦';
  const title = kind === 'drone' ? t('alertDrone') : kind === 'bird' ? t('alertBird') : t('alertTrack');
  const stamp = time || (round % 2 ? t('seenNow') : t('seenAgo'));
  const row = document.createElement('div');
  row.className = 'alert-row';
  row.innerHTML = `<span class="alert-symbol">${icon}</span><span class="alert-copy"><b>${title}</b><small>${kind === 'drone' ? 'T-01 · DEMO TRACK' : kind === 'bird' ? 'T-02 · AMBIGUOUS' : 'MR-04 · SYNTHETIC'}</small></span><span class="alert-time">${stamp}</span>`;
  const list = $('alertList');
  list.prepend(row);
  while (list.children.length > 3) list.lastElementChild.remove();
  alertTotal += 1;
  $('alertCount').textContent = String(Math.min(alertTotal, 99)).padStart(2, '0');
}

function updateAlerts() {
  const rows = [...$('alertList').querySelectorAll('.alert-row')];
  rows.forEach((row, i) => {
    const small = row.querySelector('.alert-copy small');
    const kind = small?.textContent.includes('AMBIGUOUS') ? 'bird' : small?.textContent.includes('SYNTHETIC') ? 'track' : 'drone';
    row.querySelector('.alert-copy b').textContent = kind === 'bird' ? t('alertBird') : kind === 'track' ? t('alertTrack') : t('alertDrone');
    row.querySelector('.alert-time').textContent = i === 0 ? t('seenNow') : t('seenAgo');
  });
}

function drawChart() {
  const canvas = $('trendChart');
  if (!canvas) return;
  const rect = canvas.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = rect.width * dpr;
  canvas.height = rect.height * dpr;
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);
  const w = rect.width, h = rect.height;
  ctx.clearRect(0, 0, w, h);
  ctx.strokeStyle = 'rgba(175,198,204,.08)'; ctx.lineWidth = 1;
  for (let j = 1; j < 4; j++) { const y = h * j / 4; ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
  const colors = { acoustic: '#7da9ff', thermal: '#e9b56d', rf: '#dc89c2' };
  for (const key of Object.keys(colors)) {
    let values = histories[key];
    if (!values.length) values = Array.from({ length: 60 }, (_, i) => qualities[key] + Math.sin(i * .3) * 3);
    ctx.beginPath();
    values.forEach((v, i) => { const x = i / Math.max(values.length - 1, 1) * w; const y = h - (v / 100) * h; if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); });
    ctx.strokeStyle = colors[key]; ctx.lineWidth = 1.7; ctx.globalAlpha = .84; ctx.stroke(); ctx.globalAlpha = 1;
    const x = w, y = h - (values[values.length - 1] / 100) * h;
    ctx.beginPath(); ctx.arc(x - 1, y, 2.2, 0, Math.PI * 2); ctx.fillStyle = colors[key]; ctx.fill();
  }
}

function refreshClock() {
  $('clock').textContent = new Intl.DateTimeFormat(lang === 'ar' ? 'ar-SA' : 'en-GB', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }).format(new Date());
}

function bindControls() {
  $('languageToggle').addEventListener('click', () => { lang = lang === 'ar' ? 'en' : 'ar'; updateLanguage(); refreshClock(); });
  $('scenarioSelect').addEventListener('change', applyScenario);
  $('pauseButton').addEventListener('click', () => {
    paused = !paused;
    $('pauseButton').textContent = paused ? '▶' : 'Ⅱ';
    $('pauseButton').setAttribute('aria-label', paused ? 'Resume simulation' : 'Pause simulation');
    const tag = document.querySelector('.scene-tag span[data-i18n="syntheticWorld"]');
    if (tag) tag.textContent = paused ? t('paused') : t('syntheticWorld');
  });
  $('resetButton').addEventListener('click', resetCamera);
  $('runButton').addEventListener('click', () => {
    round += 1;
    addAlert(round % 3 === 0 ? 'bird' : 'drone');
    $('trackCount').textContent = String(3 + (round % 2)).padStart(2, '0');
    $('runButton').classList.add('run-flash');
    window.setTimeout(() => $('runButton').classList.remove('run-flash'), 420);
  });
  $('toggleSensors').addEventListener('click', () => {
    nodeCount = nodeCount === 3 ? 1 : nodeCount + 1;
    nodes.forEach((node, i) => { node.visible = i < nodeCount; });
    rangeMeshes.forEach((ring, i) => { ring.visible = Math.floor(i / 2) < nodeCount; });
    $('nodeCount').textContent = String(nodeCount).padStart(2, '0');
    $('toggleSensors').querySelector('span').textContent = `${t('allSensors')}${String(nodeCount).padStart(2, '0')}`;
  });
  $('clearAlerts').addEventListener('click', () => {
    $('alertList').innerHTML = '';
    alertTotal = 0;
    $('alertCount').textContent = '00';
  });
  window.addEventListener('resize', drawChart);
}

function init() {
  buildScene();
  $('alertList').innerHTML = '';
  addAlert('drone', '04:18:12');
  addAlert('bird', '04:17:48');
  alertTotal = 2;
  $('alertCount').textContent = '02';
  histories.acoustic = Array.from({ length: 60 }, (_, i) => 77 + Math.sin(i * .26) * 4 + Math.sin(i * .91) * 1.5);
  histories.thermal = Array.from({ length: 60 }, (_, i) => 83 + Math.sin(i * .18 + .8) * 3);
  histories.rf = Array.from({ length: 60 }, (_, i) => 88 + Math.sin(i * .22 + 1.4) * 2.1);
  bindControls();
  updateLanguage();
  applyScenario();
  refreshClock();
  window.setInterval(refreshClock, 1000);
  window.setInterval(() => { if (!paused) { replayIdx += 1; updateQualities(); } }, 1000);
  loadReplay();
}

init();


