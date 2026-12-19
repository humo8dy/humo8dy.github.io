(() => {
  "use strict";

  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  document.documentElement.classList.add("js");
  if (!reduce) document.querySelectorAll(".grain-svg animate").forEach((animation) => animation.beginElement?.());

  const canvas = document.getElementById("topology-canvas");
  if (canvas && canvas.getContext && !reduce) {
    const ctx = canvas.getContext("2d", { alpha: true });
    const pointer = { x: -1000, y: -1000, active: false };
    let width = 0, height = 0, dpr = 1, raf = 0, last = 0, phase = 0, visible = !document.hidden;

    const resize = () => {
      width = window.innerWidth;
      height = window.innerHeight;
      dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      draw();
    };

    const warp = (x, y) => {
      if (!pointer.active) return [x, y, 0];
      const dx = x - pointer.x;
      const dy = y - pointer.y;
      const dist = Math.hypot(dx, dy);
      const reach = 190;
      if (dist > reach) return [x, y, 0];
      const power = Math.pow(1 - dist / reach, 2);
      const wave = Math.sin(dist * .045 - phase * .025) * 9 * power;
      const angle = Math.atan2(dy, dx);
      return [x + Math.cos(angle) * wave, y + Math.sin(angle) * wave, power];
    };

    const drawGrid = () => {
      const spacing = width < 720 ? 44 : 58;
      ctx.lineWidth = .65;
      for (let x = -spacing; x < width + spacing; x += spacing) {
        ctx.beginPath();
        let strength = 0;
        for (let y = -spacing; y < height + spacing; y += 10) {
          const point = warp(x, y);
          strength = Math.max(strength, point[2]);
          if (y === -spacing) ctx.moveTo(point[0], point[1]);
          else ctx.lineTo(point[0], point[1]);
        }
        ctx.strokeStyle = `rgba(213,220,196,${.018 + strength * .09})`;
        ctx.stroke();
      }
      for (let y = -spacing; y < height + spacing; y += spacing) {
        ctx.beginPath();
        let strength = 0;
        for (let x = -spacing; x < width + spacing; x += 10) {
          const point = warp(x, y);
          strength = Math.max(strength, point[2]);
          if (x === -spacing) ctx.moveTo(point[0], point[1]);
          else ctx.lineTo(point[0], point[1]);
        }
        ctx.strokeStyle = `rgba(213,220,196,${.018 + strength * .09})`;
        ctx.stroke();
      }
    };

    const drawWave = () => {
      const baseY = height * .77;
      const amp = Math.min(13, height * .018);
      ctx.beginPath();
      for (let x = 0; x <= width; x += 4) {
        const y = baseY + Math.sin(x * .012 + phase * .02) * amp
          + Math.sin(x * .027 - phase * .012) * amp * .22;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = "rgba(198,255,61,.13)";
      ctx.lineWidth = .8;
      ctx.stroke();
    };

    const draw = () => {
      ctx.clearRect(0, 0, width, height);
      drawGrid();
      drawWave();
    };

    const frame = (now) => {
      if (!visible || document.hidden) { raf = 0; return; }
      if (now - last < 30) { raf = requestAnimationFrame(frame); return; }
      last = now;
      phase += 1;
      draw();
      raf = requestAnimationFrame(frame);
    };

    window.addEventListener("resize", resize, { passive: true });
    window.addEventListener("pointermove", (event) => {
      pointer.x = event.clientX;
      pointer.y = event.clientY;
      pointer.active = true;
    }, { passive: true });
    window.addEventListener("pointerleave", () => { pointer.active = false; });
    document.addEventListener("visibilitychange", () => {
      visible = !document.hidden;
      if (visible && !raf) raf = requestAnimationFrame(frame);
    });
    resize();
    raf = requestAnimationFrame(frame);
  }

  // Masked editorial section reveals.
  const revealTargets = document.querySelectorAll(".section-content,.section-aside,.bento-card,.trajectory-item,.contact-links>a,.contact-main,.mode-module,.section-heading,.work-toolbar");
  if (!reduce && "IntersectionObserver" in window) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-revealed");
        observer.unobserve(entry.target);
      });
    }, { threshold: .08, rootMargin: "0px 0px -35px 0px" });
    revealTargets.forEach((element) => {
      element.classList.add("reveal");
      revealObserver.observe(element);
    });
  } else {
    revealTargets.forEach((element) => element.classList.add("is-revealed"));
  }

  // Live depth, parallax, scroll velocity and marquee response.
  const progress = document.getElementById("page-progress-bar");
  const grid = document.querySelector(".architectural-grid");
  const marquee = document.querySelector(".marquee-track");
  const watermarks = document.querySelectorAll(".section-watermark");
  let previousY = window.scrollY;
  let previousTime = performance.now();
  let scheduled = false;
  let scrollVelocity = 0;

  const updateScroll = (time) => {
    const y = window.scrollY;
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const delta = y - previousY;
    const elapsed = Math.max(1, time - previousTime);
    scrollVelocity = delta / elapsed;
    if (progress) progress.style.width = `${Math.min(100, (y / maxScroll) * 100)}%`;
    if (grid) grid.style.setProperty("--grid-shift", reduce ? "0px" : `${-(y * .14).toFixed(1)}px`);
    watermarks.forEach((watermark) => {
      const rect = watermark.parentElement.getBoundingClientRect();
      const shift = Math.max(-75, Math.min(75, (rect.top - window.innerHeight * .5) * -.08));
      watermark.style.setProperty("--watermark-y", reduce ? "0px" : `${shift.toFixed(1)}px`);
    });
    if (marquee) {
      const duration = Math.max(24, Math.min(42, 35 - Math.min(11, Math.abs(scrollVelocity) * 8)));
      marquee.style.animationDuration = `${duration.toFixed(1)}s`;
      marquee.style.animationDirection = scrollVelocity < -.015 ? "reverse" : "normal";
    }
    previousY = y;
    previousTime = time;
    scheduled = false;
  };
  window.addEventListener("scroll", () => {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(updateScroll);
  }, { passive: true });
  updateScroll(performance.now());

  // Magnetic cursor, desktop only.
  if (finePointer && !reduce) {
    const cursor = document.getElementById("cursor-follower");
    if (cursor) {
      const label = cursor.querySelector("span");
      let tx = -30, ty = -30, x = -30, y = -30, cursorRaf = 0;
      const render = () => {
        x += (tx - x) * .25;
        y += (ty - y) * .25;
        cursor.style.left = `${x}px`;
        cursor.style.top = `${y}px`;
        if (Math.hypot(tx - x, ty - y) > .35) cursorRaf = requestAnimationFrame(render);
        else cursorRaf = 0;
      };
      const scheduleCursor = () => {
        if (!cursorRaf) cursorRaf = requestAnimationFrame(render);
      };
      document.addEventListener("pointermove", (event) => {
        tx = event.clientX;
        ty = event.clientY;
        cursor.classList.add("is-visible");
        scheduleCursor();
      }, { passive: true });
      document.addEventListener("pointerleave", () => cursor.classList.remove("is-visible"));
      document.addEventListener("pointerover", (event) => {
        const target = event.target.closest("[data-cursor]");
        if (!target || (event.relatedTarget && target.contains(event.relatedTarget))) return;
        label.textContent = target.dataset.cursor || "VIEW";
        cursor.classList.add("is-active");
      });
      document.addEventListener("pointerout", (event) => {
        const target = event.target.closest("[data-cursor]");
        if (!target || (event.relatedTarget && target.contains(event.relatedTarget))) return;
        cursor.classList.remove("is-active");
      });
      document.querySelectorAll("[data-cursor]").forEach((target) => {
        target.addEventListener("pointerenter", () => {
          label.textContent = target.dataset.cursor || "VIEW";
          cursor.classList.add("is-active");
        });
        target.addEventListener("pointerleave", () => cursor.classList.remove("is-active"));
      });
      window.addEventListener("pagehide", () => cancelAnimationFrame(cursorRaf), { once: true });
    }
  }
})();
