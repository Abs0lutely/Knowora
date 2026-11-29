document.addEventListener('DOMContentLoaded', () => {
  // Fade in all elements with the .fade-in class using GSAP
  if (typeof gsap !== 'undefined') {
    gsap.utils.toArray('.fade-in').forEach(el => {
      gsap.fromTo(el, {opacity:0}, {opacity:1, duration:0.8, ease:'power2.out'});
    });
  } else {
    console.warn('GSAP not loaded; fade-in animation skipped');
  }
});
