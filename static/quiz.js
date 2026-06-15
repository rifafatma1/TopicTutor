(function () {

/* ── DARK MODE ── */
const html = document.documentElement;
const themeBtn = document.getElementById('themeToggle');
const toggleIcon = document.getElementById('toggleIcon');
const saved = localStorage.getItem('theme') || 'light';
html.setAttribute('data-theme', saved);
toggleIcon.textContent = saved === 'dark' ? '☀️' : '🌙';

themeBtn.addEventListener('click', () => {
    const next = html.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
    html.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    toggleIcon.textContent = next === 'dark' ? '☀️' : '🌙';
});

/* ── STATE ── */
let currentIdx = 0;
let isAnimating = false;
const answers = {};
const questionTimes = {};
let qStartTime = Date.now();

for (let i = 0; i < totalQuestions; i++) {
    answers[i] = null;
    questionTimes[i] = 0;
}

/* ── KATEX ── */
function renderMath(el) {
    renderMathInElement(el, {
        delimiters: [
            { left: "$$", right: "$$", display: true },
            { left: "$",  right: "$",  display: false },
            { left: "\\(", right: "\\)", display: false },
            { left: "\\[", right: "\\]", display: true }
        ],
        throwOnError: false
    });
}

/* ── SPIRAL HOLES ── */
function buildHoles() {
    const spine = document.getElementById('spine');
    const card  = document.getElementById('questionCard');
    const count = Math.max(6, Math.floor(card.offsetHeight / 48));
    spine.innerHTML = '';
    for (let i = 0; i < count; i++) {
        const h = document.createElement('div');
        h.className = 'hole';
        spine.appendChild(h);
    }
}

/* ── GLOBAL TIMER ── */
let globalRemaining = timerMinutes * 60;
const globalInterval = setInterval(() => {
    globalRemaining--;
    const m = Math.floor(globalRemaining / 60);
    const s = globalRemaining % 60;
    const el = document.getElementById('globalTimer');
    el.textContent = `⏱ ${m}:${s < 10 ? '0' : ''}${s}`;

    const pct = globalRemaining / (timerMinutes * 60);
    if (globalRemaining <= 60)       el.className = 'global-timer danger';
    else if (pct <= 0.33)            el.className = 'global-timer warn';
    else                             el.className = 'global-timer';

    if (globalRemaining <= 0) { clearInterval(globalInterval); submitQuiz(); }
}, 1000);

/* ── PER-QUESTION TIMER ── */
let qTimerInterval = null;

function startQTimer() {
    qStartTime = Date.now();
    clearInterval(qTimerInterval);
    qTimerInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - qStartTime) / 1000);
        const el = document.getElementById('qTimer');
        el.textContent = `⏰ ${elapsed}s`;
        el.className = 'q-timer' + (elapsed > 30 ? ' slow' : '');
    }, 500);
}

function stopQTimer() {
    clearInterval(qTimerInterval);
    questionTimes[currentIdx] = Math.floor((Date.now() - qStartTime) / 1000);
}

/* ── POPULATE CARD ── */
function populateCard(idx) {
    const q = questionsData[idx];

    document.getElementById('qLabel').textContent    = `Question ${idx + 1} of ${totalQuestions}`;
    document.getElementById('qCategory').textContent = q.category;
    document.getElementById('progressLabel').textContent = `Question ${idx + 1} of ${totalQuestions}`;
    document.getElementById('qTimer').textContent    = '⏰ 0s';
    document.getElementById('qTimer').className      = 'q-timer';

    const qTextEl = document.getElementById('qText');
    qTextEl.innerHTML = q.question;
    renderMath(qTextEl);

    // Dots
    for (let i = 0; i < totalQuestions; i++) {
        const dot = document.getElementById('dot' + i);
        dot.className = 'q-dot';
        if (answers[i] !== null) dot.classList.add('answered');
        if (i === idx)           dot.classList.add('current');
    }

    // Progress
    const answered = Object.values(answers).filter(v => v !== null).length;
    document.getElementById('progressFill').style.width  = `${(answered / totalQuestions) * 100}%`;
    document.getElementById('answeredLabel').textContent = `${answered} answered`;

    // Options
    const wrap = document.getElementById('optionsWrap');
    wrap.innerHTML = '';
    Object.keys(q.options).forEach(key => {
        const div = document.createElement('div');
        div.className = 'option' + (answers[idx] === key ? ' selected' : '');
        div.id = `opt_${idx}_${key}`;
        div.onclick = () => selectOption(idx, key);
        div.innerHTML = `<div class="opt-key">${key}</div><div class="opt-text">${q.options[key]}</div>`;
        renderMath(div);
        wrap.appendChild(div);
    });

    document.getElementById('nextBtn').innerHTML =
        idx === totalQuestions - 1 ? '✅ Submit' : 'Next →';

    startQTimer();
    setTimeout(buildHoles, 60);
}

/* ── PAGE TURN ── */
function goToQuestion(newIdx) {
    if (isAnimating) return;
    isAnimating = true;
    const card = document.getElementById('questionCard');
    card.classList.add('turning-out');
    setTimeout(() => {
        card.classList.remove('turning-out');
        populateCard(newIdx);
        card.classList.add('turning-in');
        setTimeout(() => {
            card.classList.remove('turning-in');
            isAnimating = false;
        }, 420);
    }, 360);
}

/* ── SELECT OPTION ── */
function selectOption(qIdx, key) {
    answers[qIdx] = key;
    const q = questionsData[qIdx];
    Object.keys(q.options).forEach(k => {
        const el = document.getElementById(`opt_${qIdx}_${k}`);
        if (el) el.className = 'option';
    });
    const sel = document.getElementById(`opt_${qIdx}_${key}`);
    if (sel) sel.className = 'option selected';
    document.getElementById('dot' + qIdx).classList.add('answered');
    const answered = Object.values(answers).filter(v => v !== null).length;
    document.getElementById('progressFill').style.width  = `${(answered / totalQuestions) * 100}%`;
    document.getElementById('answeredLabel').textContent = `${answered} answered`;
}

/* ── NEXT / SKIP ── */
window.nextQuestion = function () {
    stopQTimer();
    if (currentIdx === totalQuestions - 1) { submitQuiz(); return; }
    currentIdx++;
    goToQuestion(currentIdx);
};

window.skipQuestion = function () {
    stopQTimer();
    if (currentIdx < totalQuestions - 1) {
        currentIdx++;
        goToQuestion(currentIdx);
    }
};

/* ── SUBMIT ── */
function submitQuiz() {
    clearInterval(globalInterval);
    clearInterval(qTimerInterval);
    if (questionTimes[currentIdx] === 0)
        questionTimes[currentIdx] = Math.floor((Date.now() - qStartTime) / 1000);

    const container = document.getElementById('hiddenInputs');
    container.innerHTML = '';
    for (let i = 0; i < totalQuestions; i++) {
        const a = document.createElement('input');
        a.type = 'hidden'; a.name = `q${i}`; a.value = answers[i] || '';
        container.appendChild(a);
        const t = document.createElement('input');
        t.type = 'hidden'; t.name = `time_q${i}`; t.value = questionTimes[i] || 0;
        container.appendChild(t);
    }
    document.getElementById('quizForm').submit();
}

/* ── INIT ── */
populateCard(0);

})();