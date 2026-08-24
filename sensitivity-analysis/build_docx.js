// Builds the sensitivity analysis report as a Word document.
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle,
  ImageRun, PageOrientation, TabStopType,
} = require("docx");

const INK = "1A1915";
const MUTED = "57544B";
const ACCENT = "1C5CAB";
const HEADSHADE = "EFEDE6";
const NOTESHADE = "F2F5FA";

// US Letter, 1 inch margins => content width 6.5in = 9360 DXA
const CONTENT = 9360;

const NONE = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const HAIR = { style: BorderStyle.SINGLE, size: 4, color: "D8D5CC" };

function txt(text, opts = {}) {
  return new TextRun({
    text,
    font: opts.mono ? "Consolas" : "Calibri",
    size: opts.size || 21,
    bold: opts.bold || false,
    italics: opts.italics || false,
    color: opts.color || INK,
    superScript: opts.sup || false,
    subScript: opts.sub || false,
  });
}

function para(runs, opts = {}) {
  return new Paragraph({
    children: Array.isArray(runs) ? runs : [runs],
    spacing: { before: opts.before ?? 0, after: opts.after ?? 140, line: opts.line ?? 276 },
    alignment: opts.align,
    heading: opts.heading,
    keepNext: opts.keepNext || false,
  });
}

function body(text, opts = {}) {
  return para(txt(text, opts), { after: 160, ...opts });
}

function h1(text) {
  return new Paragraph({
    children: [new TextRun({ text, font: "Calibri", size: 32, bold: true, color: INK })],
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 360, after: 120 },
    keepNext: true,
  });
}

function eyebrow(text) {
  return new Paragraph({
    children: [new TextRun({ text, font: "Consolas", size: 16, bold: true, color: ACCENT, characterSpacing: 20 })],
    spacing: { before: 300, after: 40 },
    keepNext: true,
  });
}

function caption(text) {
  return new Paragraph({
    children: [new TextRun({ text, font: "Calibri", size: 18, italics: true, color: MUTED })],
    spacing: { before: 60, after: 220, line: 240 },
  });
}

// ---- tables -------------------------------------------------------------
function cellPara(text, opts = {}) {
  return new Paragraph({
    children: [new TextRun({
      text,
      font: opts.mono ? "Consolas" : "Calibri",
      size: opts.size || 19,
      bold: opts.bold || false,
      color: opts.color || INK,
    })],
    alignment: opts.align,
    spacing: { before: 40, after: 40, line: 240 },
  });
}

function table(colWidths, header, rows, aligns) {
  const total = colWidths.reduce((a, b) => a + b, 0);
  const scaled = colWidths.map((w) => Math.round((w / total) * CONTENT));
  // fix rounding drift so widths sum exactly to CONTENT
  scaled[scaled.length - 1] += CONTENT - scaled.reduce((a, b) => a + b, 0);

  const mkRow = (cells, isHeader) =>
    new TableRow({
      tableHeader: isHeader,
      children: cells.map((c, i) =>
        new TableCell({
          width: { size: scaled[i], type: WidthType.DXA },
          shading: isHeader
            ? { type: ShadingType.CLEAR, fill: HEADSHADE, color: "auto" }
            : undefined,
          margins: { top: 60, bottom: 60, left: 110, right: 110 },
          borders: { top: HAIR, bottom: HAIR, left: NONE, right: NONE },
          children: [cellPara(c, {
            bold: isHeader,
            size: isHeader ? 18 : 19,
            color: isHeader ? MUTED : INK,
            mono: !isHeader && aligns && aligns[i] === "r",
            align: aligns && aligns[i] === "r" ? AlignmentType.RIGHT : AlignmentType.LEFT,
          })],
        })
      ),
    });

  return new Table({
    columnWidths: scaled,
    width: { size: CONTENT, type: WidthType.DXA },
    rows: [mkRow(header, true), ...rows.map((r) => mkRow(r, false))],
  });
}

function note(tag, text) {
  return new Table({
    columnWidths: [CONTENT],
    width: { size: CONTENT, type: WidthType.DXA },
    rows: [new TableRow({
      children: [new TableCell({
        width: { size: CONTENT, type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: NOTESHADE, color: "auto" },
        margins: { top: 160, bottom: 160, left: 200, right: 200 },
        borders: {
          top: NONE, bottom: NONE, right: NONE,
          left: { style: BorderStyle.SINGLE, size: 18, color: ACCENT },
        },
        children: [
          new Paragraph({
            children: [new TextRun({ text: tag, font: "Consolas", size: 16, bold: true, color: ACCENT })],
            spacing: { after: 60 },
          }),
          new Paragraph({
            children: [new TextRun({ text, font: "Calibri", size: 20, color: INK })],
            spacing: { after: 0, line: 276 },
          }),
        ],
      })],
    })],
  });
}

function figure(path, widthIn, aspect) {
  const w = widthIn * 96;
  return new Paragraph({
    children: [new ImageRun({
      type: "png",
      data: fs.readFileSync(path),
      transformation: { width: Math.round(w), height: Math.round(w / aspect) },
    })],
    alignment: AlignmentType.CENTER,
    spacing: { before: 160, after: 60 },
  });
}

// ---- content ------------------------------------------------------------
const children = [];

children.push(new Paragraph({
  children: [new TextRun({ text: "SENSITIVITY ANALYSIS  ·  RUN 23 AUGUST 2026", font: "Consolas", size: 16, bold: true, color: ACCENT, characterSpacing: 24 })],
  spacing: { after: 100 },
}));
children.push(new Paragraph({
  children: [new TextRun({ text: "The balance score keeps its sign everywhere the specification looks", font: "Calibri", size: 40, bold: true, color: INK })],
  spacing: { after: 140, line: 300 },
}));
children.push(body(
  "Full run of the internal specification for the enforcement–circumvention balance score, with the author’s clarifications applied. E10 is dropped from the r × a model, adoptability enters as a sampled variable, and the evidence discussion is keyed to the consolidated update memo of 22 August 2026.",
  { color: MUTED, size: 22 }
));
children.push(new Paragraph({
  children: [new TextRun({ text: "Paper: Impact of Advanced AI Agents on the Enforcement–Circumvention Balance in Export Controls. Reproduction code in sensitivity-analysis/sensitivity.py on branch claude/export-controls-sensitivity-5kbcem, raw output in results.json.", font: "Calibri", size: 18, color: MUTED })],
  spacing: { after: 260, line: 260 },
  border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "D8D5CC", space: 8 } },
}));

// headline numbers
children.push(table(
  [2600, 1400, 1400, 1400, 1400],
  ["", "B central", "MC mean", "5–95 range", "Pr(B > 0)"],
  [
    ["Relaxability only", "+0.062", "+0.067", "+0.009 to +0.125", "97.2%"],
    ["r × a, E10 dropped", "+0.225", "+0.227", "+0.157 to +0.298", "100.0%"],
  ],
  ["l", "r", "r", "r", "r"]
));
children.push(caption("Headline results. All eighteen figures in the specification’s tables reproduce exactly."));

// 1
children.push(eyebrow("§ 1  ·  SPEC 5.1"));
children.push(h1("Baseline reproduction"));
children.push(body("Every figure in the specification’s section 5.1 table reproduces exactly, as do the breakeven thresholds in 5.2 and the FedRAMP variant in 5.3. The strict, central and generous readings all leave the score positive in both models, and bringing adoptability in roughly triples the central value, which remains the largest modelling choice in the document."));
children.push(table(
  [2400, 1400, 1300, 1300, 1300, 1500],
  ["Model", "Scenario", "R_enf", "R_circ", "B", "Against spec"],
  [
    ["Relaxability only", "strict", "0.385", "0.409", "+0.024", "match"],
    ["Relaxability only", "central", "0.404", "0.466", "+0.062", "match"],
    ["Relaxability only", "generous", "0.548", "0.657", "+0.109", "match"],
    ["r × a, E10 dropped", "strict", "0.104", "0.307", "+0.203", "match"],
    ["r × a, E10 dropped", "central", "0.193", "0.418", "+0.225", "match"],
    ["r × a, E10 dropped", "generous", "0.391", "0.657", "+0.266", "match"],
  ],
  ["l", "l", "r", "r", "r", "l"]
));
children.push(caption("Balance score at the audited parameter values, both models, three scenario readings."));
children.push(note(
  "DISCREPANCY FOUND IN THE SPEC’S OWN PREVIEW",
  "The spec’s Monte Carlo preview for the r × a model reports 49 parameters and a mean of +0.237 with a 5–95 range of [+0.169, +0.306], but the stated rules give 47 parameters once E10 comes out. Re-running with E10 deliberately left in reproduces the preview to three decimals, so the preview script kept E10 in the r × a model in contradiction of the spec’s own double-counting rule. The corrected run gives a mean of +0.227 on [+0.157, +0.298], with the probability of a positive score still indistinguishable from one, so nothing about the conclusion moves, but the appendix should quote the corrected numbers rather than the preview."
));
children.push(para(txt(" "), { after: 100 }));
children.push(body("A second point bears on keeping E10 in the relaxability-only model. If E10 is removed from both models rather than only from the r × a model, the strict scenario of the relaxability-only model goes marginally negative, B = −0.008, because E10 is the one gated enforcement constraint whose central relaxability is nonzero while its removal raises the enforcement average. The spec’s placement rule is therefore what keeps the strict r-only case positive, and the appendix should say so before quoting any Bₐ figure, as the spec already directs."));

// 2
children.push(eyebrow("§ 2  ·  SPEC 5.4.1"));
children.push(h1("Uniform Monte Carlo, N = 200,000 per model"));
children.push(table(
  [2600, 800, 1200, 1200, 1200, 1200, 1160],
  ["Model", "D", "Mean", "Median", "5th pct", "95th pct", "Pr(B > 0)"],
  [
    ["Relaxability only", "38", "+0.067", "+0.067", "+0.009", "+0.125", "97.2%"],
    ["r × a, E10 dropped", "47", "+0.227", "+0.227", "+0.157", "+0.298", "100.0%"],
  ],
  ["l", "r", "r", "r", "r", "r", "r"]
));
children.push(caption("All weights, relaxability scores and adoptability scores drawn uniformly over their strict-to-generous ranges."));
children.push(figure("mc_distributions.png", 6.4, 2.238));
children.push(caption("Figure 1. The relaxability-only run matches the spec’s preview to three decimals. The r × a distribution sits entirely right of zero, and the 2.8 percent of r-only draws that cross zero all require simultaneously strict circumvention scores and generous enforcement scores."));

// 3
children.push(eyebrow("§ 3  ·  SPEC 5.2"));
children.push(h1("Breakeven thresholds"));
children.push(body("Each entry is the value one parameter would need to drive B to zero with everything else at central. The score is monotone in any single relaxability score, so a root in [0, 1] is exact. The spec’s claims all verify. Flipping the sign in the r-only model means calling physical inspection or legal authority about half informational, which would take a change in the law rather than better AI, or dropping one of the three pivotal circumvention parameters below 0.30. In the r × a model no single parameter flips the sign at any value in [0, 1]."));
children.push(table(
  [3200, 1400, 1700, 1700, 1360],
  ["Parameter", "Central r", "Breakeven, r only", "Breakeven, r × a", "Gap"],
  [
    ["E5 Physical inspection", "0.00", "0.538", "none", "0.538"],
    ["E6 Legal authority", "0.00", "0.538", "none", "0.538"],
    ["E7 Jurisdictional barriers", "0.00", "0.538", "none", "0.538"],
    ["E8 Post-export visibility", "0.50", "none", "none", "—"],
    ["E9 Interagency coordination", "0.00", "0.807", "none", "0.807"],
    ["C1 Documentation coherence", "0.75", "0.295", "none", "0.455"],
    ["C2 Multi-step coordination", "0.75", "0.295", "none", "0.455"],
    ["C3 Shell company creation", "0.75", "0.295", "none", "0.455"],
    ["C6 Counter-detection", "0.75", "0.067", "none", "0.683"],
  ],
  ["l", "r", "r", "r", "r"]
));
children.push(caption("Breakeven values of r, all else central. “None” means no root exists in [0, 1]."));
children.push(body("The FedRAMP variant of spec 5.3 also reproduces. Setting enforcement adoptability to 0.75 on the informational constraints gives Rₐ_enf = 0.312 and Bₐ = +0.105, so procurement reform cuts the balance score by more than half without flipping it, which is the paper’s recommendation on compressing procurement timelines stated in numbers."));

// 4
children.push(eyebrow("§ 4  ·  SPEC 5.4.2–3"));
children.push(h1("Sobol indices, Saltelli sampling"));
children.push(body("The relaxability-only problem runs 38 parameters over 159,744 evaluations at N = 2048 and the r × a problem 47 parameters over 196,608. Interaction shares are negligible everywhere, the largest absolute difference between total-effect and first-order indices is about 0.003, so the balance score behaves additively over these ranges and first-order effects tell the whole story."));
children.push(figure("tornado.png", 6.4, 2.48));
children.push(caption("Figure 2. Both conditions the spec sets for the conclusion pass. The gated constraints E5, E6, E7, C4 and C5 stay low despite their high weights, with a maximum total-effect index of 0.073 in the r-only model and 0.050 in the r × a model against leading values of 0.293 and 0.171, so the sign comes from how the constraints were classified rather than how they were weighted. The breakeven gaps for the pivotal parameters all sit above 0.4."));
children.push(note(
  "THE FINDING WORTH A SENTENCE IN THE PAPER",
  "In the r-only model the variance of B is dominated by C2, whose range is wide because the strict and central readings of the coordination evidence disagree. In the r × a model the two largest drivers are the adoptability of E1 and E2, the enforcement side’s data and entity-resolution constraints. Once adoptability is in the model, the conclusion depends most on how quickly enforcement can deploy what AI already makes possible, which is the same lever the FedRAMP variant moves and the same margin the update memo’s item 31 shows narrowing as BIS scales up."
));

// 5
children.push(eyebrow("§ 5  ·  UPDATE MEMO"));
children.push(h1("Memo-informed robustness variants"));
children.push(body("The audited scores were fixed before the consolidated update memo of 22 August 2026 verified several changes in the evidence base, so these variants re-run the central point with one-step re-scores keyed to memo item numbers. They are exploratory rather than replacements for the audited scores."));
children.push(table(
  [2500, 4000, 1430, 1430],
  ["Variant", "Memo basis", "B, r only", "Bₐ, r × a"],
  [
    ["Baseline, central", "—", "+0.062", "+0.225"],
    ["V1 · C2 r to 1.00", "Items 15–16. SWE-bench Pro “below 25%” now wrong, frontier near 80%", "+0.096", "+0.250"],
    ["V2 · C1 r to 1.00", "Items 23, 38, 39. Agent incidents supply the missing class (b)-adjacent evidence", "+0.096", "+0.259"],
    ["V3 · Enforcement a up 0.25", "Item 31. BIS FY2027 overhaul, $450M and 1,077 positions", "+0.062", "+0.121"],
    ["V4 · E6 r to 0.25", "Item 39. Agent-driven forensic assembly at Hugging Face", "+0.033", "+0.194"],
    ["V5 · C2, C3 r to 1.00", "Items 14, 18. METR prediction verified, OSWorld at or above human baseline", "+0.130", "+0.285"],
    ["V6 · Enforcement a up 0.25, C2 and C3 r down 0.25", "Items 31 and 19 combined, adversarial", "−0.006", "+0.061"],
  ],
  ["l", "l", "r", "r"]
));
children.push(caption("Central-point balance scores under memo-supported re-scorings."));
children.push(body("The memo’s verified updates mostly push the score up rather than down, because the stale counter-evidence the spec relied on for its strict readings of C2 was holding the circumvention side down, so correcting it strengthens the conclusion. The one genuine pressure point is V6, which combines the enforcement scaling of item 31 with the reward-hacking discount of item 19 applied to the benchmark-dependent circumvention scores, and under that combination the relaxability-only score goes marginally negative while the r × a score stays positive at +0.061. This is the closest any memo-supported re-scoring comes to flipping the sign, and it says the r-only conclusion rests on the benchmark evidence for C2 and C3 surviving the reward-hacking critique, which is exactly why the spec’s instruction to place the item 19 caveat before the benchmark numbers rather than after them is the right ordering."));

// 6
children.push(eyebrow("§ 6"));
children.push(h1("What goes in the paper"));
children.push(body("The prediction the paper can now report as tested is that the sign of the balance score survives every perturbation the specification defines. It holds across all six scenario cells, across 200,000 uniform draws per model, and against every single-parameter excursion in the r × a model. What the analysis adds beyond confirmation is a ranking of what the conclusion actually depends on, and the answer differs by model in a way the paper can use. The r-only conclusion leans on the coordination evidence behind C2, which the update memo both strengthens through the corrected SWE-bench and METR figures of items 14 through 16 and qualifies through the reward-hacking findings of item 19. The r × a conclusion leans on enforcement adoptability, which connects the quantitative result to the paper’s own policy recommendation, since the FedRAMP variant and the memo’s item 31 describe the same lever, and the model says that lever cuts the balance score by more than half without reversing it."));

// method footer
children.push(new Paragraph({
  children: [new TextRun({ text: "Method", font: "Calibri", size: 18, bold: true, color: MUTED })],
  spacing: { before: 400, after: 60 },
  border: { top: { style: BorderStyle.SINGLE, size: 6, color: "D8D5CC", space: 10 } },
}));
children.push(new Paragraph({
  children: [new TextRun({ text: "Uniform Monte Carlo at N = 200,000 per model, Sobol indices via Saltelli sampling at N = 2048 with second-order terms, breakevens by bisection on monotone single-parameter sweeps. Adoptability multiplies relaxability only on informational constraints, per the spec. Reproduction: sensitivity-analysis/sensitivity.py and figures.py on branch claude/export-controls-sensitivity-5kbcem of anetbose/anetbose.github.io, raw output in results.json.", font: "Calibri", size: 17, color: MUTED })],
  spacing: { after: 0, line: 240 },
}));

const doc = new Document({
  creator: "Ananya Bose",
  title: "Balance Score Sensitivity Analysis",
  description: "Monte Carlo and Sobol sensitivity results for the enforcement-circumvention balance score",
  styles: { default: { document: { run: { font: "Calibri", size: 21, color: INK } } } },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840, orientation: PageOrientation.PORTRAIT },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
      },
    },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync("Balance-Score-Sensitivity-Analysis.docx", buf);
  console.log("wrote Balance-Score-Sensitivity-Analysis.docx", buf.length, "bytes");
});
