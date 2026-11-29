(() => {
  const canvas = document.getElementById("hero-diagram");
  const ctx = canvas?.getContext("2d");
  if (!ctx) return;

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const width = 640;
  const height = 400;
  let frame = 0;
  let visible = true;

  function stroke(points, color, weight, dash = []) {
    ctx.beginPath();
    ctx.setLineDash(dash);
    ctx.lineWidth = weight;
    ctx.strokeStyle = color;
    for (const [index, point] of points.entries()) {
      if (index === 0) ctx.moveTo(...point);
      else ctx.lineTo(...point);
    }
    ctx.stroke();
    ctx.setLineDash([]);
  }

  function support(x, y) {
    stroke([[x - 27, y + 13], [x + 27, y + 13]], "#8eadd9", 1.5);
    for (let step = -20; step <= 21; step += 8) {
      stroke([[x + step, y + 13], [x + step - 7, y + 21]], "#7897c3", 1);
    }
    stroke([[x, y], [x, y + 13]], "#b3d8ff", 3);
  }

  function arrow(x1, x2, y) {
    stroke([[x1, y], [x2, y]], "#ffd19f", 2);
    stroke([[x2 - 10, y - 5], [x2, y], [x2 - 10, y + 5]], "#ffd19f", 2);
  }

  function draw(time) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const scale = Math.min(canvas.width / width, canvas.height / height);
    ctx.save();
    ctx.translate((canvas.width - width * scale) / 2, (canvas.height - height * scale) / 2);
    ctx.scale(scale, scale);
    ctx.lineJoin = "round";

    for (let x = 22; x <= 640; x += 54) {
      stroke([[x, 367], [x - 92, 239]], "#689cdd31", 1);
    }
    for (let y = 249; y <= 367; y += 20) {
      stroke([[48, y], [590, y]], "#689cdd31", 1);
    }

    const original = [[178, 307], [178, 116], [426, 116], [426, 307]];
    const back = original.map(([x, y]) => [x + 58, y - 34]);
    stroke(back, "#7ba9ec64", 2);
    original.forEach((point, index) => stroke([point, back[index]], "#7ba9ec45", 1.2));

    ctx.shadowColor = "#467fe6";
    ctx.shadowBlur = 18;
    stroke(original, "#80c1ff", 5);
    ctx.shadowBlur = 0;
    stroke(original, "#b9deff", 1.4);

    const displacement = reduceMotion.matches ? 25 : 23 + 5 * Math.sin(time / 1200);
    ctx.beginPath();
    ctx.moveTo(...original[0]);
    ctx.bezierCurveTo(176, 218, 193, 161, 178 + displacement, 121);
    ctx.quadraticCurveTo(320 + displacement, 107, 426 + displacement, 121);
    ctx.bezierCurveTo(449, 178, 426, 222, ...original[3]);
    ctx.lineWidth = 2.6;
    ctx.strokeStyle = "#ffbe84";
    ctx.setLineDash([6, 5]);
    ctx.stroke();
    ctx.setLineDash([]);

    support(...original[0]);
    support(...original[3]);
    for (const [x, y] of original.slice(1, 3)) {
      ctx.fillStyle = "#d2e9ff";
      ctx.beginPath();
      ctx.arc(x, y, 4, 0, Math.PI * 2);
      ctx.fill();
    }

    arrow(94, 153, 116);
    ctx.fillStyle = "#ffd7b2";
    ctx.font = "600 19px system-ui, sans-serif";
    ctx.fillText("P", 112, 99);

    stroke([[178, 331], [178, 354]], "#89a9ce", 1);
    stroke([[426, 331], [426, 354]], "#89a9ce", 1);
    stroke([[178, 348], [426, 348]], "#89a9ce", 1);
    ctx.fillStyle = "#b9cce8";
    ctx.font = "15px system-ui, sans-serif";
    ctx.fillText("L", 301, 369);

    ctx.restore();
  }

  function tick(time) {
    frame = 0;
    draw(time);
    schedule();
  }

  function schedule() {
    if (visible && !reduceMotion.matches && !frame) frame = requestAnimationFrame(tick);
  }

  function resize() {
    const pixels = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(canvas.clientWidth * pixels);
    canvas.height = Math.round(canvas.clientHeight * pixels);
    draw(performance.now());
  }

  new ResizeObserver(resize).observe(canvas);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (visible) schedule();
    else if (frame) {
      cancelAnimationFrame(frame);
      frame = 0;
    }
  }).observe(canvas);
  reduceMotion.addEventListener("change", () => {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    draw(performance.now());
    schedule();
  });
  resize();
  schedule();
})();
