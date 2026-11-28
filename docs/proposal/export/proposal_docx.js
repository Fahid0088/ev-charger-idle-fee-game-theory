// Build docs/proposal/proposal.docx (one page) in the same style and palette as the report:
// thin-thick page border with brown stripes, university line, Cambria numbered + underlined headings,
// justified Calibri text, brown table headers. Team names come from docs/report/export/cover.json.
// Setup once: npm install docx@9.  Run (in docs/proposal): node export/proposal_docx.js proposal.docx
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, AlignmentType,
  LevelFormat, ImageRun, Header, UnderlineType, PageBorderDisplay, PageBorderOffsetFrom, HorizontalPositionRelativeFrom,
  VerticalPositionRelativeFrom, TextWrappingType,
} = require("docx");

const out = process.argv[2];
const reportExport = path.join(__dirname, "..", "..", "report", "export");
const cover = JSON.parse(fs.readFileSync(path.join(reportExport, "cover.json"), "utf8"));
// The project palette (same values as config.PALETTE)
const C = { text: "1E0A04", heading: "351808", accent: "4E2D1C", strong: "604030", mid: "6E4331",
  tint25: "DBD0CC", tint05: "F8F5F4", white: "FFFFFF" };
const BODY = "Calibri", SERIF = "Cambria", SIZE = 21;            // 10.5 pt still keeps the proposal on one page
const EMU = 914400;
let section = 0;

const t = (text, o = {}) => new TextRun({ text, ...o });
const b = (text) => new TextRun({ text, bold: true });
const h = (text) => { section += 1; return new Paragraph({ spacing: { before: 120, after: 30 }, keepNext: true,
  children: [t(`${section}. ${text}`, { font: SERIF, size: 23, bold: true, color: C.heading,
    underline: { type: UnderlineType.SINGLE, color: C.strong } })] }); };
const p = (runs, after = 50) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after },
  children: runs.map(r => (typeof r === "string" ? t(r) : r)) });
const bullet = (runs) => new Paragraph({ numbering: { reference: "dots", level: 0 }, alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 10 }, children: runs.map(r => (typeof r === "string" ? t(r) : r)) });
const num = (runs) => new Paragraph({ numbering: { reference: "nums", level: 0 }, alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 20 }, children: runs.map(r => (typeof r === "string" ? t(r) : r)) });

const cellBorder = { style: BorderStyle.SINGLE, size: 4, color: C.tint25 };
function table(widths, rows) {
  return new Table({
    width: { size: widths.reduce((a, c) => a + c, 0), type: WidthType.DXA }, columnWidths: widths,
    rows: rows.map((cells, i) => new TableRow({ children: cells.map((text, j) => new TableCell({
      width: { size: widths[j], type: WidthType.DXA }, borders: { top: cellBorder, bottom: cellBorder, left: cellBorder, right: cellBorder },
      shading: i === 0 ? { fill: C.accent, type: ShadingType.CLEAR, color: "auto" }
        : (i % 2 === 0 ? { fill: C.tint05, type: ShadingType.CLEAR, color: "auto" } : undefined),
      margins: { top: 15, bottom: 15, left: 80, right: 80 },
      children: [new Paragraph({ spacing: { after: 0, line: 240 },
        children: [t(text, { size: 18, bold: i === 0 ? true : undefined, color: i === 0 ? C.white : C.text })] })],
    })) })),
  });
}

function stripe(xIn, yIn) {
  return new ImageRun({ type: "png", data: fs.readFileSync(path.join(reportExport, "stripes.png")),
    transformation: { width: 40, height: 121 },
    floating: { horizontalPosition: { relative: HorizontalPositionRelativeFrom.PAGE, offset: Math.round(xIn * EMU) },
      verticalPosition: { relative: VerticalPositionRelativeFrom.PAGE, offset: Math.round(yIn * EMU) },
      allowOverlap: true, wrap: { type: TextWrappingType.NONE } } });
}

const pageBorder = (style) => ({ style, size: 24, color: C.text, space: 24 });
const doc = new Document({
  styles: { default: { document: { run: { font: BODY, size: SIZE, color: C.text }, paragraph: { spacing: { line: 252 } } } } },
  numbering: { config: [
    { reference: "dots", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 340, hanging: 220 } } } }] },
    { reference: "nums", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 340, hanging: 260 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 980, bottom: 860, left: 1080, right: 1080 },
      borders: { pageBorderTop: pageBorder(BorderStyle.THIN_THICK_MEDIUM_GAP), pageBorderLeft: pageBorder(BorderStyle.THIN_THICK_MEDIUM_GAP),
        pageBorderBottom: pageBorder(BorderStyle.THICK_THIN_MEDIUM_GAP), pageBorderRight: pageBorder(BorderStyle.THICK_THIN_MEDIUM_GAP),
        pageBorders: { display: PageBorderDisplay.ALL_PAGES, offsetFrom: PageBorderOffsetFrom.PAGE } } } },
    headers: { default: new Header({ children: [new Paragraph({ children: [stripe(0.06, 4.6), stripe(7.79, 1.3)] })] }) },
    children: [
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 },
        children: [t(cover.university.join(" "), { font: SERIF, size: 20, color: C.mid })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40, after: 20 },
        children: [t("Project Proposal: Fair Access to Shared EV Chargers", { font: SERIF, size: 32, bold: true, color: C.heading })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 },
        border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: C.strong, space: 4 } },
        children: [t(`${cover.course}  ·  ${cover.members.join(", ")}  ·  ${cover.instructor}  ·  5 November 2026`,
          { size: 17, color: C.strong })] }),

      h("Research question"),
      p([b("Does an idle penalty reduce waiting at shared EV chargers, and how does it affect drivers with different needs?")]),

      h("Motivation"),
      p(["A car left plugged in after charging blocks the charger, so the next driver waits. Networks use idle fees against this [1]. A fee that helps the average driver may still harm some drivers, so we measure it by type."]),

      h("Game"),
      bullet([b("Players: "), "40 recurring drivers."]),
      bullet([b("Private types: "), "Urgent (prior 0.30) and Flexible."]),
      bullet([b("Action: "), "after a full charge, each driver picks Release, Hold 1 or Hold 2."]),
      bullet([b("Utility: "), "v·kWh − w·waiting + h·idle − F·idle."]),
      p(["Holding helps the holder but makes others wait. This externality has a prisoner’s-dilemma structure."]),

      h("Method"),
      num([b("Simulator: "), "6 chargers, 16 half-hour slots, first come first served, the four supplied driver rules (release, hold, reciprocal, fee-aware). It must reproduce the supplied mini case exactly (waiting 4 / utility 25; with a hold, 6 / 23)."]),
      num([b("Experiments: "), "P0 (no fee) vs P1 (2 points per idle slot) × 3 demand levels × 5 seeds = ", b("30 runs"), " of 60 days, plus ", b("10 limit-check runs"), " where every driver holds. We compare matching seeds first, then report the mean change and the range."]),
      num([b("Game-theory analysis: "), "written examples with checked arithmetic: normal and extensive form; perfect and imperfect information and recall; mixed vs behavioral strategies; finite and infinite repetition (the discount threshold); a Bayesian equilibrium check; an evolutionary graph."]),

      h("Input checks (done)"),
      p(["The supplied files and five seeds pass all 8 checks: 4,320 requests over 60 days, valid slots, 40 drivers, correct weights, six chargers, fees 0 and 2. Medium demand uses about 100% of daily capacity; high uses 151%."]),

      h("Outputs"),
      p(["Visit-level CSV files, settings and summaries as CSV/JSON; a simple local results screen; the evolutionary graph; a 6–8 page report and a demonstration."]),

      h("Plan"),
      table([900, 4900, 3946], [
        ["Week", "Work", "Checkpoint"],
        ["1", "Data, game definition, examples", "Proposal and input checks"],
        ["2", "Queue, policies, driver rules", "Mini case passes"],
        ["3", "Repeated, Bayesian, evolutionary; 40 runs", "Calculations, graph, results"],
        ["4", "Results screen, report, demo", "Final app and presentation"],
      ]),

      h("Risks"),
      p(["Synthetic data and five seeds describe effects but prove nothing about a real campus. A fee cannot change the fixed Hold rule; the limit check measures this."]),

      h("Roles"),
      table([2600, 7146], [
        ["Member", "Main responsibility"],
        ["Fahid Imran (23i-0061)", "Simulator and checks"],
        ["Adam Afridi (23i-0055)", "Experiments and comparison"],
        ["Hanzlah Hassan (23i-0085)", "Game-theory calculations"],
        ["All three", "Results screen, report and demo"],
      ]),

      new Paragraph({ spacing: { before: 90 }, border: { top: { style: BorderStyle.SINGLE, size: 4, color: C.tint25, space: 4 } },
        children: [t("[1] Electrify America, Charging FAQ (idle fees).   [2] Shoham & Leyton-Brown, Multiagent Systems: Algorithmic, Game-Theoretic, and Logical Foundations.", { size: 16, color: C.strong })] }),
    ],
  }],
});

Packer.toBuffer(doc).then(buf => { fs.writeFileSync(out, buf); console.log("saved ->", out); });
