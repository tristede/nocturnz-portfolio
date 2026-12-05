(() => {
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const views = {
    playback: {src:'media/review-lecture.gif',poster:'media/review-video-reelle.jpg',alt:'Lecture d’une vidéo dans Review : le curseur avance sur la forme d’onde, à côté du panneau de commentaires.',caption:'La vidéo et sa timeline, avec les commentaires juste à côté.',context:'Interface de Review'},
    annotation: {src:'media/review-annotation.webp',alt:'Review : un commentaire sur une plage vidéo, avec un rectangle dessiné autour du titre.',caption:'Le client sélectionne un passage, dessine sur l’image et laisse son commentaire.',context:'Projet de démonstration'},
    comparison: {src:'media/review-comparison.webp',alt:'Review : les versions 2 et 1 du film côte à côte, une timeline commune et les commentaires.',caption:'Les deux versions se lisent ensemble pour vérifier les corrections.',context:'Projet de démonstration'}
  };
  const image = document.querySelector('#product-image');
  const gifToggle = document.querySelector('.preview-motion');
  const motionToggle = document.querySelector('.motion-toggle');
  let currentView = 'playback';
  let gifPaused = false;
  let motionPaused = reducedMotion.matches;
  function renderPreview() {
    const view = views[currentView];
    const paused = gifPaused || motionPaused;
    image.src = view.poster && paused ? view.poster : view.src;
    image.alt = view.alt;
    document.querySelector('#preview-full').href = view.src;
    document.querySelector('#preview-caption').textContent = view.caption;
    document.querySelector('#preview-context').textContent = view.context;
    gifToggle.hidden = !view.poster;
    gifToggle.textContent = paused ? 'Lire le GIF' : 'Pause du GIF';
    gifToggle.setAttribute('aria-pressed',String(paused));
    document.querySelectorAll('[data-view]').forEach(tab => tab.setAttribute('aria-pressed',String(tab.dataset.view === currentView)));
  }
  document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => {
    currentView = button.dataset.view;
    renderPreview();
  }));
  gifToggle.addEventListener('click', () => {
    if (motionPaused) { motionPaused = false; gifPaused = false; renderMotion(); }
    else { gifPaused = !gifPaused; renderPreview(); }
  });
  function renderMotion() {
    document.body.dataset.motion = motionPaused ? 'paused' : 'playing';
    motionToggle.setAttribute('aria-pressed',String(motionPaused));
    const label = motionPaused ? 'Reprendre les animations' : 'Mettre les animations en pause';
    motionToggle.setAttribute('aria-label',label);
    motionToggle.title = label;
    motionToggle.firstElementChild.textContent = motionPaused ? '▷' : 'Ⅱ';
    renderPreview();
  }
  motionToggle.addEventListener('click', () => {motionPaused = !motionPaused; renderMotion();});
  reducedMotion.addEventListener('change', () => {motionPaused = reducedMotion.matches;renderMotion();});
  renderMotion();

  const hero = document.querySelector('.hero');
  const wave = document.querySelector('.wave-bars');
  const playhead = document.querySelector('.wave-playhead');
  const timecode = document.querySelector('.wave-time');
  const fragment = document.createDocumentFragment();
  for (let i=0;i<200;i++) {
    const bar = document.createElement('i');
    const envelope = .3 + .7 * Math.pow(Math.sin(i*.065),2);
    bar.style.height = `${7 + envelope*(12+24*Math.abs(Math.sin(i*1.71)*Math.cos(i*.39)))}px`;
    bar.style.animationDelay = `${-(i%17)*.28}s`;
    fragment.append(bar);
  }
  wave.append(fragment);
  let heroVisible = true;
  const observer = new IntersectionObserver(entries => entries.forEach(entry => {
    entry.target.classList.toggle('is-visible',entry.isIntersecting);
    if (entry.target === hero) heroVisible = entry.isIntersecting;
  }),{threshold:.12});
  [hero,...document.querySelectorAll('.detail-row')].forEach(element => observer.observe(element));
  let elapsed = 0;
  let previous = 0;
  let width = wave.clientWidth;
  new ResizeObserver(() => {width = wave.clientWidth;}).observe(wave);
  function animate(now) {
    const delta = previous ? Math.min(now - previous,64) : 0;
    previous = now;
    if (!motionPaused && !document.hidden && heroVisible) {
      elapsed += delta;
      const seconds = (6 + elapsed/1000) % 18;
      playhead.style.transform = `translateX(${width*(.08+.84*seconds/18)}px)`;
      const frame = Math.floor((seconds % 1)*25);
      timecode.textContent = `00:00:${String(Math.floor(seconds)).padStart(2,'0')}:${String(frame).padStart(2,'0')}`;
      const phase = (elapsed%8000)/8000;
      const envelope = Math.pow(Math.sin(phase*Math.PI),4);
      hero.style.setProperty('--range-start',`${envelope*8}%`);
      hero.style.setProperty('--range-end',`${envelope*15}%`);
    }
    requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);
})();
