import { useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { motionOn } from "../theme";

/** A burst of paper for a moment worth marking: an interview problem passed, a practice
 *  finished, a lesson or a course completed. Redrawn on a canvas on 2026-11-26 (the CSS
 *  version was a thin ring of squares): pieces are thrown up in a fan from the middle of
 *  the element this is placed in, then fall under gravity and air drag, flipping and
 *  swaying as paper does; a few long ribbons curl among them. The canvas lies over the
 *  whole page, so no clipped panel cuts it short, never takes a click, and is not drawn at
 *  all with the app's Motion setting off (spec 022). */

const COLORS = ["#f1d38b", "#3f9c84", "#e58f6e", "#7fb3d5", "#c9a3e6", "#f4ead2"];
const SETTINGS = {
  small: { pieces: 95, ribbons: 7, speed: [7, 15], spread: 70, life: 2000 },
  large: { pieces: 170, ribbons: 14, speed: [9, 19], spread: 80, life: 2800 },
} as const;

interface Piece {
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  color: string;
  shape: 0 | 1 | 2; // rectangle, disc, ribbon
  tilt: number;
  spin: number;
  flip: number;
  flipSpeed: number;
  sway: number;
  trail: { x: number; y: number }[];
}

function pieces(size: "small" | "large", x: number, y: number): Piece[] {
  const setting = SETTINGS[size];
  const found: Piece[] = [];
  const total = setting.pieces + setting.ribbons;
  for (let i = 0; i < total; i++) {
    const ribbon = i >= setting.pieces;
    // A fan opening upwards, denser in the middle.
    const offset = (Math.random() + Math.random() - 1) * setting.spread;
    const angle = ((-90 + offset) * Math.PI) / 180;
    const [low, high] = setting.speed;
    const speed = (low + Math.random() * (high - low)) * (ribbon ? 0.7 : 1);
    found.push({
      x,
      y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      size: ribbon ? 3 : 6 + Math.random() * 6,
      color: COLORS[i % COLORS.length] ?? "#f1d38b",
      shape: ribbon ? 2 : Math.random() < 0.3 ? 1 : 0,
      tilt: Math.random() * Math.PI * 2,
      spin: (Math.random() - 0.5) * 0.3,
      flip: Math.random() * Math.PI * 2,
      flipSpeed: 0.08 + Math.random() * 0.14,
      sway: Math.random() * Math.PI * 2,
      trail: [],
    });
  }
  return found;
}

export function Celebrate({ size = "small" }: { size?: "small" | "large" }) {
  const marker = useRef<HTMLSpanElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const [playing, setPlaying] = useState(false);
  const [still] = useState(() => typeof document === "undefined" || !motionOn());

  useLayoutEffect(() => {
    if (still) return;
    setPlaying(true);
  }, [still]);

  useLayoutEffect(() => {
    if (!playing) return;
    const element = canvas.current;
    // From the mark the moment is about (a verdict's badge) when there is one.
    const host = marker.current?.parentElement;
    const box = (
      host?.querySelector(".exercise-verdict-badge, .complete-mark-wrap") ?? host
    )?.getBoundingClientRect();
    const context = element?.getContext("2d");
    if (!element || !box || !context) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const width = window.innerWidth;
    const height = window.innerHeight;
    element.width = width * ratio;
    element.height = height * ratio;
    context.scale(ratio, ratio);
    const flying = pieces(size, box.left + box.width / 2, box.top + box.height / 2);
    const life = SETTINGS[size].life;
    const started = performance.now();
    let last = started;
    let frame = 0;

    const draw = (now: number) => {
      // Steps in 60 Hz units, so a fast or slow screen throws the paper just as far.
      const step = Math.min((now - last) / 16.67, 3);
      last = now;
      const age = now - started;
      const fade = age > life * 0.65 ? Math.max(0, 1 - (age - life * 0.65) / (life * 0.35)) : 1;
      context.clearRect(0, 0, width, height);
      for (const piece of flying) {
        const ribbon = piece.shape === 2;
        piece.vy += (ribbon ? 0.22 : 0.32) * step; // gravity
        const drag = (ribbon ? 0.965 : 0.975) ** step; // air
        piece.vx *= drag;
        piece.vy *= drag;
        piece.sway += 0.06 * step;
        piece.x += (piece.vx + Math.sin(piece.sway) * (ribbon ? 1.2 : 0.6)) * step;
        piece.y += piece.vy * step;
        piece.tilt += piece.spin * step;
        piece.flip += piece.flipSpeed * step;
        context.globalAlpha = fade;
        context.fillStyle = piece.color;
        context.strokeStyle = piece.color;
        if (ribbon) {
          piece.trail.push({ x: piece.x, y: piece.y });
          if (piece.trail.length > 8) piece.trail.shift();
          context.lineWidth = piece.size;
          context.lineCap = "round";
          context.beginPath();
          piece.trail.forEach((point, index) => {
            const wave = Math.sin(piece.sway * 1.6 + index * 0.9) * 4;
            if (index === 0) context.moveTo(point.x + wave, point.y);
            else context.lineTo(point.x + wave, point.y);
          });
          context.stroke();
          continue;
        }
        context.save();
        context.translate(piece.x, piece.y);
        context.rotate(piece.tilt);
        // Paper turning over: its face narrows to an edge and back, darker on the back.
        const face = Math.cos(piece.flip);
        context.scale(1, Math.max(Math.abs(face), 0.08));
        if (face < 0) context.globalAlpha = fade * 0.75;
        if (piece.shape === 1) {
          context.beginPath();
          context.arc(0, 0, piece.size / 2, 0, Math.PI * 2);
          context.fill();
        } else {
          context.fillRect(-piece.size / 2, -piece.size * 0.3, piece.size, piece.size * 0.6);
        }
        context.restore();
      }
      if (age < life) frame = requestAnimationFrame(draw);
      else setPlaying(false);
    };
    frame = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(frame);
  }, [playing, size]);

  if (still) return null;
  return (
    <>
      <span ref={marker} hidden />
      {playing &&
        createPortal(
          <canvas ref={canvas} className="celebrate-canvas" aria-hidden="true" tabIndex={-1} />,
          document.body,
        )}
    </>
  );
}
