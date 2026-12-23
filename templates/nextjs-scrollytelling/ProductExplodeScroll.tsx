"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import { motion, useScroll, useTransform, useMotionValueEvent } from "framer-motion";

export interface ProductExplodeScrollProps {
  brandName?: string;
  productName?: string;
  bgHex?: string;
  totalFrames?: number;
  framePrefix?: string;
  frameSuffix?: string;
  heroHeadline?: string;
  featureOneTitle?: string;
  featureOneBody?: string;
  featureTwoTitle?: string;
  featureTwoBody?: string;
  ctaTitle?: string;
  ctaButtonText?: string;
  onCtaClick?: () => void;
}

/**
 * Sticky 400vh HTML5 Canvas Scrollytelling component driven by Framer Motion useScroll.
 * Preloads `[framePrefix]_[i]_[frameSuffix].webp` before unlocking scroll playback,
 * maintains contain-fit scaling across viewports, and blends seamlessly into bgHex.
 */
export default function ProductExplodeScroll({
  brandName = "Aurelia Atelier",
  productName = "Precision Engineered Core",
  bgHex = "#050505",
  totalFrames = 120,
  framePrefix = "/frames/product",
  frameSuffix = "",
  heroHeadline = "Crafted Without Compromise.",
  featureOneTitle = "Precision Separation",
  featureOneBody = "Every machined layer detaches along its structural axis, revealing clean internal tolerances.",
  featureTwoTitle = "Zero-Waste Internal Architecture",
  featureTwoBody = "Fully exploded assembly exposing thermal management, core materials, and micro-fasteners.",
  ctaTitle = "Experience It Live.",
  ctaButtonText = "Reserve Preview",
  onCtaClick,
}: ProductExplodeScrollProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const imagesRef = useRef<HTMLImageElement[]>([]);

  const [loadedCount, setLoadedCount] = useState(0);
  const [isReady, setIsReady] = useState(false);

  const frameUrls = useMemo(() => {
    const suffixPart = frameSuffix ? `_${frameSuffix}` : "";
    return Array.from({ length: totalFrames }, (_, i) => `${framePrefix}_${i}${suffixPart}.webp`);
  }, [framePrefix, frameSuffix, totalFrames]);

  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start start", "end end"],
  });

  // Scroll-synced story opacities & subtle vertical drifts
  const op0 = useTransform(scrollYProgress, [0, 0.14, 0.24], [1, 1, 0]);
  const y0 = useTransform(scrollYProgress, [0, 0.24], [0, -24]);

  const op30 = useTransform(scrollYProgress, [0.20, 0.28, 0.40, 0.48], [0, 1, 1, 0]);
  const y30 = useTransform(scrollYProgress, [0.20, 0.30, 0.48], [20, 0, -16]);

  const op60 = useTransform(scrollYProgress, [0.48, 0.56, 0.70, 0.78], [0, 1, 1, 0]);
  const y60 = useTransform(scrollYProgress, [0.48, 0.58, 0.78], [20, 0, -16]);

  const op90 = useTransform(scrollYProgress, [0.78, 0.88, 1], [0, 1, 1]);
  const y90 = useTransform(scrollYProgress, [0.78, 0.90], [20, 0]);

  const drawFrame = (index: number) => {
    const canvas = canvasRef.current;
    const img = imagesRef.current[index];
    if (!canvas || !img || !img.complete || img.naturalWidth === 0) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = window.innerWidth;
    const h = window.innerHeight;
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = bgHex;
    ctx.fillRect(0, 0, w, h);

    // Responsive contain-fit aspect ratio scaling
    const ratio = Math.min(w / img.naturalWidth, h / img.naturalHeight);
    const dw = img.naturalWidth * ratio;
    const dh = img.naturalHeight * ratio;
    const dx = (w - dw) / 2;
    const dy = (h - dh) / 2;
    ctx.drawImage(img, dx, dy, dw, dh);
  };

  useEffect(() => {
    let cancelled = false;
    let completed = 0;
    const imgs: HTMLImageElement[] = new Array(frameUrls.length);

    frameUrls.forEach((src, idx) => {
      const img = new Image();
      img.onload = img.onerror = () => {
        if (cancelled) return;
        completed += 1;
        setLoadedCount(completed);
        if (completed === frameUrls.length) {
          imagesRef.current = imgs;
          setIsReady(true);
          requestAnimationFrame(() => drawFrame(0));
        }
      };
      img.src = src;
      imgs[idx] = img;
    });

    const handleResize = () => {
      const progress = scrollYProgress.get();
      const idx = Math.min(totalFrames - 1, Math.max(0, Math.round(progress * (totalFrames - 1))));
      drawFrame(idx);
    };

    window.addEventListener("resize", handleResize);
    return () => {
      cancelled = true;
      window.removeEventListener("resize", handleResize);
    };
  }, [frameUrls]);

  useMotionValueEvent(scrollYProgress, "change", (latest) => {
    if (!isReady) return;
    const idx = Math.min(totalFrames - 1, Math.max(0, Math.round(latest * (totalFrames - 1))));
    requestAnimationFrame(() => drawFrame(idx));
  });

  const loadPct = Math.round((loadedCount / Math.max(1, totalFrames)) * 100);

  return (
    <section
      ref={containerRef}
      className="relative h-[400vh] w-full"
      style={{ backgroundColor: bgHex }}
      aria-label={`${brandName} ${productName} interactive sequence`}
    >
      {!isReady && (
        <div
          className="fixed inset-0 z-50 flex flex-col items-center justify-center gap-4"
          style={{ backgroundColor: bgHex }}
        >
          <div className="h-10 w-10 animate-spin rounded-full border-2 border-white/20 border-t-white" />
          <p className="text-xs font-mono uppercase tracking-widest text-white/60">
            Loading {brandName} Sequence · {loadPct}%
          </p>
        </div>
      )}

      <div className="sticky top-0 flex h-screen w-full items-center justify-center overflow-hidden">
        <canvas ref={canvasRef} className="block h-full w-full" />

        {/* 0% Scroll: Centered Hero */}
        <motion.div
          style={{ opacity: op0, y: y0 }}
          className="pointer-events-none absolute inset-x-0 top-1/2 -translate-y-1/2 px-6 text-center"
        >
          <p className="mb-3 text-xs font-mono uppercase tracking-[0.22em] text-white/60">
            {brandName} · {productName}
          </p>
          <h1 className="mx-auto max-w-4xl text-4xl font-semibold tracking-tight text-white/90 sm:text-6xl lg:text-7xl">
            {heroHeadline}
          </h1>
        </motion.div>

        {/* 30% Scroll: Left Aligned Disassembly */}
        <motion.div
          style={{ opacity: op30, y: y30 }}
          className="pointer-events-none absolute left-6 top-1/2 max-w-md -translate-y-1/2 sm:left-16"
        >
          <h2 className="mb-2 text-2xl font-semibold tracking-tight text-white/90 sm:text-4xl">
            {featureOneTitle}
          </h2>
          <p className="text-sm leading-relaxed text-white/60 sm:text-base">{featureOneBody}</p>
        </motion.div>

        {/* 60% Scroll: Right Aligned Exploded View */}
        <motion.div
          style={{ opacity: op60, y: y60 }}
          className="pointer-events-none absolute right-6 top-1/2 max-w-md -translate-y-1/2 text-right sm:right-16"
        >
          <h2 className="mb-2 text-2xl font-semibold tracking-tight text-white/90 sm:text-4xl">
            {featureTwoTitle}
          </h2>
          <p className="text-sm leading-relaxed text-white/60 sm:text-base">{featureTwoBody}</p>
        </motion.div>

        {/* 90% Scroll: Centered Reassembled CTA */}
        <motion.div
          style={{ opacity: op90, y: y90 }}
          className="absolute inset-x-0 bottom-16 px-6 text-center"
        >
          <h2 className="mb-5 text-3xl font-semibold tracking-tight text-white/90 sm:text-5xl">
            {ctaTitle}
          </h2>
          <button
            type="button"
            onClick={onCtaClick}
            className="rounded-full bg-white px-7 py-3 text-sm font-semibold tracking-tight text-black transition hover:bg-white/90"
          >
            {ctaButtonText}
          </button>
        </motion.div>
      </div>
    </section>
  );
}
