(() => {
  document.documentElement.classList.add('has-js');
  const panels = [...document.querySelectorAll('[data-panel]')];
  const tabs = [...document.querySelectorAll('[data-space]')];
  function selectSpace(name) {
    panels.forEach(panel => { panel.hidden = panel.dataset.panel !== name; });
    tabs.forEach(tab => tab.setAttribute('aria-pressed',String(tab.dataset.space === name)));
  }
  tabs.forEach(tab => tab.addEventListener('click', () => selectSpace(tab.dataset.space)));
  selectSpace('tasks');
  function updateCount(selector,id) {
    const inputs = [...document.querySelectorAll(selector)];
    document.getElementById(id).textContent = `${inputs.filter(input => input.checked).length} sur ${inputs.length}`;
  }
  document.querySelectorAll('[data-demo-task]').forEach(input => input.addEventListener('change', () => updateCount('[data-demo-task]','task-count')));
  document.querySelectorAll('[data-demo-watch]').forEach(input => input.addEventListener('change', () => {
    input.closest('label').querySelector('.row-meta').textContent = input.checked ? 'Déjà vu' : 'À voir';
    updateCount('[data-demo-watch]','watch-count');
  }));
  const tasks = [
    {title:'Faire une nouvelle version du moodboard',category:'Création'},
    {title:'Réserver un moment pour avancer sur le projet',category:'Personnel'},
    {title:'Ranger les fichiers du dernier montage',category:'Création'}
  ];
  const decisions = [];
  const title = document.getElementById('sort-task-title');
  const category = document.getElementById('sort-category');
  const count = document.getElementById('sort-count');
  const actions = document.querySelector('.sort-actions');
  const end = document.querySelector('.sort-end');
  const undo = document.getElementById('sort-undo');
  function renderSort() {
    const task = tasks[decisions.length];
    title.textContent = task ? task.title : 'Le tri est fait.';
    category.textContent = task ? task.category : 'Un peu de place pour la suite.';
    const marker = category.previousElementSibling;
    marker.hidden = !task;
    marker.className = 'category-marker ' + (task?.category === 'Personnel' ? 'personal' : 'creation');
    count.textContent = `${Math.min(decisions.length+1,tasks.length)} / ${tasks.length}`;
    actions.hidden = !task;
    end.hidden = !!task;
    undo.disabled = !decisions.length;
    title.parentElement.classList.remove('task-change');
    requestAnimationFrame(() => title.parentElement.classList.add('task-change'));
  }
  document.querySelectorAll('[data-decision]').forEach(button => button.addEventListener('click', () => {
    if (decisions.length >= tasks.length) return;
    decisions.push(button.dataset.decision);
    renderSort();
    if (decisions.length === tasks.length) document.getElementById('sort-reset').focus({preventScroll:true});
  }));
  undo.addEventListener('click', () => { decisions.pop(); renderSort(); });
  document.getElementById('sort-reset').addEventListener('click', () => {
    decisions.length = 0;
    renderSort();
    document.querySelector('[data-decision="keep"]').focus({preventScroll:true});
  });
})();
