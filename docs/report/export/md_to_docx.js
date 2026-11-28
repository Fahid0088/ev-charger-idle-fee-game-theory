// Export docs/report/report.md to report.docx in the style of the student's reference document:
// framed cover page, Contents page (Word TOC field), thin-thick page border, brown edge stripes, Cambria headings,
// justified Calibri body text, brown table headers, page number at the bottom left.
// Small Markdown subset: ## / ### headings, paragraphs, **bold** *italic* `code`, > quotes, lists, tables, images,
// <!-- pagebreak -->. Setup once: npm install docx@9.  Run (in docs/report): node export/md_to_docx.js report.md report.docx
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, AlignmentType,
  LevelFormat, ImageRun, PageBreak, Header, Footer, PageNumber, HeadingLevel, TableOfContents, UnderlineType,
  PageBorderDisplay, PageBorderOffsetFrom, HorizontalPositionRelativeFrom, VerticalPositionRelativeFrom, TextWrappingType,
} = require("docx");

const [input, output] = process.argv.slice(2);
const baseDir = path.dirname(path.resolve(input));
const exportDir = __dirname;
// The project palette (same values as config.PALETTE)
const C = { text: "1E0A04", heading: "351808", accent: "4E2D1C", strong: "604030", mid: "6E4331",
  tint45: "BEAAA2", tint25: "DBD0CC", tint05: "F8F5F4", white: "FFFFFF" };
const BODY = "Calibri", SERIF = "Cambria", SIZE = 22;          // 11 pt body
const MARGIN = { top: 1440, bottom: 1300, left: 1080, right: 1080 };
const PAGE_PX = 640;                                            // usable text width in pixels (96 dpi)
const EMU = 914400;                                             // EMUs per inch
let maxImage = PAGE_PX;

function runs(text, base = {}) {
  // **bold**, *italic*, `code`; links stay plain text
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), font: "Consolas", ...base, size: 19 }));
    else out.push(new TextRun({ text: t.slice(1, -1), italics: true, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

function png(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), data: b };
}

function image(alt, src) {
  const { w, h, data } = png(path.join(baseDir, src));
  const width = Math.min(maxImage, w);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 40 },
      children: [new ImageRun({ type: "png", data, transformation: { width, height: Math.round(width * h / w) } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
      children: runs(alt, { size: 18, italics: true, color: C.strong }) }),
  ];
}

function floating(file, widthIn, heightIn, xIn, yIn, behind) {
  // An image placed at a fixed spot on the page (cover background, edge stripes)
  return new ImageRun({ type: "png", data: fs.readFileSync(path.join(exportDir, file)),
    transformation: { width: Math.round(widthIn * 96), height: Math.round(heightIn * 96) },
    floating: { horizontalPosition: { relative: HorizontalPositionRelativeFrom.PAGE, offset: Math.round(xIn * EMU) },
      verticalPosition: { relative: VerticalPositionRelativeFrom.PAGE, offset: Math.round(yIn * EMU) },
      behindDocument: behind, allowOverlap: true, wrap: { type: TextWrappingType.NONE } } });
}

const cellBorder = { style: BorderStyle.SINGLE, size: 4, color: C.tint25 };
function table(lines) {
  const rows = lines.filter((l, i) => i !== 1).map(l => l.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim()));
  const cols = rows[0].length, width = 9746;
  const size = cols >= 8 ? 16 : 18;
  // column width follows the longest text in the column (between 4 and 34 characters)
  const chars = rows[0].map((_, j) => Math.min(34, Math.max(4, ...rows.map(r => (r[j] || "").replace(/\*\*/g, "").length))));
  const total = chars.reduce((a, b) => a + b, 0);
  const widths = chars.map(c => Math.floor(width * c / total));
  return new Table({
    width: { size: width, type: WidthType.DXA }, columnWidths: widths,
    rows: rows.map((cells, i) => new TableRow({ tableHeader: i === 0, cantSplit: true,
      children: cells.map((text, j) => new TableCell({
        width: { size: widths[j], type: WidthType.DXA },
        borders: { top: cellBorder, bottom: cellBorder, left: cellBorder, right: cellBorder },
        shading: i === 0 ? { fill: C.accent, type: ShadingType.CLEAR, color: "auto" }
          : (i % 2 === 0 ? { fill: C.tint05, type: ShadingType.CLEAR, color: "auto" } : undefined),
        margins: { top: 30, bottom: 30, left: 80, right: 80 },
        children: [new Paragraph({ spacing: { after: 0, line: 240 },
          children: runs(text, { size, bold: i === 0 ? true : undefined, color: i === 0 ? C.white : C.text }) })],
      })),
    })),
  });
}

let listInstance = 0;
function convert(md) {
  const all = md.replace(/\r/g, "").split("\n");
  const lines = all.slice(all.findIndex(l => l.startsWith("## ")));     // the title block becomes the cover page
  const out = [];
  let i = 0, inNumbered = false;
  while (i < lines.length) {
    const line = lines[i];
    if (!/^\s*\d+\.\s/.test(line) && line.trim() !== "") inNumbered = false;
    if (line.trim() === "" || line.trim() === "---") { i++; continue; }
    if (line.trim() === "<!-- pagebreak -->") { out.push(new Paragraph({ children: [new PageBreak()] })); i++; continue; }
    let m;
    if ((m = line.match(/^(#{2,3})\s+(.*)$/))) {
      const level = m[1].length === 2 ? HeadingLevel.HEADING_1 : HeadingLevel.HEADING_2;
      if (m[2].startsWith("Appendix")) maxImage = 430;
      out.push(new Paragraph({ heading: level, children: [new TextRun(m[2].replace(/\*\*/g, ""))] })); i++; continue;
    }
    if ((m = line.match(/^!\[(.*)\]\((.*)\)$/))) { out.push(...image(m[1], m[2])); i++; continue; }
    if (line.trim().startsWith("|")) {
      const block = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) block.push(lines[i++]);
      out.push(table(block), new Paragraph({ spacing: { after: 80 }, children: [] })); continue;
    }
    if (line.startsWith(">")) {
      out.push(new Paragraph({ indent: { left: 360 }, spacing: { before: 80, after: 120 },
        border: { left: { style: BorderStyle.SINGLE, size: 18, color: C.strong, space: 8 } },
        children: runs(line.replace(/^>\s?/, ""), { color: C.heading }) })); i++; continue;
    }
    if ((m = line.match(/^(\s*)[-*]\s+(.*)$/))) {
      out.push(new Paragraph({ numbering: { reference: "dots", level: m[1].length >= 2 ? 1 : 0 },
        alignment: AlignmentType.JUSTIFIED, spacing: { after: 40 }, children: runs(m[2]) })); i++; continue;
    }
    if ((m = line.match(/^(\s*)\d+\.\s+(.*)$/))) {
      if (!inNumbered) { listInstance++; inNumbered = true; }
      out.push(new Paragraph({ numbering: { reference: "nums", level: 0, instance: listInstance },
        alignment: AlignmentType.JUSTIFIED, spacing: { after: 40 }, children: runs(m[2]) })); i++; continue;
    }
    out.push(new Paragraph({ spacing: { after: 120 }, alignment: AlignmentType.JUSTIFIED,
      keepNext: line.startsWith("**Table"), children: runs(line) }));       // a table caption stays with its table
    i++;
  }
  return out;
}

function centered(text, size, options = {}) {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: options.after ?? 60, before: options.before ?? 0 },
    children: [new TextRun({ text, size, font: SERIF, color: options.color ?? C.text, bold: options.bold })] });
}

function coverPage(cover) {
  const logo = png(path.join(exportDir, "logo.png"));
  const members = [];
  for (let k = 0; k < cover.members.length; k += 2) members.push(cover.members.slice(k, k + 2).join("     "));
  return [
    new Paragraph({ children: [floating("cover_bg.png", 8.27, 11.69, 0, 0, true)] }),
    centered(cover.university[0], 36, { color: C.mid, before: 1500, after: 0 }),
    centered(cover.university[1], 36, { color: C.mid, after: 280 }),
    centered(cover.course, 28, { after: 360 }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 360 },
      children: [new ImageRun({ type: "png", data: logo.data, transformation: { width: 128, height: 128 } })] }),
    centered(cover.title, 40, { color: C.heading, bold: true, after: 120 }),
    centered(cover.subtitle, 26, { color: C.mid, after: 600 }),
    ...members.map(line => centered(line, 24, { after: 40 })),
    centered(cover.degree, 30, { before: 560, after: 560 }),
    centered(cover.date, 24, { bold: true, after: 80 }),
    centered(cover.instructor, 26, { after: 0 }),
  ];
}

const pageBorder = (style) => ({ style, size: 24, color: C.text, space: 24 });
const framedPage = { size: { width: 11906, height: 16838 }, margin: MARGIN,
  borders: { pageBorderTop: pageBorder(BorderStyle.THIN_THICK_MEDIUM_GAP), pageBorderLeft: pageBorder(BorderStyle.THIN_THICK_MEDIUM_GAP),
    pageBorderBottom: pageBorder(BorderStyle.THICK_THIN_MEDIUM_GAP), pageBorderRight: pageBorder(BorderStyle.THICK_THIN_MEDIUM_GAP),
    pageBorders: { display: PageBorderDisplay.ALL_PAGES, offsetFrom: PageBorderOffsetFrom.PAGE } } };
const stripesHeader = new Header({ children: [new Paragraph({ children: [
  floating("stripes.png", 0.42, 1.26, 0.06, 4.4, false), floating("stripes.png", 0.42, 1.26, 7.79, 1.35, false)] })] });
const numberFooter = new Footer({ children: [new Paragraph({ alignment: AlignmentType.LEFT, children: [
  new TextRun({ children: ["  ", PageNumber.CURRENT, "  "], bold: true, size: 20, color: C.heading,
    underline: { type: UnderlineType.THICK, color: C.accent } })] })] });

const doc = new Document({
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: BODY, size: SIZE, color: C.text }, paragraph: { spacing: { line: 276 } } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: SERIF, size: 30, bold: true, color: C.heading, underline: { type: UnderlineType.SINGLE, color: C.strong } },
        paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: SERIF, size: 25, bold: true, italics: true, color: C.accent },
        paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } },
      { id: "TOC1", name: "toc 1", basedOn: "Normal", next: "Normal", run: { size: 21, bold: true, color: C.heading },
        paragraph: { spacing: { before: 60, after: 0, line: 252 } } },
      { id: "TOC2", name: "toc 2", basedOn: "Normal", next: "Normal", run: { size: 19, color: C.text },
        paragraph: { spacing: { before: 0, after: 0, line: 240 }, indent: { left: 360 } } },
    ],
  },
  numbering: { config: [
    { reference: "dots", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 240 } } } },
      { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 240 } } } }] },
    { reference: "nums", levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 280 } } } }] },
  ] },
  sections: [
    { properties: { page: { size: { width: 11906, height: 16838 }, margin: MARGIN } },
      children: coverPage(JSON.parse(fs.readFileSync(path.join(exportDir, "cover.json"), "utf8"))) },
    { properties: { page: framedPage }, headers: { default: stripesHeader },
      children: [
        new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Contents", font: SERIF, size: 32, bold: true, color: C.heading })] }),
        new TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-2" }),
      ] },
    { properties: { page: { ...framedPage, pageNumbers: { start: 1 } } }, headers: { default: stripesHeader },
      footers: { default: numberFooter }, children: convert(fs.readFileSync(input, "utf8")) },
  ],
});

Packer.toBuffer(doc).then(buf => { fs.writeFileSync(output, buf); console.log("saved ->", output); });
