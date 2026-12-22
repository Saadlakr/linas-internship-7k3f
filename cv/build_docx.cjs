// Build Lina's ATS-friendly CV as .docx, styled after Saad's CV.
// Usage: node cv/build_docx.cjs
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, BorderStyle,
  LevelFormat, PositionalTab, PositionalTabAlignment, PositionalTabLeader, PositionalTabRelativeTo,
} = require("docx");

const root = path.resolve(__dirname);
const content = JSON.parse(fs.readFileSync(path.join(root, "cv_content.json"), "utf-8"));
try {
  // Private contact details are kept out of git (see .gitignore).
  content.contact = JSON.parse(fs.readFileSync(path.join(root, "contact.local.json"), "utf-8")).contact;
} catch {}

const INK = "1A1A1A";
const MUTED = "555555";
const BODY = "Arial";
const DISPLAY = "Georgia";

const rule = () => ({
  bottom: { color: "8A8A8A", style: BorderStyle.SINGLE, size: 5, space: 2 },
});

const sectionHeading = (title) =>
  new Paragraph({
    spacing: { before: 160, after: 60 },
    border: rule(),
    children: [new TextRun({ text: title, bold: true, size: 20, font: BODY, color: INK })],
  });

const headerRule = () =>
  new Paragraph({
    spacing: { before: 40, after: 0 },
    border: rule(),
    children: [new TextRun({ text: "", size: 2 })],
  });

const body = (text, opts = {}) =>
  new Paragraph({
    spacing: { after: opts.after ?? 50 },
    children: [new TextRun({ text, size: 19, font: BODY, color: opts.color || INK, bold: !!opts.bold, italics: !!opts.italics })],
  });

const bullet = (text) =>
  new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 20 },
    children: [new TextRun({ text, size: 19, font: BODY, color: INK })],
  });

const entryHeading = (heading, dates) => {
  const [left, ...rest] = heading.split("|");
  const right = rest.join("|").trim();
  const runs = [new TextRun({ text: left.trim(), bold: true, size: 19, font: BODY, color: INK })];
  if (right) {
    runs.push(new TextRun({ text: " | ", size: 19, font: BODY, color: INK }));
    runs.push(new TextRun({ text: right, italics: true, size: 19, font: BODY, color: INK }));
  }
  if (dates) {
    runs.push(new TextRun({
      children: [new PositionalTab({ alignment: PositionalTabAlignment.RIGHT, relativeTo: PositionalTabRelativeTo.MARGIN, leader: PositionalTabLeader.NONE })],
    }));
    runs.push(new TextRun({ text: dates, size: 18, font: BODY, color: MUTED }));
  }
  return new Paragraph({ spacing: { before: 70, after: 30 }, children: runs });
};

const labelLine = (text) => {
  const i = text.indexOf(":");
  if (i < 0) return body(text, { after: 40 });
  return new Paragraph({
    spacing: { after: 40 },
    children: [
      new TextRun({ text: text.slice(0, i) + " :", bold: true, size: 19, font: BODY, color: INK }),
      new TextRun({ text: text.slice(i + 1), size: 19, font: BODY, color: INK }),
    ],
  });
};

const children = [
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 60 },
    children: [new TextRun({ text: content.name, bold: true, size: 42, font: DISPLAY, color: INK, characterSpacing: 20 })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 40 },
    children: [new TextRun({ text: content.tagline, size: 17, font: BODY, color: MUTED })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 40 },
    children: [new TextRun({ text: content.contact, size: 17, font: BODY, color: INK })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 20 },
    children: [new TextRun({ text: content.availability, size: 17, font: BODY, color: INK, italics: true })],
  }),
  headerRule(),
];

for (const section of content.sections) {
  children.push(sectionHeading(section.title));
  if (section.type === "paragraph") {
    children.push(body(section.text));
  } else if (section.type === "bullets") {
    section.bullets.forEach((b) => children.push(bullet(b)));
  } else if (section.type === "lines") {
    section.lines.forEach((l) => children.push(labelLine(l)));
  } else if (section.type === "entries") {
    const isEducation = section.title.startsWith("FORMATION");
    for (const entry of section.entries) {
      children.push(entryHeading(entry.heading, entry.dates));
      (entry.bullets || []).forEach((b) =>
        children.push(isEducation ? body(b, { color: MUTED, after: 60 }) : bullet(b)));
    }
  }
}

const doc = new Document({
  styles: { default: { document: { run: { font: BODY, size: 19, color: INK } } } },
  numbering: {
    config: [{
      reference: "bullets",
      levels: [{
        level: 0,
        format: LevelFormat.BULLET,
        text: "•",
        alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 320, hanging: 180 } } },
      }],
    }],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 567, bottom: 510, left: 1020, right: 1020 },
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
