"""MediaMind - Animation System.

Cinematic entrance animations, splash loader, particle canvas,
animated counters, glowing effects, and smooth transitions.
"""

from __future__ import annotations
import streamlit as st


ANIMATION_CSS = """
<style>
/* ═══════════════════════════════════════════════════════
   IMPORT FONTS
═══════════════════════════════════════════════════════ */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ═══════════════════════════════════════════════════════
   KEYFRAME ANIMATIONS
═══════════════════════════════════════════════════════ */

/* Splash loader pulse ring */
@keyframes mm-splash-pulse {
  0%   { transform: scale(0.6); opacity: 1; }
  100% { transform: scale(2.2); opacity: 0; }
}

/* Logo rotate-in */
@keyframes mm-logo-spin {
  0%   { transform: rotate(-180deg) scale(0); opacity: 0; }
  60%  { transform: rotate(10deg) scale(1.1); opacity: 1; }
  100% { transform: rotate(0deg) scale(1); opacity: 1; }
}

/* Fade up — the core entrance motion */
@keyframes mm-fade-up {
  0%   { opacity: 0; transform: translateY(28px); }
  100% { opacity: 1; transform: translateY(0); }
}

/* Fade in simple */
@keyframes mm-fade-in {
  0%   { opacity: 0; }
  100% { opacity: 1; }
}

/* Slide in from left */
@keyframes mm-slide-left {
  0%   { opacity: 0; transform: translateX(-40px); }
  100% { opacity: 1; transform: translateX(0); }
}

/* Slide in from right */
@keyframes mm-slide-right {
  0%   { opacity: 0; transform: translateX(40px); }
  100% { opacity: 1; transform: translateX(0); }
}

/* Scale pop */
@keyframes mm-pop {
  0%   { opacity: 0; transform: scale(0.8); }
  70%  { transform: scale(1.04); }
  100% { opacity: 1; transform: scale(1); }
}

/* Neon lime glow pulse */
@keyframes mm-glow-pulse {
  0%, 100% {
    box-shadow:
      0 0 6px rgba(206,222,98,0.3),
      0 0 20px rgba(206,222,98,0.12),
      0 0 40px rgba(206,222,98,0.06);
  }
  50% {
    box-shadow:
      0 0 12px rgba(206,222,98,0.55),
      0 0 36px rgba(206,222,98,0.25),
      0 0 72px rgba(206,222,98,0.12);
  }
}

/* Text shimmer */
@keyframes mm-shimmer {
  0%   { background-position: -200% center; }
  100% { background-position: 200% center; }
}

/* Border scan */
@keyframes mm-border-scan {
  0%   { border-color: #2D2D2D; }
  50%  { border-color: rgba(206,222,98,0.5); }
  100% { border-color: #2D2D2D; }
}

/* Floating */
@keyframes mm-float {
  0%, 100% { transform: translateY(0px); }
  50%       { transform: translateY(-6px); }
}

/* Dot blink */
@keyframes mm-blink {
  0%, 100% { opacity: 1; }
  50%       { opacity: 0.2; }
}

/* Progress bar fill */
@keyframes mm-bar-fill {
  0%   { width: 0%; }
  100% { width: 100%; }
}

/* Splash fade out */
@keyframes mm-splash-out {
  0%   { opacity: 1; transform: scale(1); }
  100% { opacity: 0; transform: scale(1.04); pointer-events: none; }
}

/* Number count-up flicker */
@keyframes mm-count-flicker {
  0%   { opacity: 0.4; }
  50%  { opacity: 1; }
  100% { opacity: 1; }
}

/* Staggered card wave */
@keyframes mm-card-wave {
  0%   { opacity: 0; transform: translateY(20px) scale(0.97); }
  100% { opacity: 1; transform: translateY(0) scale(1); }
}

/* Particle drift */
@keyframes mm-particle-drift {
  0%   { transform: translateY(0) translateX(0) scale(1); opacity: 0.6; }
  33%  { transform: translateY(-20px) translateX(10px) scale(1.1); opacity: 1; }
  66%  { transform: translateY(-10px) translateX(-8px) scale(0.9); opacity: 0.7; }
  100% { transform: translateY(0) translateX(0) scale(1); opacity: 0.6; }
}

/* Cinematic scan line */
@keyframes mm-scanline {
  0%   { top: -5%; }
  100% { top: 105%; }
}

/* Badge appear */
@keyframes mm-badge-pop {
  0%   { opacity: 0; transform: scale(0) rotate(-15deg); }
  70%  { transform: scale(1.15) rotate(3deg); }
  100% { opacity: 1; transform: scale(1) rotate(0deg); }
}

/* ═══════════════════════════════════════════════════════
   SPLASH LOADER
═══════════════════════════════════════════════════════ */

#mm-splash {
  position: fixed;
  inset: 0;
  background: #040404;
  z-index: 99999;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  animation: mm-splash-out 0.6s ease-in-out 2.8s forwards;
  pointer-events: auto;
}

.mm-splash-logo {
  width: 72px;
  height: 72px;
  background: linear-gradient(135deg, #CEDE62 0%, #8A852B 100%);
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.2rem;
  font-weight: 900;
  color: #040404;
  margin-bottom: 1.5rem;
  animation: mm-logo-spin 0.9s cubic-bezier(0.34,1.56,0.64,1) 0.2s both;
  box-shadow:
    0 0 30px rgba(206,222,98,0.4),
    0 0 80px rgba(206,222,98,0.15);
}

.mm-splash-ring {
  position: absolute;
  width: 72px;
  height: 72px;
  border-radius: 18px;
  border: 2px solid rgba(206,222,98,0.6);
  animation: mm-splash-pulse 1.6s ease-out 0.9s infinite;
}

.mm-splash-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 2rem;
  font-weight: 700;
  color: #F4F4F4;
  letter-spacing: -0.03em;
  animation: mm-fade-up 0.7s ease 0.6s both;
}

.mm-splash-title span {
  background: linear-gradient(90deg, #CEDE62, #F4F4F4, #CEDE62);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: mm-shimmer 2.5s linear 1.2s infinite;
}

.mm-splash-subtitle {
  font-size: 0.82rem;
  color: #5C5C5B;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  margin-top: 0.4rem;
  animation: mm-fade-up 0.7s ease 0.9s both;
}

.mm-splash-bar-wrap {
  width: 220px;
  height: 2px;
  background: #171717;
  border-radius: 2px;
  margin-top: 2.5rem;
  overflow: hidden;
  animation: mm-fade-in 0.4s ease 1s both;
}

.mm-splash-bar {
  height: 100%;
  background: linear-gradient(90deg, #8A852B, #CEDE62, #8A852B);
  background-size: 200% 100%;
  animation:
    mm-bar-fill 1.6s cubic-bezier(0.4,0,0.2,1) 1s both,
    mm-shimmer 1.5s linear 1s infinite;
  border-radius: 2px;
}

.mm-splash-status {
  font-size: 0.72rem;
  color: #3D3D3D;
  margin-top: 0.75rem;
  letter-spacing: 0.06em;
  animation: mm-fade-in 0.4s ease 1.2s both;
}

/* ═══════════════════════════════════════════════════════
   PARTICLE CANVAS BACKGROUND
═══════════════════════════════════════════════════════ */

#mm-particles {
  position: fixed;
  top: 0; left: 0;
  width: 100%; height: 100%;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}

.mm-particle {
  position: absolute;
  border-radius: 50%;
  background: rgba(206,222,98,0.08);
}

/* ═══════════════════════════════════════════════════════
   CINEMATIC SCAN LINE
═══════════════════════════════════════════════════════ */

.mm-scanline {
  position: fixed;
  left: 0;
  width: 100%;
  height: 2px;
  background: linear-gradient(90deg,
    transparent 0%,
    rgba(206,222,98,0.03) 20%,
    rgba(206,222,98,0.08) 50%,
    rgba(206,222,98,0.03) 80%,
    transparent 100%
  );
  animation: mm-scanline 8s linear infinite;
  pointer-events: none;
  z-index: 1;
}

/* ═══════════════════════════════════════════════════════
   PAGE ENTRANCE — applied to main content wrapper
═══════════════════════════════════════════════════════ */

.mm-page-enter {
  animation: mm-fade-up 0.55s cubic-bezier(0.22,1,0.36,1) both;
}

/* ═══════════════════════════════════════════════════════
   ANIMATED CARDS
═══════════════════════════════════════════════════════ */

.mm-card {
  transition:
    border-color 0.25s ease,
    transform 0.25s cubic-bezier(0.34,1.56,0.64,1),
    box-shadow 0.25s ease !important;
}

.mm-card:hover {
  transform: translateY(-3px) scale(1.005) !important;
  border-color: rgba(206,222,98,0.35) !important;
  box-shadow:
    0 8px 32px rgba(0,0,0,0.4),
    0 0 0 1px rgba(206,222,98,0.08) !important;
}

/* KPI card special entrance */
.mm-kpi-animate {
  animation: mm-card-wave 0.6s cubic-bezier(0.22,1,0.36,1) both;
}
.mm-kpi-animate:nth-child(1) { animation-delay: 0.05s; }
.mm-kpi-animate:nth-child(2) { animation-delay: 0.12s; }
.mm-kpi-animate:nth-child(3) { animation-delay: 0.19s; }
.mm-kpi-animate:nth-child(4) { animation-delay: 0.26s; }

/* ═══════════════════════════════════════════════════════
   ANIMATED STAT VALUES (Counting Numbers)
═══════════════════════════════════════════════════════ */

.mm-stat-value,
.mm-stat-value-lime {
  animation: mm-count-flicker 0.8s ease both;
}

/* ═══════════════════════════════════════════════════════
   GLOWING ACCENT ELEMENTS
═══════════════════════════════════════════════════════ */

.mm-badge-lime {
  animation: mm-badge-pop 0.5s cubic-bezier(0.34,1.56,0.64,1) both;
  transition: all 0.2s ease;
}
.mm-badge-lime:hover {
  background-color: rgba(206,222,98,0.2) !important;
  box-shadow: 0 0 10px rgba(206,222,98,0.3);
}

/* Live dot glow */
.mm-live-dot {
  display: inline-block;
  width: 7px;
  height: 7px;
  background: #CEDE62;
  border-radius: 50%;
  box-shadow: 0 0 6px #CEDE62, 0 0 12px rgba(206,222,98,0.5);
  animation: mm-blink 1.8s ease-in-out infinite;
  margin-right: 5px;
  vertical-align: middle;
}

/* ═══════════════════════════════════════════════════════
   BRAND LOGO GLOW
═══════════════════════════════════════════════════════ */

.mm-brand-logo {
  animation: mm-glow-pulse 3s ease-in-out infinite !important;
  transition: transform 0.3s cubic-bezier(0.34,1.56,0.64,1) !important;
}
.mm-brand-logo:hover {
  transform: scale(1.12) rotate(5deg) !important;
}

/* ═══════════════════════════════════════════════════════
   SIDEBAR NAV ITEMS — smooth hover
═══════════════════════════════════════════════════════ */

section[data-testid="stSidebar"] .stRadio > div > label {
  transition: all 0.2s ease !important;
  border-radius: 6px !important;
  padding: 0.3rem 0.5rem !important;
}
section[data-testid="stSidebar"] .stRadio > div > label:hover {
  background: rgba(206,222,98,0.06) !important;
  color: #CEDE62 !important;
}
section[data-testid="stSidebar"] .stRadio > div > label[data-baseweb="radio"] input:checked + div {
  color: #CEDE62 !important;
}

/* ═══════════════════════════════════════════════════════
   HEADER — shimmer title
═══════════════════════════════════════════════════════ */

.mm-header-title {
  animation: mm-slide-left 0.6s cubic-bezier(0.22,1,0.36,1) both !important;
}

.mm-header-shimmer {
  background: linear-gradient(90deg, #F4F4F4 0%, #CEDE62 40%, #F4F4F4 60%, #CEDE62 100%);
  background-size: 300% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: mm-shimmer 4s linear infinite;
}

/* ═══════════════════════════════════════════════════════
   MOVIE + PERSON CARDS — enhanced hover
═══════════════════════════════════════════════════════ */

.mm-movie-box {
  transition:
    border-color 0.25s ease,
    transform 0.3s cubic-bezier(0.34,1.56,0.64,1),
    box-shadow 0.25s ease !important;
}
.mm-movie-box:hover {
  transform: translateY(-5px) scale(1.01) !important;
  border-color: #CEDE62 !important;
  box-shadow:
    0 12px 40px rgba(0,0,0,0.5),
    0 0 0 1px rgba(206,222,98,0.15),
    0 0 24px rgba(206,222,98,0.08) !important;
}
.mm-movie-rating {
  transition: all 0.2s ease;
}
.mm-movie-box:hover .mm-movie-rating {
  text-shadow: 0 0 12px rgba(206,222,98,0.6);
}

/* ═══════════════════════════════════════════════════════
   INPUT FOCUS GLOW
═══════════════════════════════════════════════════════ */

.stTextInput > div > div > input {
  transition: all 0.25s ease !important;
}
.stTextInput > div > div > input:focus {
  box-shadow:
    0 0 0 2px rgba(206,222,98,0.25),
    0 0 16px rgba(206,222,98,0.1) !important;
}

/* ═══════════════════════════════════════════════════════
   BUTTON ANIMATIONS
═══════════════════════════════════════════════════════ */

.stButton > button {
  transition: all 0.2s cubic-bezier(0.34,1.56,0.64,1) !important;
  position: relative;
  overflow: hidden;
}
.stButton > button:hover {
  transform: translateY(-2px) scale(1.02) !important;
  box-shadow: 0 4px 20px rgba(206,222,98,0.2) !important;
}
.stButton > button:active {
  transform: scale(0.97) !important;
}
.stButton > button[kind="primary"] {
  box-shadow: 0 0 16px rgba(206,222,98,0.3) !important;
}
.stButton > button[kind="primary"]:hover {
  box-shadow: 0 4px 28px rgba(206,222,98,0.45) !important;
}

/* ═══════════════════════════════════════════════════════
   SECTION ENTRY — staggered fade-up for content blocks
═══════════════════════════════════════════════════════ */

.mm-section-animate {
  animation: mm-fade-up 0.5s ease both;
}

/* Stagger helpers */
.mm-delay-1 { animation-delay: 0.08s; }
.mm-delay-2 { animation-delay: 0.16s; }
.mm-delay-3 { animation-delay: 0.24s; }
.mm-delay-4 { animation-delay: 0.32s; }
.mm-delay-5 { animation-delay: 0.40s; }

/* ═══════════════════════════════════════════════════════
   PLOTLY CHARTS — fade-in container
═══════════════════════════════════════════════════════ */

[data-testid="stPlotlyChart"] {
  animation: mm-fade-up 0.7s ease 0.15s both;
}

/* ═══════════════════════════════════════════════════════
   SCROLLBAR STYLING
═══════════════════════════════════════════════════════ */

::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #0A0A0A; }
::-webkit-scrollbar-thumb {
  background: #2D2D2D;
  border-radius: 3px;
  transition: background 0.2s ease;
}
::-webkit-scrollbar-thumb:hover { background: #CEDE62; }

/* ═══════════════════════════════════════════════════════
   SELECTION COLOR
═══════════════════════════════════════════════════════ */

::selection {
  background: rgba(206,222,98,0.25);
  color: #F4F4F4;
}

/* ═══════════════════════════════════════════════════════
   GRADIENT ACCENT LINE (top of page)
═══════════════════════════════════════════════════════ */

.mm-accent-line {
  height: 2px;
  background: linear-gradient(90deg,
    transparent 0%,
    #8A852B 20%,
    #CEDE62 50%,
    #8A852B 80%,
    transparent 100%
  );
  animation: mm-shimmer 3s linear infinite;
  background-size: 200% auto;
  margin-bottom: 1.5rem;
  border-radius: 2px;
}

/* ═══════════════════════════════════════════════════════
   GLASS MORPHISM VARIANT CARD
═══════════════════════════════════════════════════════ */

.mm-glass-card {
  background: rgba(32,32,32,0.6);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(206,222,98,0.08);
  border-radius: 10px;
  padding: 1.25rem;
  margin-bottom: 1rem;
  transition: all 0.3s ease;
}
.mm-glass-card:hover {
  background: rgba(32,32,32,0.8);
  border-color: rgba(206,222,98,0.2);
  box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}

/* ═══════════════════════════════════════════════════════
   METRIC HIGHLIGHT RING
═══════════════════════════════════════════════════════ */

.mm-metric-ring {
  display: inline-block;
  padding: 0.1rem 0.6rem;
  border-radius: 20px;
  border: 1px solid rgba(206,222,98,0.3);
  background: rgba(206,222,98,0.06);
  animation: mm-glow-pulse 3s ease-in-out infinite;
}

/* ═══════════════════════════════════════════════════════
   SECTION DIVIDER
═══════════════════════════════════════════════════════ */

.mm-divider {
  height: 1px;
  background: linear-gradient(90deg,
    transparent, #2D2D2D 20%, #3D3D3D 50%, #2D2D2D 80%, transparent
  );
  margin: 1rem 0;
  animation: mm-fade-in 0.5s ease both;
}

/* ═══════════════════════════════════════════════════════
   NOTIFICATION / TOAST STYLE
═══════════════════════════════════════════════════════ */

.mm-toast {
  position: fixed;
  bottom: 1.5rem;
  right: 1.5rem;
  background: #202020;
  border: 1px solid rgba(206,222,98,0.3);
  border-radius: 8px;
  padding: 0.75rem 1.1rem;
  font-size: 0.82rem;
  color: #F4F4F4;
  z-index: 9999;
  animation: mm-slide-right 0.4s ease both, mm-fade-in 0.4s ease both;
  box-shadow: 0 4px 20px rgba(0,0,0,0.5);
}

/* ═══════════════════════════════════════════════════════
   PROGRESS BARS (Streamlit native)
═══════════════════════════════════════════════════════ */

[data-testid="stProgress"] > div > div {
  background: linear-gradient(90deg, #8A852B, #CEDE62) !important;
  transition: width 0.6s ease !important;
}

/* ═══════════════════════════════════════════════════════
   COLUMN LAYOUT ANIMATE
═══════════════════════════════════════════════════════ */

[data-testid="column"] {
  animation: mm-fade-up 0.5s ease both;
}
[data-testid="column"]:nth-child(1) { animation-delay: 0.04s; }
[data-testid="column"]:nth-child(2) { animation-delay: 0.10s; }
[data-testid="column"]:nth-child(3) { animation-delay: 0.16s; }
[data-testid="column"]:nth-child(4) { animation-delay: 0.22s; }

</style>
"""

SPLASH_HTML = """
<div id="mm-splash">
  <div style="position:relative; display:flex; flex-direction:column; align-items:center;">
    <div class="mm-splash-ring"></div>
    <div class="mm-splash-logo">M</div>
    <div class="mm-splash-title"><span>MediaMind</span></div>
    <div class="mm-splash-subtitle">Film Intelligence Platform</div>
    <div class="mm-splash-bar-wrap">
      <div class="mm-splash-bar"></div>
    </div>
    <div class="mm-splash-status">Initializing Apache Spark • Loading 760,332 films...</div>
  </div>
</div>
"""

PARTICLES_JS = """
<script>
(function() {
  // Only run once per session
  if (window._mmParticlesInit) return;
  window._mmParticlesInit = true;

  var canvas = document.createElement('canvas');
  canvas.id = 'mm-particle-canvas';
  canvas.style.cssText = [
    'position:fixed',
    'top:0',
    'left:0',
    'width:100%',
    'height:100%',
    'pointer-events:none',
    'z-index:0',
    'opacity:0.45'
  ].join(';');
  document.body.appendChild(canvas);

  var ctx = canvas.getContext('2d');
  var W = canvas.width  = window.innerWidth;
  var H = canvas.height = window.innerHeight;

  window.addEventListener('resize', function() {
    W = canvas.width  = window.innerWidth;
    H = canvas.height = window.innerHeight;
  });

  var NUM = 55;
  var particles = [];

  for (var i = 0; i < NUM; i++) {
    particles.push({
      x: Math.random() * W,
      y: Math.random() * H,
      r: Math.random() * 1.8 + 0.4,
      vx: (Math.random() - 0.5) * 0.35,
      vy: (Math.random() - 0.5) * 0.35,
      alpha: Math.random() * 0.5 + 0.1,
      pulse: Math.random() * Math.PI * 2
    });
  }

  var LIME   = [206, 222, 98];
  var WHITE  = [244, 244, 244];
  var OLIVE  = [138, 133, 43];

  function pick(colors) {
    return colors[Math.floor(Math.random() * colors.length)];
  }

  var palette = [LIME, WHITE, OLIVE];
  for (var j = 0; j < NUM; j++) {
    particles[j].color = palette[j % 3];
  }

  var frame = 0;
  function draw() {
    ctx.clearRect(0, 0, W, H);
    frame++;

    for (var k = 0; k < NUM; k++) {
      var p = particles[k];
      p.pulse += 0.012;
      var alpha = p.alpha * (0.6 + 0.4 * Math.sin(p.pulse));

      // Draw particle
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(' + p.color[0] + ',' + p.color[1] + ',' + p.color[2] + ',' + alpha + ')';
      ctx.fill();

      // Connect nearby particles
      for (var m = k + 1; m < NUM; m++) {
        var q = particles[m];
        var dx = p.x - q.x;
        var dy = p.y - q.y;
        var dist = Math.sqrt(dx*dx + dy*dy);
        if (dist < 110) {
          var lineAlpha = (1 - dist / 110) * 0.08;
          ctx.beginPath();
          ctx.strokeStyle = 'rgba(206,222,98,' + lineAlpha + ')';
          ctx.lineWidth = 0.5;
          ctx.moveTo(p.x, p.y);
          ctx.lineTo(q.x, q.y);
          ctx.stroke();
        }
      }

      // Move
      p.x += p.vx;
      p.y += p.vy;

      // Wrap around edges
      if (p.x < -5)  p.x = W + 5;
      if (p.x > W+5) p.x = -5;
      if (p.y < -5)  p.y = H + 5;
      if (p.y > H+5) p.y = -5;
    }

    requestAnimationFrame(draw);
  }
  draw();
})();
</script>
"""

COUNTER_JS = """
<script>
(function() {
  if (window._mmCounterInit) return;
  window._mmCounterInit = true;

  function animateCounter(el, target, duration) {
    var start = 0;
    var startTime = null;
    var isFloat = target % 1 !== 0;
    var decimals = isFloat ? (String(target).split('.')[1] || '').length : 0;

    function step(ts) {
      if (!startTime) startTime = ts;
      var progress = Math.min((ts - startTime) / duration, 1);
      // Ease out cubic
      var eased = 1 - Math.pow(1 - progress, 3);
      var current = eased * target;
      if (decimals > 0) {
        el.textContent = current.toFixed(decimals);
      } else {
        el.textContent = Math.floor(current).toLocaleString();
      }
      if (progress < 1) requestAnimationFrame(step);
      else el.textContent = isFloat ? target.toFixed(decimals) : target.toLocaleString();
    }
    requestAnimationFrame(step);
  }

  // Observe stat values and animate on visibility
  var observer = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        var el = entry.target;
        var raw = el.dataset.mmTarget;
        if (!raw) return;
        var target = parseFloat(raw.replace(/,/g, ''));
        if (!isNaN(target)) animateCounter(el, target, 1200);
        observer.unobserve(el);
      }
    });
  }, { threshold: 0.2 });

  function attachObservers() {
    document.querySelectorAll('.mm-stat-value, .mm-stat-value-lime').forEach(function(el) {
      var text = el.textContent.trim().replace(/,/g, '');
      var num = parseFloat(text);
      if (!isNaN(num) && !el.dataset.mmTarget) {
        el.dataset.mmTarget = text;
        observer.observe(el);
      }
    });
  }

  // Run after DOM settles
  setTimeout(attachObservers, 800);
  setTimeout(attachObservers, 2000);
})();
</script>
"""

SCANLINE_HTML = """<div class="mm-scanline"></div>"""

ACCENT_LINE_HTML = """<div class="mm-accent-line"></div>"""

# ── Page Transition CSS ───────────────────────────────────────────────────────

PAGE_TRANSITION_CSS = """
<style>
/* ═══════════════════════════════════════════════════════
   PAGE TRANSITION KEYFRAMES
═══════════════════════════════════════════════════════ */

/* EXIT — content slides out before new page */
@keyframes mm-exit-left {
  0%   { opacity: 1; transform: translateX(0) scale(1); }
  100% { opacity: 0; transform: translateX(-48px) scale(0.97); }
}
@keyframes mm-exit-right {
  0%   { opacity: 1; transform: translateX(0) scale(1); }
  100% { opacity: 0; transform: translateX(48px) scale(0.97); }
}
@keyframes mm-exit-up {
  0%   { opacity: 1; transform: translateY(0) scale(1); }
  100% { opacity: 0; transform: translateY(-32px) scale(0.97); }
}
@keyframes mm-exit-fade {
  0%   { opacity: 1; }
  100% { opacity: 0; }
}

/* ENTER — new page slides in */
@keyframes mm-enter-left {
  0%   { opacity: 0; transform: translateX(60px) scale(0.97); }
  100% { opacity: 1; transform: translateX(0) scale(1); }
}
@keyframes mm-enter-right {
  0%   { opacity: 0; transform: translateX(-60px) scale(0.97); }
  100% { opacity: 1; transform: translateX(0) scale(1); }
}
@keyframes mm-enter-up {
  0%   { opacity: 0; transform: translateY(40px) scale(0.97); }
  100% { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes mm-enter-down {
  0%   { opacity: 0; transform: translateY(-40px) scale(0.97); }
  100% { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes mm-enter-zoom {
  0%   { opacity: 0; transform: scale(0.93); filter: blur(4px); }
  100% { opacity: 1; transform: scale(1);    filter: blur(0px); }
}
@keyframes mm-enter-flip {
  0%   { opacity: 0; transform: perspective(800px) rotateY(-12deg) scale(0.95); }
  100% { opacity: 1; transform: perspective(800px) rotateY(0deg)   scale(1); }
}

/* Transition classes applied to the main content wrapper */
.mm-transition-enter-left  { animation: mm-enter-left  0.42s cubic-bezier(0.22,1,0.36,1) both; }
.mm-transition-enter-right { animation: mm-enter-right 0.42s cubic-bezier(0.22,1,0.36,1) both; }
.mm-transition-enter-up    { animation: mm-enter-up    0.42s cubic-bezier(0.22,1,0.36,1) both; }
.mm-transition-enter-down  { animation: mm-enter-down  0.42s cubic-bezier(0.22,1,0.36,1) both; }
.mm-transition-enter-zoom  { animation: mm-enter-zoom  0.45s cubic-bezier(0.22,1,0.36,1) both; }
.mm-transition-enter-flip  { animation: mm-enter-flip  0.45s cubic-bezier(0.22,1,0.36,1) both; }

/* Page name indicator that slides in with the page */
.mm-page-banner {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.1rem;
  animation: mm-enter-down 0.4s cubic-bezier(0.22,1,0.36,1) both;
}
.mm-page-crumb {
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #3D3D3D;
}
.mm-page-crumb-sep {
  color: rgba(206,222,98,0.4);
  font-size: 0.65rem;
}
.mm-page-crumb-active {
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: rgba(206,222,98,0.7);
}

/* Loading shimmer bar shown during transition */
.mm-transition-bar {
  position: fixed;
  top: 0;
  left: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent 0%, #8A852B 20%, #CEDE62 50%, #8A852B 80%, transparent 100%);
  background-size: 300% 100%;
  z-index: 99998;
  border-radius: 0 2px 2px 0;
  animation: mm-transition-bar-anim 0.55s ease-out forwards;
}
@keyframes mm-transition-bar-anim {
  0%   { width: 0%;   opacity: 1; background-position: 100% 0; }
  70%  { width: 90%;  opacity: 1; background-position:   0% 0; }
  85%  { width: 100%; opacity: 1; }
  100% { width: 100%; opacity: 0; }
}
</style>
"""

# ── Page Transition JS ────────────────────────────────────────────────────────

PAGE_TRANSITION_JS = """
<script>
(function() {
  if (window._mmTransitionInit) return;
  window._mmTransitionInit = true;

  // Map each page name to its enter animation class
  var PAGE_TRANSITIONS = {
    'Overview':             'mm-transition-enter-zoom',
    'Explore Movies':       'mm-transition-enter-left',
    'People & Cast':        'mm-transition-enter-left',
    'Actors & Actresses':   'mm-transition-enter-left',
    'Directors & Writers':  'mm-transition-enter-left',
    'Film Analytics':       'mm-transition-enter-flip',
    'Success Predictor':    'mm-transition-enter-up',
    'Model Performance':    'mm-transition-enter-up',
    'About MediaMind':      'mm-transition-enter-right',
  };

  // Page order (for direction detection)
  var PAGE_ORDER = [
    'Overview',
    'Explore Movies',
    'People & Cast',
    'Actors & Actresses',
    'Directors & Writers',
    'Film Analytics',
    'Success Predictor',
    'Model Performance',
    'About MediaMind'
  ];

  var currentPage = null;

  function getMainBlock() {
    // Streamlit main content area
    return (
      document.querySelector('[data-testid="stMain"]') ||
      document.querySelector('.main') ||
      document.querySelector('[data-testid="block-container"]')
    );
  }

  function getSelectedPage() {
    // Read from the active sidebar radio label
    var checked = document.querySelector(
      'section[data-testid="stSidebar"] input[type="radio"]:checked'
    );
    if (!checked) return null;
    var label = checked.closest('label') || checked.parentElement;
    var span = label && label.querySelector('p');
    return span ? span.textContent.trim() : null;
  }

  function showTransitionBar() {
    var old = document.getElementById('mm-trans-bar');
    if (old) old.remove();
    var bar = document.createElement('div');
    bar.id = 'mm-trans-bar';
    bar.className = 'mm-transition-bar';
    document.body.appendChild(bar);
    setTimeout(function() { if (bar.parentNode) bar.remove(); }, 700);
  }

  function applyTransition(page) {
    var main = getMainBlock();
    if (!main) return;

    var anim = PAGE_TRANSITIONS[page] || 'mm-transition-enter-up';

    // Remove any previous transition classes
    Object.values(PAGE_TRANSITIONS).forEach(function(cls) {
      main.classList.remove(cls);
    });
    main.classList.remove('mm-transition-enter-zoom', 'mm-transition-enter-flip');

    // Force reflow so removing + re-adding triggers animation
    void main.offsetWidth;
    main.classList.add(anim);

    // Clean up after animation finishes
    setTimeout(function() {
      main.classList.remove(anim);
    }, 600);
  }

  function onPageChange(newPage) {
    if (!newPage || newPage === currentPage) return;
    currentPage = newPage;
    showTransitionBar();
    // Small delay to let Streamlit swap the DOM
    setTimeout(function() { applyTransition(newPage); }, 60);
  }

  // Watch the sidebar radio buttons for changes
  function watchSidebar() {
    var sidebar = document.querySelector('section[data-testid="stSidebar"]');
    if (!sidebar) { setTimeout(watchSidebar, 300); return; }

    // Attach change listeners to all radio inputs
    function attachListeners() {
      sidebar.querySelectorAll('input[type="radio"]').forEach(function(input) {
        if (input._mmAttached) return;
        input._mmAttached = true;
        input.addEventListener('change', function() {
          var page = getSelectedPage();
          if (page) onPageChange(page);
        });
      });
    }

    attachListeners();

    // Also observe sidebar DOM in case Streamlit re-renders it
    var sideObs = new MutationObserver(attachListeners);
    sideObs.observe(sidebar, { childList: true, subtree: true });

    // Detect initial page
    var initial = getSelectedPage();
    if (initial) currentPage = initial;
  }

  // Watch the main content block for Streamlit re-renders caused by navigation
  function watchMain() {
    var appRoot = document.getElementById('root') || document.body;
    var mainObs = new MutationObserver(function(mutations) {
      var page = getSelectedPage();
      if (page && page !== currentPage) onPageChange(page);
    });
    mainObs.observe(appRoot, { childList: true, subtree: false });
  }

  // Also intercept clicks on sidebar nav items for instant feedback
  function watchSidebarClicks() {
    document.addEventListener('click', function(e) {
      var label = e.target.closest(
        'section[data-testid="stSidebar"] label'
      );
      if (!label) return;
      var span = label.querySelector('p');
      var page = span ? span.textContent.trim() : null;
      if (page && page !== currentPage) {
        showTransitionBar();
      }
    }, true);
  }

  // Kick off after DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function() {
      setTimeout(watchSidebar, 400);
      setTimeout(watchSidebarClicks, 400);
      setTimeout(watchMain, 600);
    });
  } else {
    setTimeout(watchSidebar, 400);
    setTimeout(watchSidebarClicks, 400);
    setTimeout(watchMain, 600);
  }
})();
</script>
"""


def inject_animations() -> None:
    """Inject all animation CSS and JavaScript into the Streamlit app."""
    # Base CSS
    st.markdown(ANIMATION_CSS, unsafe_allow_html=True)
    # Page transition CSS + JS
    st.markdown(PAGE_TRANSITION_CSS, unsafe_allow_html=True)
    st.markdown(PAGE_TRANSITION_JS, unsafe_allow_html=True)
    # Splash loader
    st.markdown(SPLASH_HTML, unsafe_allow_html=True)
    # Scan line decoration
    st.markdown(SCANLINE_HTML, unsafe_allow_html=True)
    # Particle canvas
    st.markdown(PARTICLES_JS, unsafe_allow_html=True)
    # Counter animation
    st.markdown(COUNTER_JS, unsafe_allow_html=True)


def render_accent_line() -> None:
    """Render an animated gradient accent line."""
    st.markdown(ACCENT_LINE_HTML, unsafe_allow_html=True)


def render_page_transition(page_display_title: str) -> None:
    """Inject a server-side CSS transition wrapper for the current page.

    Call this at the top of each page render function (via render_header).
    Uses the sidebar nav name from session_state to pick the correct animation,
    and uses page_display_title for the breadcrumb.
    """
    import streamlit as st

    # Get the nav name (set in app.py) — falls back to display title
    nav_name = st.session_state.get("_mm_nav_page", page_display_title)
    prev = st.session_state.get("_mm_prev_page", None)

    # Update prev page tracker
    if prev != nav_name:
        st.session_state["_mm_prev_page"] = nav_name

    # Map sidebar nav names → entrance animation classes
    TRANSITION_MAP = {
        "Overview":             "mm-transition-enter-zoom",
        "Explore Movies":       "mm-transition-enter-left",
        "People & Cast":        "mm-transition-enter-left",
        "Actors & Actresses":   "mm-transition-enter-left",
        "Directors & Writers":  "mm-transition-enter-left",
        "Film Analytics":       "mm-transition-enter-flip",
        "Success Predictor":    "mm-transition-enter-up",
        "Model Performance":    "mm-transition-enter-up",
        "About MediaMind":      "mm-transition-enter-right",
    }

    anim_class = TRANSITION_MAP.get(nav_name, "mm-transition-enter-up")

    # Inject JS that immediately applies the transition class to the main block
    js = f"""
<script>
(function() {{
  var anim = '{anim_class}';
  function apply() {{
    var main = (
      document.querySelector('[data-testid="stMain"]') ||
      document.querySelector('[data-testid="block-container"]') ||
      document.querySelector('.main')
    );
    if (!main) {{ setTimeout(apply, 50); return; }}
    main.classList.remove(
      'mm-transition-enter-left','mm-transition-enter-right',
      'mm-transition-enter-up','mm-transition-enter-down',
      'mm-transition-enter-zoom','mm-transition-enter-flip'
    );
    void main.offsetWidth;
    main.classList.add(anim);
    // Also fire the top-of-page progress bar
    var old = document.getElementById('mm-trans-bar');
    if (old) old.remove();
    var bar = document.createElement('div');
    bar.id = 'mm-trans-bar';
    bar.className = 'mm-transition-bar';
    document.body.appendChild(bar);
    setTimeout(function() {{
      main.classList.remove(anim);
      if (bar.parentNode) bar.remove();
    }}, 650);
  }}
  apply();
}})();
</script>
"""
    st.markdown(js, unsafe_allow_html=True)

    # Breadcrumb trail
    st.markdown(
        f"""
<div class="mm-page-banner">
<span class="mm-page-crumb">MediaMind</span>
<span class="mm-page-crumb-sep">›</span>
<span class="mm-page-crumb-active">{page_display_title}</span>
</div>
""",
        unsafe_allow_html=True,
    )

