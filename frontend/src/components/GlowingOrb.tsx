import React, { useEffect, useRef } from 'react';

interface GlowingOrbProps {
  size?: number;
  className?: string;
  active?: boolean;
}

/**
 * Optical 3D iridescent glass sphere rendered on a high-DPI 2D canvas at 60fps,
 * matching the prismatic blue/indigo/cyan/violet/pearl refraction orb in the reference design.
 */
export const GlowingOrb: React.FC<GlowingOrbProps> = ({ size = 128, className = '', active = false }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = size * dpr;
    canvas.height = size * dpr;
    ctx.scale(dpr, dpr);

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let rafId = 0;
    let startTime = performance.now();

    const draw = (now: number) => {
      const elapsed = reducedMotion ? 1.4 : (now - startTime) * 0.001 * (active ? 1.55 : 0.72);
      const r = size / 2;

      ctx.clearRect(0, 0, size, size);
      ctx.save();

      // Clip to perfect optical sphere
      ctx.beginPath();
      ctx.arc(r, r, r - 1.5, 0, Math.PI * 2);
      ctx.closePath();
      ctx.clip();

      // Deep obsidian-navy base interior (high-contrast optical depth)
      const baseGrad = ctx.createRadialGradient(r * 0.84, r * 0.8, r * 0.05, r, r, r);
      baseGrad.addColorStop(0, '#03050A');
      baseGrad.addColorStop(0.55, '#070B19');
      baseGrad.addColorStop(1, '#111C44');
      ctx.fillStyle = baseGrad;
      ctx.fillRect(0, 0, size, size);

      // Flowing prismatic light lobes inside the glass lens
      ctx.globalCompositeOperation = 'screen';

      const lobes = [
        {
          cx: r + Math.cos(elapsed * 0.85) * r * 0.36,
          cy: r + Math.sin(elapsed * 0.72) * r * 0.32,
          rad: r * 0.78,
          stops: [
            [0, 'rgba(56, 189, 248, 0.95)'],
            [0.36, 'rgba(37, 99, 235, 0.72)'],
            [1, 'rgba(15, 23, 42, 0)'],
          ] as [number, string][],
        },
        {
          cx: r + Math.cos(elapsed * 0.62 + 2.2) * r * 0.42,
          cy: r + Math.sin(elapsed * 0.9 + 1.5) * r * 0.36,
          rad: r * 0.72,
          stops: [
            [0, 'rgba(139, 92, 246, 0.92)'],
            [0.42, 'rgba(192, 38, 211, 0.56)'],
            [1, 'rgba(15, 23, 42, 0)'],
          ] as [number, string][],
        },
        {
          cx: r + Math.cos(elapsed * 1.05 + 4.0) * r * 0.34,
          cy: r + Math.sin(elapsed * 0.68 + 3.6) * r * 0.3,
          rad: r * 0.5,
          stops: [
            [0, 'rgba(255, 255, 255, 0.96)'],
            [0.28, 'rgba(125, 211, 252, 0.78)'],
            [0.58, 'rgba(251, 191, 36, 0.34)'],
            [1, 'rgba(15, 23, 42, 0)'],
          ] as [number, string][],
        },
      ];

      for (const lobe of lobes) {
        const g = ctx.createRadialGradient(lobe.cx, lobe.cy, 0, lobe.cx, lobe.cy, lobe.rad);
        for (const [offset, color] of lobe.stops) g.addColorStop(offset, color);
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, size, size);
      }

      // Sculptural obsidian core fold for crisp 3D depth matching reference
      ctx.globalCompositeOperation = 'source-over';
      const foldX = r * (0.9 + Math.sin(elapsed * 0.55) * 0.12);
      const foldY = r * (0.82 + Math.cos(elapsed * 0.45) * 0.1);
      const foldGrad = ctx.createRadialGradient(foldX, foldY, r * 0.08, foldX, foldY, r * 0.64);
      foldGrad.addColorStop(0, 'rgba(2, 4, 9, 0.95)');
      foldGrad.addColorStop(0.52, 'rgba(5, 9, 18, 0.58)');
      foldGrad.addColorStop(1, 'rgba(8, 12, 24, 0)');
      ctx.fillStyle = foldGrad;
      ctx.fillRect(0, 0, size, size);

      // Crisp optical specular ribbon arc across the center-right curve
      ctx.globalCompositeOperation = 'screen';
      ctx.beginPath();
      const arcAngle = elapsed * 0.5;
      ctx.ellipse(
        r + Math.cos(arcAngle) * r * 0.08,
        r + Math.sin(arcAngle) * r * 0.08,
        r * 0.62,
        r * 0.26,
        -0.55 + Math.sin(elapsed * 0.4) * 0.22,
        0,
        Math.PI * 2,
      );
      const ribbonGrad = ctx.createLinearGradient(0, 0, size, size);
      ribbonGrad.addColorStop(0, 'rgba(255, 255, 255, 0.05)');
      ribbonGrad.addColorStop(0.45, 'rgba(224, 242, 254, 0.62)');
      ribbonGrad.addColorStop(0.75, 'rgba(56, 189, 248, 0.42)');
      ribbonGrad.addColorStop(1, 'rgba(139, 92, 246, 0.08)');
      ctx.strokeStyle = ribbonGrad;
      ctx.lineWidth = Math.max(2.5, size * 0.055);
      ctx.filter = `blur(${Math.max(1.5, size * 0.032)}px)`;
      ctx.stroke();
      ctx.filter = 'none';

      // Top-left Fresnel glass rim highlight
      const rimGrad = ctx.createRadialGradient(r * 0.55, r * 0.42, r * 0.55, r, r, r);
      rimGrad.addColorStop(0, 'rgba(255, 255, 255, 0)');
      rimGrad.addColorStop(0.84, 'rgba(186, 230, 253, 0.16)');
      rimGrad.addColorStop(0.96, 'rgba(248, 250, 252, 0.68)');
      rimGrad.addColorStop(1, 'rgba(56, 189, 248, 0.45)');
      ctx.fillStyle = rimGrad;
      ctx.fillRect(0, 0, size, size);

      ctx.restore();

      if (!reducedMotion) {
        rafId = requestAnimationFrame(draw);
      }
    };

    rafId = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(rafId);
  }, [size, active]);

  return (
    <div
      className={`relative inline-flex items-center justify-center select-none ${className}`}
      style={{ width: size, height: size }}
      aria-hidden="true"
    >
      {/* Soft ambient halo behind sphere */}
      <div
        className="pointer-events-none absolute -inset-3 rounded-full blur-2xl"
        style={{
          background:
            'radial-gradient(circle, rgba(34,167,224,0.34) 0%, rgba(99,102,241,0.2) 48%, rgba(8,11,16,0) 74%)',
        }}
      />
      <canvas
        ref={canvasRef}
        style={{ width: size, height: size }}
        className="relative rounded-full ring-1 ring-white/25 shadow-[0_0_32px_rgba(34,167,224,0.28)]"
      />
    </div>
  );
};
