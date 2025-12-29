const pptxgen = require("pptxgenjs");

const pptx = new pptxgen();
pptx.author = "Perception Intel";
pptx.layout = "LAYOUT_WIDE";

function titleSlide() {
  const s = pptx.addSlide();
  s.addText("Perception Intel", { x:0.7, y:1.2, w:12, h:0.8, fontFace:"Aptos Display", fontSize:48, bold:true, color:"FFFFFF" });
  s.addText("Perception Intelligence: measure belief vs reality, at scale.", { x:0.7, y:2.1, w:12, h:0.5, fontFace:"Aptos", fontSize:20, color:"D0D0D0" });
  s.background = { color: "0B0D12" };
  s.addText("Investor-safe overview (non-manipulative, bounded monitoring)", { x:0.7, y:6.7, w:12, h:0.4, fontFace:"Aptos", fontSize:14, color:"9AA3B2" });
}

function slideHeader(s, t, sub) {
  s.background = { color: "0B0D12" };
  s.addText(t, { x:0.7, y:0.4, w:12, h:0.5, fontFace:"Aptos Display", fontSize:28, bold:true, color:"FFFFFF" });
  if (sub) s.addText(sub, { x:0.7, y:1.0, w:12, h:0.4, fontFace:"Aptos", fontSize:14, color:"B7C0CF" });
}

function bullets(s, x, y, w, items) {
  let yy = y;
  for (const it of items) {
    s.addText("• " + it, { x, y:yy, w, h:0.35, fontFace:"Aptos", fontSize:16, color:"E7EAF0" });
    yy += 0.42;
  }
}

titleSlide();

// Problem
{
  const s = pptx.addSlide();
  slideHeader(s, "Problem", "Public perception moves faster than policy reality.");
  bullets(s, 0.9, 1.6, 12, [
    "Tourism, government, and regulated industries face viral misconceptions that become ‘truth’ through repetition.",
    "Traditional monitoring = keyword counts + sentiment. It does not measure belief dynamics or factual divergence.",
    "Teams discover narratives late, respond manually, and cannot quantify impact or risk."
  ]);
}

// Solution
{
  const s = pptx.addSlide();
  slideHeader(s, "Solution", "A bounded sensor network + verification + math.");
  bullets(s, 0.9, 1.6, 12, [
    "Ingest high-influence public content from configured platforms (bounded, rate-limited).",
    "Extract claims, canonicalize variants, and verify against curated ground truth using NLI classification.",
    "Compute GapScore: influence-weighted belief mass integrated over time (Riemann sum) + growth + reach."
  ]);
}

// Product
{
  const s = pptx.addSlide();
  slideHeader(s, "Product", "Dashboard + alerts + audit trails.");
  bullets(s, 0.9, 1.6, 12, [
    "Top Misconceptions: ranked by GapScore (harm × belief × growth × reach × truth penalty).",
    "Contradictions & Pending Actions: what requires clarification, not ‘spin’.",
    "Traceability: every score links to documents, claims, facts, and model outputs."
  ]);
}

// Why Now
{
  const s = pptx.addSlide();
  slideHeader(s, "Why now", "Video-first platforms changed the game.");
  bullets(s, 0.9, 1.6, 12, [
    "TikTok/Instagram narratives live in audio + overlays, not captions.",
    "Multi-modal extraction (ASR + OCR + link expansion) is now cheap enough to run continuously.",
    "Organizations need defendable measurement, not opinion wars."
  ]);
}

// Differentiation
{
  const s = pptx.addSlide();
  slideHeader(s, "Differentiation", "Not sentiment. Not scraping the whole internet.");
  bullets(s, 0.9, 1.6, 12, [
    "Evidence-based NLI: entail/contradict/neutral against verified facts (reduces hallucinated ‘truth’).",
    "Mathematical scoring: integrates belief exposure over time; detects acceleration early.",
    "Governance-ready: bounded ingestion, budgets, audit logs, and human review hooks."
  ]);
}

// Market / customers
{
  const s = pptx.addSlide();
  slideHeader(s, "Initial customers", "High-stakes perception environments.");
  bullets(s, 0.9, 1.6, 12, [
    "Tourism authorities & city/state brands",
    "Regulated consumer industries (travel, health, finance) needing compliance-safe messaging",
    "Public agencies monitoring misinformation about rules, safety, or access"
  ]);
}

// Business model
{
  const s = pptx.addSlide();
  slideHeader(s, "Business model", "SaaS + enterprise.");
  bullets(s, 0.9, 1.6, 12, [
    "Per-entity monthly subscription (data budgets + dashboards + alerts)",
    "Enterprise tier: custom connectors, SSO, on-prem, advanced governance and reporting",
    "Services add-on: ground truth curation + incident response playbooks"
  ]);
}

// Go-to-market
{
  const s = pptx.addSlide();
  slideHeader(s, "Go-to-market", "Start with a measurable pilot.");
  bullets(s, 0.9, 1.6, 12, [
    "Pick 1–2 entities, configure sources + ground truth, run for 30 days.",
    "Deliver weekly ‘Misconception Ledger’: top gaps, evidence, recommended clarifications.",
    "Expand connectors and geographies after proving reduction in response time and risk."
  ]);
}

// Roadmap
{
  const s = pptx.addSlide();
  slideHeader(s, "Roadmap", "From MVP to production.");
  bullets(s, 0.9, 1.6, 12, [
    "Phase 1: Text + RSS/News + Reddit + X (bounded).",
    "Phase 2: Multi-modal: OCR/ASR for TikTok/IG + YouTube transcripts.",
    "Phase 3: Intervention workflows: templated responses, approvals, A/B measurement, and reporting."
  ]);
}

// Safety & compliance
{
  const s = pptx.addSlide();
  slideHeader(s, "Safety & compliance", "Investor-safe by design.");
  bullets(s, 0.9, 1.6, 12, [
    "No unbounded scraping. Only configured sources and budgets per entity.",
    "No autonomous persuasion. The system detects gaps; humans decide messaging.",
    "Auditability: data lineage from score → claim → document → evidence."
  ]);
}

pptx.writeFile({ fileName: "Perception_Intel_Pitch_Deck.pptx" });
