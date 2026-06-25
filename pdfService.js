const PDFDocument = require('pdfkit');
const fs = require('fs');

const COLORS = {
  primary: '#1a237e',
  accent: '#283593',
  text: '#212121',
  muted: '#616161',
  border: '#bdbdbd',
  light: '#f5f5f5',
  white: '#ffffff',
  correct: '#2e7d32'
};

const drawHorizontalLine = (doc, y, color = COLORS.border) => {
  doc.moveTo(50, y).lineTo(doc.page.width - 50, y).strokeColor(color).lineWidth(0.5).stroke();
};

const generatePDF = async (paper, outputPath, includeAnswers = false) => {
  return new Promise((resolve, reject) => {
    const doc = new PDFDocument({ margin: 50, size: 'A4', info: { Title: paper.title, Author: 'AI Question Paper Generator' } });
    const stream = fs.createWriteStream(outputPath);
    doc.pipe(stream);

    const subjectInfo = paper.subjectInfo || paper.subject || {};
    const subjectName = subjectInfo.name || paper.subjectCode || 'Subject';
    const subjectCode = subjectInfo.code || paper.subjectCode || '';

    // ── HEADER ────────────────────────────────────────────────────────────
    doc.rect(50, 40, doc.page.width - 100, 90).fillColor(COLORS.primary).fill();
    doc.fillColor(COLORS.white).fontSize(18).font('Helvetica-Bold')
      .text('UNIVERSITY EXAMINATION', 50, 52, { align: 'center', width: doc.page.width - 100 });
    doc.fontSize(14).font('Helvetica-Bold')
      .text(paper.title || `${subjectCode} Examination`, 50, 75, { align: 'center', width: doc.page.width - 100 });
    doc.fontSize(10).font('Helvetica')
      .text(`${subjectName} (${subjectCode})  •  Semester ${paper.semester || '-'}  •  ${paper.year || new Date().getFullYear()}`, 50, 100, { align: 'center', width: doc.page.width - 100 });

    doc.moveDown(5);

    // ── META INFO TABLE ────────────────────────────────────────────────────
    const metaY = doc.y;
    doc.rect(50, metaY, doc.page.width - 100, 40).fillColor(COLORS.light).fill();
    doc.fillColor(COLORS.text).fontSize(10).font('Helvetica');
    const metaItems = [
      ['Time Allowed:', `${paper.duration || 180} minutes`],
      ['Maximum Marks:', `${paper.totalMarks || 100}`],
      ['Passing Marks:', `${paper.passingMarks || Math.floor((paper.totalMarks || 100) * 0.35)}`],
      ['Exam Type:', paper.examType?.replace('_', ' ') || 'Examination']
    ];
    const colW = (doc.page.width - 100) / 4;
    metaItems.forEach(([label, value], i) => {
      const x = 50 + i * colW;
      doc.font('Helvetica-Bold').text(label, x + 8, metaY + 8, { width: colW - 16 });
      doc.font('Helvetica').text(value, x + 8, metaY + 22, { width: colW - 16 });
    });

    drawHorizontalLine(doc, metaY + 40);
    doc.moveDown(1);

    // ── INSTRUCTIONS ──────────────────────────────────────────────────────
    if (paper.instructions?.length) {
      doc.fillColor(COLORS.accent).fontSize(11).font('Helvetica-Bold').text('INSTRUCTIONS:', { continued: false });
      doc.fillColor(COLORS.text).fontSize(9).font('Helvetica');
      paper.instructions.forEach((inst, i) => {
        doc.text(`${i + 1}. ${inst}`, { indent: 10, lineGap: 2 });
      });
      doc.moveDown(1);
      drawHorizontalLine(doc, doc.y);
      doc.moveDown(0.5);
    }

    // ── SECTIONS & QUESTIONS ──────────────────────────────────────────────
    let qNum = 0;
    paper.sections?.forEach((section, si) => {
      // Section header
      doc.fillColor(COLORS.accent).fontSize(12).font('Helvetica-Bold')
        .text(`${section.sectionName}`, { underline: false });
      if (section.description) {
        doc.fillColor(COLORS.muted).fontSize(9).font('Helvetica-Oblique').text(section.description);
      }
      doc.fillColor(COLORS.muted).fontSize(9).font('Helvetica')
        .text(`[Total: ${section.totalMarks || ''} Marks]`, { align: 'right' });
      doc.moveDown(0.4);

      section.questions?.forEach((qItem, qi) => {
        qNum++;
        const q = qItem.question || qItem;
        const marks = qItem.marks || q.marks || 2;
        if (!q || !q.questionText) return;

        // Question block
        const qY = doc.y;
        if (qY > doc.page.height - 100) doc.addPage();

        // Difficulty badge
        const diffColor = q.difficulty === 'EASY' ? '#388e3c' : q.difficulty === 'HARD' ? '#c62828' : '#f57c00';
        doc.fillColor(diffColor).fontSize(7).font('Helvetica')
          .text(`[${q.difficulty || ''}] [${q.bloomsLevel || ''}]`, { align: 'right' });

        // Question text
        doc.fillColor(COLORS.text).fontSize(10.5).font('Helvetica-Bold')
          .text(`Q${qNum}. `, { continued: true });
        doc.font('Helvetica').text(q.questionText, { lineGap: 2 });

        // Marks
        doc.fillColor(COLORS.muted).fontSize(9).font('Helvetica-Oblique')
          .text(`[${marks} Mark${marks > 1 ? 's' : ''}]`, { align: 'right' });

        // MCQ options
        if (q.questionType === 'MCQ' && q.options?.length) {
          doc.moveDown(0.2);
          q.options.forEach(opt => {
            const isCorrectMark = includeAnswers && opt.isCorrect ? ' ✓' : '';
            const optColor = includeAnswers && opt.isCorrect ? COLORS.correct : COLORS.text;
            doc.fillColor(optColor).fontSize(10).font(includeAnswers && opt.isCorrect ? 'Helvetica-Bold' : 'Helvetica')
              .text(`     (${opt.label}) ${opt.text}${isCorrectMark}`, { lineGap: 1 });
          });
        }

        // Answer key section
        if (includeAnswers && q.answer) {
          doc.moveDown(0.3);
          doc.rect(60, doc.y, doc.page.width - 120, 14).fillColor('#e8f5e9').fill();
          doc.fillColor(COLORS.correct).fontSize(9).font('Helvetica-Bold')
            .text(`Answer: `, 65, doc.y - 12, { continued: true });
          doc.font('Helvetica').text(q.answer.length > 120 ? q.answer.substring(0, 120) + '...' : q.answer);
          if (q.explanation) {
            doc.fillColor(COLORS.muted).fontSize(8).font('Helvetica-Oblique')
              .text(`Explanation: ${q.explanation.substring(0, 150)}`, { indent: 10 });
          }
        }

        // Answer lines for non-MCQ
        if (!includeAnswers && q.questionType !== 'MCQ') {
          const lines = q.questionType === 'SHORT_ANSWER' ? 4 : q.questionType === 'LONG_ANSWER' ? 8 : 5;
          doc.moveDown(0.3);
          for (let l = 0; l < lines; l++) {
            const lineY = doc.y + 2;
            doc.moveTo(65, lineY).lineTo(doc.page.width - 65, lineY).strokeColor(COLORS.border).lineWidth(0.3).stroke();
            doc.moveDown(0.6);
          }
        }

        doc.moveDown(0.6);
        drawHorizontalLine(doc, doc.y, '#e0e0e0');
        doc.moveDown(0.4);
      });
      doc.moveDown(0.5);
    });

    // ── FOOTER ────────────────────────────────────────────────────────────
    const range = doc.bufferedPageRange();
    for (let i = range.start; i < range.start + range.count; i++) {
      doc.switchToPage(i);
      doc.fillColor(COLORS.muted).fontSize(8).font('Helvetica')
        .text(`${includeAnswers ? 'ANSWER KEY — ' : ''}${paper.title} | Page ${i + 1} of ${range.count} | Generated by AI Question Paper Generator`,
          50, doc.page.height - 40, { align: 'center', width: doc.page.width - 100 });
    }

    doc.end();
    stream.on('finish', resolve);
    stream.on('error', reject);
  });
};

module.exports = { generatePDF };
