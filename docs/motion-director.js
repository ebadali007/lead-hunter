/* Geex Lead Hunter AI — Motion & Micro-Interaction Layer */
(function () {
  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Hairline purple-pink scroll progress bar
  const bar = document.createElement('div');
  bar.id = 'lh-scroll-progress';
  bar.setAttribute('aria-hidden', 'true');
  bar.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:3px;z-index:9999;transform-origin:left center;transform:scaleX(0);background:linear-gradient(90deg,#7c4dff,#ec4899,#38bdf8);pointer-events:none;transition:transform 0.08s linear;';
  document.body.appendChild(bar);
  const updateBar = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.transform = `scaleX(${max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0})`;
  };
  window.addEventListener('scroll', updateBar, { passive: true });
  updateBar();

  if (reduced) return;

  // Smooth GSAP entrance for sidebar & main cards
  const runEntrance = () => {
    if (!window.gsap) return;
    gsap.from('.geex-sidebar', {
      autoAlpha: 0, x: -20, duration: 0.7, ease: 'power3.out', clearProps: 'transform,opacity,visibility'
    });
    gsap.from('main .geex-card, .geex-credit-card', {
      autoAlpha: 0, y: 18, duration: 0.65, stagger: 0.055, ease: 'power3.out', clearProps: 'transform,opacity,visibility'
    });
  };

  // Tactile hover elevation on Geex cards
  const style = document.createElement('style');
  style.textContent = `
    .geex-card:hover { transform: translateY(-2px); box-shadow: 0 18px 44px rgba(124, 77, 255, 0.12); }
    .geex-credit-card { transition: transform 0.25s cubic-bezier(0.22,1,0.36,1), box-shadow 0.25s ease; }
    .geex-credit-card:hover { transform: translateY(-3px); box-shadow: 0 22px 46px rgba(168, 85, 247, 0.34); }
    @media (prefers-reduced-motion: reduce) { .geex-card:hover, .geex-credit-card:hover { transform: none !important; } }
  `;
  document.head.appendChild(style);

  // Smooth workspace transition wrapper around switchWorkspace
  if (typeof window.switchWorkspace === 'function') {
    const origSwitch = window.switchWorkspace;
    window.switchWorkspace = function (viewName) {
      origSwitch(viewName);
      if (window.gsap) {
        const activePanels = document.querySelectorAll('main > section:not(.hidden), main > div:not(.hidden)');
        if (activePanels.length) {
          gsap.fromTo(activePanels, { autoAlpha: 0.55, y: 12 }, { autoAlpha: 1, y: 0, duration: 0.35, ease: 'power2.out', clearProps: 'transform,opacity,visibility' });
        }
      }
      updateBar();
    };
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', runEntrance);
  } else {
    runEntrance();
  }
})();
