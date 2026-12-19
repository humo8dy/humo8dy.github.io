(() => {
  "use strict";

  class SignalCanvas {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d", { alpha: true });
      this.nodes = [];
      this.pulses = [];
      this.pointer = { x: -1000, y: -1000, active: false };
      this.width = 0;
      this.height = 0;
      this.dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      this.lastFrame = 0;
      this.lastPulse = 0;
      this.raf = 0;
      this.reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      this.visible = !document.hidden;
      this.resize = this.resize.bind(this);
      this.frame = this.frame.bind(this);
      this.onVisibility = this.onVisibility.bind(this);
      this.resize();
      window.addEventListener("resize", this.resize, { passive: true });
      window.addEventListener("pointermove", (event) => {
        this.pointer.x = event.clientX;
        this.pointer.y = event.clientY;
        this.pointer.active = true;
      }, { passive: true });
      window.addEventListener("pointerleave", () => {
        this.pointer.active = false;
      });
      document.addEventListener("visibilitychange", this.onVisibility);
      this.drawStatic();
      if (!this.reducedMotion) this.raf = requestAnimationFrame(this.frame);
    }

    resize() {
      const rect = this.canvas.getBoundingClientRect();
      this.width = Math.max(1, window.innerWidth);
      this.height = Math.max(1, window.innerHeight);
      this.dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      this.canvas.width = Math.round(this.width * this.dpr);
      this.canvas.height = Math.round(this.height * this.dpr);
      this.ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      const count = Math.max(24, Math.min(62, Math.round((this.width * this.height) / 24500)));
      if (this.nodes.length === 0) {
        this.nodes = Array.from({ length: count }, () => ({
          x: Math.random() * this.width,
          y: Math.random() * this.height,
          vx: (Math.random() - 0.5) * 0.19,
          vy: (Math.random() - 0.5) * 0.19,
          r: 0.7 + Math.random() * 1.1
        }));
      } else if (this.nodes.length < count) {
        while (this.nodes.length < count) this.nodes.push({
          x: Math.random() * this.width, y: Math.random() * this.height,
          vx: (Math.random() - 0.5) * 0.19, vy: (Math.random() - 0.5) * 0.19,
          r: 0.7 + Math.random() * 1.1
        });
      } else {
        this.nodes.length = count;
      }
      this.drawStatic();
    }

    edges() {
      const result = [];
      const limit = this.width < 700 ? 108 : 148;
      for (let i = 0; i < this.nodes.length; i += 1) {
        const a = this.nodes[i];
        for (let j = i + 1; j < this.nodes.length; j += 1) {
          const b = this.nodes[j];
          const dx = a.x - b.x;
          const dy = a.y - b.y;
          const distance = Math.hypot(dx, dy);
          if (distance < limit) result.push({ a, b, distance, alpha: 1 - distance / limit });
        }
      }
      return result;
    }

    draw() {
      const ctx = this.ctx;
      ctx.clearRect(0, 0, this.width, this.height);
      const edges = this.edges();
      for (const edge of edges) {
        const nearPointer = this.pointer.active
          && Math.hypot((edge.a.x + edge.b.x) / 2 - this.pointer.x, (edge.a.y + edge.b.y) / 2 - this.pointer.y) < 180;
        ctx.beginPath();
        ctx.moveTo(edge.a.x, edge.a.y);
        ctx.lineTo(edge.b.x, edge.b.y);
        ctx.strokeStyle = nearPointer
          ? `rgba(20,184,166,${0.10 + edge.alpha * 0.25})`
          : `rgba(80,151,122,${0.035 + edge.alpha * 0.105})`;
        ctx.lineWidth = nearPointer ? 0.85 : 0.55;
        ctx.stroke();
      }

      if (this.pointer.active) {
        for (const node of this.nodes) {
          const distance = Math.hypot(node.x - this.pointer.x, node.y - this.pointer.y);
          if (distance < 155) {
            ctx.beginPath();
            ctx.moveTo(node.x, node.y);
            ctx.lineTo(this.pointer.x, this.pointer.y);
            ctx.strokeStyle = `rgba(16,185,129,${(1 - distance / 155) * 0.22})`;
            ctx.lineWidth = 0.65;
            ctx.stroke();
          }
        }
      }

      for (const node of this.nodes) {
        ctx.beginPath();
        ctx.arc(node.x, node.y, node.r, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(111,190,151,0.42)";
        ctx.fill();
      }

      this.pulses = this.pulses.filter((pulse) => pulse.progress < 1);
      for (const pulse of this.pulses) {
        pulse.progress += pulse.speed;
        const x = pulse.a.x + (pulse.b.x - pulse.a.x) * pulse.progress;
        const y = pulse.a.y + (pulse.b.y - pulse.a.y) * pulse.progress;
        ctx.beginPath();
        ctx.arc(x, y, 1.7, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(16,185,129,0.9)";
        ctx.shadowBlur = 8;
        ctx.shadowColor = "rgba(16,185,129,0.65)";
        ctx.fill();
        ctx.shadowBlur = 0;
      }
      return edges;
    }

    drawStatic() {
      if (!this.ctx || !this.width || !this.height) return;
      this.draw();
    }

    frame(now) {
      if (!this.visible || document.hidden) {
        this.raf = 0;
        return;
      }
      if (now - this.lastFrame < 32) {
        this.raf = requestAnimationFrame(this.frame);
        return;
      }
      const delta = Math.min(48, now - (this.lastFrame || now));
      this.lastFrame = now;
      for (const node of this.nodes) {
        node.x += node.vx * delta;
        node.y += node.vy * delta;
        if (node.x < -20 || node.x > this.width + 20) node.vx *= -1;
        if (node.y < -20 || node.y > this.height + 20) node.vy *= -1;
      }

      const edges = this.draw();
      if (now - this.lastPulse > 1700 && edges.length && Math.random() > 0.25) {
        const edge = edges[Math.floor(Math.random() * edges.length)];
        this.pulses.push({ a: edge.a, b: edge.b, progress: 0, speed: 0.00038 + Math.random() * 0.0002 });
        this.lastPulse = now;
      }
      this.raf = requestAnimationFrame(this.frame);
    }

    onVisibility() {
      this.visible = !document.hidden;
      if (this.visible && !this.reducedMotion && !this.raf) {
        this.lastFrame = 0;
        this.raf = requestAnimationFrame(this.frame);
      }
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    const canvas = document.getElementById("signal-canvas");
    if (canvas && canvas.getContext) new SignalCanvas(canvas);
  });
})();
