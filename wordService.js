const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, HeadingLevel, BorderStyle, AlignmentType, WidthType, ShadingType } = require('docx');
const fs = require('fs');

const generateWord = async (paper, outputPath, includeAnswers = false) => {
  const subjectInfo = paper.subjectInfo || paper.subject || {};
  const subjectName = subjectInfo.name || paper.subjectCode || 'Subject';
  const subjectCode = subjectInfo.code || paper.subjectCode || '';

  const children = [];

  // Title block
  children.push(
    new Paragraph({
      children: [new TextRun({ text: 'UNIVERSITY EXAMINATION', bold: true, size: 36, color: '1a237e' })],
      alignment: AlignmentType.CENTER, spacing: { after: 100 }
    }),
    new Paragraph({
      children: [new TextRun({ text: paper.title || `${subjectCode} Examination`, bold: true, size: 28, color: '283593' })],
      alignment: AlignmentType.CENTER, spacing: { after: 80 }
    }),
    new Paragraph({
      children: [new TextRun({ text: `${subjectName} (${subjectCode})  |  Semester ${paper.semester || '-'}  |  ${paper.year || new Date().getFullYear()}`, size: 22, color: '616161' })],
      alignment: AlignmentType.CENTER, spacing: { after: 200 }
    })
  );

  // Meta table
  const metaTable = new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    rows: [
      new TableRow({
        children: [
          new TableCell({ children: [new Paragraph({ children: [new TextRun({ text: `Time: ${paper.duration || 180} min`, bold: true, size: 20 })] })], shading: { type: ShadingType.CLEAR, fill: 'e8eaf6' } }),
          new TableCell({ children: [new Paragraph({ children: [new TextRun({ text: `Max Marks: ${paper.totalMarks || 100}`, bold: true, size: 20 })] })], shading: { type: ShadingType.CLEAR, fill: 'e8eaf6' } }),
          new TableCell({ children: [new Paragraph({ children: [new TextRun({ text: `Passing: ${paper.passingMarks || 35}`, bold: true, size: 20 })] })], shading: { type: ShadingType.CLEAR, fill: 'e8eaf6' } }),
          new TableCell({ children: [new Paragraph({ children: [new TextRun({ text: paper.examType?.replace('_', ' ') || 'Examination', bold: true, size: 20 })] })], shading: { type: ShadingType.CLEAR, fill: 'e8eaf6' } })
        ]
      })
    ]
  });
  children.push(metaTable, new Paragraph({ spacing: { after: 200 } }));

  // Instructions
  if (paper.instructions?.length) {
    children.push(new Paragraph({ children: [new TextRun({ text: 'INSTRUCTIONS:', bold: true, size: 24, color: '283593' })], spacing: { after: 80 } }));
    paper.instructions.forEach((inst, i) => {
      children.push(new Paragraph({ children: [new TextRun({ text: `${i + 1}. ${inst}`, size: 20 })], spacing: { after: 40 } }));
    });
    children.push(new Paragraph({ spacing: { after: 200 } }));
  }

  // Sections
  let qNum = 0;
  paper.sections?.forEach((section) => {
    children.push(
      new Paragraph({
        children: [new TextRun({ text: section.sectionName, bold: true, size: 26, color: '1a237e' })],
        heading: HeadingLevel.HEADING_2, spacing: { before: 200, after: 80 }
      })
    );
    if (section.description) {
      children.push(new Paragraph({ children: [new TextRun({ text: section.description, italics: true, size: 20, color: '616161' })], spacing: { after: 60 } }));
    }
    children.push(new Paragraph({ children: [new TextRun({ text: `[Total: ${section.totalMarks || ''} Marks]`, size: 20, color: '616161' })], alignment: AlignmentType.RIGHT, spacing: { after: 120 } }));

    section.questions?.forEach((qItem) => {
      qNum++;
      const q = qItem.question || qItem;
      const marks = qItem.marks || q.marks || 2;
      if (!q || !q.questionText) return;

      const diffColor = q.difficulty === 'EASY' ? '388e3c' : q.difficulty === 'HARD' ? 'c62828' : 'f57c00';
      children.push(
        new Paragraph({
          children: [
            new TextRun({ text: `Q${qNum}. `, bold: true, size: 22 }),
            new TextRun({ text: q.questionText, size: 22 }),
            new TextRun({ text: `  [${marks} Mark${marks > 1 ? 's' : ''}]`, size: 18, color: '9e9e9e', italics: true })
          ],
          spacing: { before: 160, after: 80 }
        }),
        new Paragraph({
          children: [new TextRun({ text: `[${q.difficulty || ''}] [${q.bloomsLevel || ''}]`, size: 16, color: diffColor, italics: true })],
          spacing: { after: 80 }
        })
      );

      if (q.questionType === 'MCQ' && q.options?.length) {
        q.options.forEach(opt => {
          const isCo = includeAnswers && opt.isCorrect;
          children.push(new Paragraph({
            children: [new TextRun({ text: `  (${opt.label}) ${opt.text}${isCo ? '  ✓ CORRECT' : ''}`, size: 20, bold: isCo, color: isCo ? '2e7d32' : '212121' })],
            spacing: { after: 40 }
          }));
        });
      }

      if (includeAnswers && q.answer) {
        children.push(
          new Paragraph({
            children: [
              new TextRun({ text: 'Answer: ', bold: true, size: 20, color: '2e7d32' }),
              new TextRun({ text: q.answer, size: 20, color: '2e7d32' })
            ],
            spacing: { before: 80, after: 60 },
            shading: { type: ShadingType.CLEAR, fill: 'e8f5e9' }
          })
        );
        if (q.explanation) {
          children.push(new Paragraph({
            children: [new TextRun({ text: `Explanation: ${q.explanation}`, size: 18, italics: true, color: '757575' })],
            spacing: { after: 80 }
          }));
        }
      } else if (q.questionType !== 'MCQ') {
        const lines = q.questionType === 'SHORT_ANSWER' ? 3 : q.questionType === 'LONG_ANSWER' ? 6 : 4;
        for (let l = 0; l < lines; l++) {
          children.push(new Paragraph({ children: [new TextRun({ text: '_'.repeat(80), color: 'd0d0d0', size: 18 })], spacing: { after: 60 } }));
        }
      }

      children.push(new Paragraph({
        border: { bottom: { style: BorderStyle.SINGLE, size: 1, color: 'e0e0e0' } },
        spacing: { after: 100 }
      }));
    });
  });

  // Footer note
  children.push(
    new Paragraph({ spacing: { before: 400 } }),
    new Paragraph({
      children: [new TextRun({ text: `${includeAnswers ? 'ANSWER KEY — ' : ''}Generated by AI Question Paper Generator  |  ${new Date().toLocaleDateString()}`, size: 16, color: '9e9e9e', italics: true })],
      alignment: AlignmentType.CENTER
    })
  );

  const doc = new Document({
    sections: [{ properties: {}, children }],
    styles: {
      default: {
        document: { run: { font: 'Calibri', size: 22 } }
      }
    }
  });

  const buffer = await Packer.toBuffer(doc);
  fs.writeFileSync(outputPath, buffer);
};

module.exports = { generateWord };
