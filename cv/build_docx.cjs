// Build Lina's ATS-friendly CV as .docx from cv_content.json
// Usage: node cv/build_docx.mjs
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, BorderStyle,
  LevelFormat, convertMillimetersToTwip,
} = require("docx");

const root = path.resolve(__dirname);
const content = JSON.parse(fs.readFileSync(path.join(root, "cv_content.json"), "utf-8"));
try {
  // Private contact details are kept out of git (see .gitignore).
  content.contact = JSON.parse(fs.readFileSync(path.join(root, "contact.local.json"), "utf-8")).contact;
} catch {}

const INK = "222222";
const MUTED = "555555";
const FONT = "Calibri";

const sectionHeading = (title) =>
  new Paragraph({
    spacing: { before: 140, after: 60 },
    border: { bottom: { color: "999999", style: BorderStyle.SINGLE, size: 4, space: 2 } },
    children: [new TextRun({ text: title, bold: true, size: 21, color: INK })],
  });

const body = (text, opts = {}) =>
  new Paragraph({
    spacing: { after: opts.after ?? 40 },
    children: [new TextRun({ text, size: 19, color: opts.color || INK, bold: !!opts.bold, italics: !!opts.italics })],
  });

const bullet = (text) =>
  new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 30 },
    children: [new TextRun({ text, size: 19, color: INK })],
  });

const entryHeading = (heading, dates) =>
  new Paragraph({
    spacing: { before: 60, after: 20 },
    children: [
      new TextRun({ text: heading, bold: true, size: 19, color: INK }),
      new TextRun({ text: dates ? "   " + dates : "", size: 18, color: MUTED }),
    ],
  });

const children = [
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 20 },
    children: [new TextRun({ text: content.name, bold: true, size: 40, color: INK })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 20 },
    children: [new TextRun({ text: content.tagline, size: 17, color: MUTED })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 20 },
    children: [new TextRun({ text: content.contact, size: 17, color: INK })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 60 },
    children: [new TextRun({ text: content.availability, size: 17, color: INK, italics: true })],
  }),
];

for (const section of content.sections) {
  children.push(sectionHeading(section.title));
  if (section.type === "paragraph") {
    children.push(body(section.text));
  } else if (section.type === "bullets") {
    section.bullets.forEach((b) => children.push(bullet(b)));
  } else if (section.type === "lines") {
    section.lines.forEach((l) => children.push(body(l, { after: 30 })));
  } else if (section.type === "entries") {
    for (const entry of section.entries) {
      children.push(entryHeading(entry.heading, entry.dates));
      (entry.bullets || []).forEach((b) => children.push(bullet(b)));
    }
  }
}

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 19, color: INK } } } },
  numbering: {
    config: [{
      reference: "bullets",
      levels: [{
        level: 0,
        format: LevelFormat.BULLET,
        text: "•",
        alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 300, hanging: 170 } } },
      }],
    }],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: {
          top: convertMillimetersToTwip(14),
          bottom: convertMillimetersToTwip(12),
          left: convertMillimetersToTwip(16),
          right: convertMillimetersToTwip(16),
        },
      },
    },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => {
  const out = path.join(root, "Lina_Yeou_CV_Master_FR.docx");
  fs.writeFileSync(out, buf);
  console.log("wrote", out);
});
