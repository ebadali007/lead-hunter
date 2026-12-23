import React from "react";
import ProductExplodeScroll from "./ProductExplodeScroll";

export default function ScrollytellingLandingPage() {
  return (
    <main className="min-h-screen bg-[#050505] text-white/90 antialiased">
      <ProductExplodeScroll
        brandName="Aurelia Atelier"
        productName="Monolith Series I"
        bgHex="#050505"
        totalFrames={120}
        framePrefix="/frames/monolith"
        heroHeadline="Engineered to Be Seen From the Inside Out."
        featureOneTitle="Micro-Milled Outer Shell"
        featureOneBody="Separates cleanly along precision tolerances as you scroll, highlighting material depth and surface finish."
        featureTwoTitle="Visible Internal Architecture"
        featureTwoBody="Every core sub-assembly suspended in axial alignment with balanced studio rim lighting."
        ctaTitle="Reassembled. Ready for Your Brand."
        ctaButtonText="Book Live Prototype"
      />

      <section className="mx-auto max-w-5xl border-t border-white/10 px-6 py-24 text-center">
        <p className="mb-3 font-mono text-xs uppercase tracking-widest text-white/60">
          Seamless Continuation
        </p>
        <h2 className="mb-4 text-3xl font-semibold tracking-tight text-white/90 sm:text-4xl">
          Built for High-Converting Product Launches
        </h2>
        <p className="mx-auto max-w-2xl text-base text-white/60">
          Continue below the sticky 400vh canvas into technical specifications, interactive booking,
          and customer proof with zero background seam.
        </p>
      </section>
    </main>
  );
}
