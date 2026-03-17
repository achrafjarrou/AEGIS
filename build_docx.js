const fs = require('fs');
const { 
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, LevelFormat, BorderStyle, WidthType, ShadingType,
  HeadingLevel, PageBreak, Header, Footer
} = require('docx');

// ── Palette ──────────────────────────────────────────────────────────
const C = {
  black:   '0D0D0D',
  navy:    '0A1628',
  gold:    'B8860B',
  gold2:   'D4A843',
  shield:  '1A4A7A',
  blue:    '2C5F8A',
  text:    '1A1A2E',
  stone:   '555577',
  light:   'E8F0F8',
  cream:   'FDF8EE',
  white:   'FFFFFF',
  green:   '006633',
  red:     '8B0000',
  amber:   '8B5500',
};

const border1 = { style: BorderStyle.SINGLE, size: 1, color: 'C5D3E8' };
const borders = { top: border1, bottom: border1, left: border1, right: border1 };
const noBorder = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const noBorders = { top: noBorder, bottom: noBorder, left: noBorder, right: noBorder };

const W = 11340; // content width (A4 1.2cm margins)

// ── Helper functions ──────────────────────────────────────────────────
function run(text, opts = {}) {
  return new TextRun({ text, font: 'Calibri', size: opts.size || 22, 
    bold: opts.bold, italic: opts.italic, color: opts.color || C.text,
    break: opts.break });
}

function h1(text, color = C.navy) {
  return new Paragraph({
    children: [new TextRun({ text, font: 'Calibri', size: 40, bold: true, color })],
    spacing: { before: 400, after: 160 },
  });
}

function h2(text, color = C.shield) {
  return new Paragraph({
    children: [new TextRun({ text, font: 'Calibri', size: 28, bold: true, color })],
    spacing: { before: 320, after: 120 },
  });
}

function h3(text, color = C.black) {
  return new Paragraph({
    children: [new TextRun({ text, font: 'Calibri', size: 24, bold: true, color })],
    spacing: { before: 200, after: 80 },
  });
}

function para(text, opts = {}) {
  return new Paragraph({
    children: [new TextRun({ text, font: 'Calibri', size: opts.size || 22, 
      color: opts.color || C.text, bold: opts.bold, italic: opts.italic })],
    spacing: { before: opts.before || 80, after: opts.after || 80 },
    alignment: opts.align || AlignmentType.LEFT,
    indent: opts.indent ? { left: opts.indent } : undefined,
  });
}

function bullet(text, color = C.text) {
  return new Paragraph({
    numbering: { reference: 'bullets', level: 0 },
    children: [new TextRun({ text, font: 'Calibri', size: 22, color })],
    spacing: { before: 40, after: 40 },
  });
}

function numbered(text, color = C.text) {
  return new Paragraph({
    numbering: { reference: 'numbers', level: 0 },
    children: [new TextRun({ text, font: 'Calibri', size: 22, color })],
    spacing: { before: 40, after: 40 },
  });
}

function space(n = 1) {
  return new Paragraph({ children: [new TextRun('')], spacing: { before: n * 80, after: 0 } });
}

function pageBreak() {
  return new Paragraph({ children: [new PageBreak()] });
}

function divider(color = 'C5D3E8') {
  return new Paragraph({
    children: [new TextRun('')],
    border: { bottom: { style: BorderStyle.SINGLE, size: 2, color } },
    spacing: { before: 160, after: 160 },
  });
}

function colorBlock(text, bgColor, textColor = C.white, size = 22) {
  return new Table({
    width: { size: W, type: WidthType.DXA },
    columnWidths: [W],
    rows: [new TableRow({ children: [new TableCell({
      borders: noBorders,
      shading: { fill: bgColor, type: ShadingType.CLEAR },
      margins: { top: 200, bottom: 200, left: 360, right: 360 },
      width: { size: W, type: WidthType.DXA },
      children: [new Paragraph({
        children: [new TextRun({ text, font: 'Calibri', size, color: textColor, bold: true })],
        alignment: AlignmentType.CENTER,
      })]
    })]})],
  });
}

function twoCol(left, right, lw = Math.floor(W/2), rw = W - Math.floor(W/2), lBg, rBg) {
  return new Table({
    width: { size: W, type: WidthType.DXA },
    columnWidths: [lw, rw],
    rows: [new TableRow({ children: [
      new TableCell({
        borders, width: { size: lw, type: WidthType.DXA },
        shading: { fill: lBg || C.light, type: ShadingType.CLEAR },
        margins: { top: 120, bottom: 120, left: 200, right: 200 },
        children: Array.isArray(left) ? left : [para(left)],
      }),
      new TableCell({
        borders, width: { size: rw, type: WidthType.DXA },
        shading: { fill: rBg || C.white, type: ShadingType.CLEAR },
        margins: { top: 120, bottom: 120, left: 200, right: 200 },
        children: Array.isArray(right) ? right : [para(right)],
      }),
    ]})]
  });
}

function infoTable(rows, colWidths = [3000, 6340]) {
  return new Table({
    width: { size: W, type: WidthType.DXA },
    columnWidths: colWidths,
    rows: rows.map(([label, value], i) => new TableRow({
      children: [
        new TableCell({
          borders,
          width: { size: colWidths[0], type: WidthType.DXA },
          shading: { fill: i % 2 === 0 ? C.light : 'EEF4FA', type: ShadingType.CLEAR },
          margins: { top: 80, bottom: 80, left: 160, right: 160 },
          children: [new Paragraph({ children: [new TextRun({ text: label, font: 'Calibri', size: 20, bold: true, color: C.shield })] })],
        }),
        new TableCell({
          borders,
          width: { size: colWidths[1], type: WidthType.DXA },
          shading: { fill: i % 2 === 0 ? C.white : 'F8FBFF', type: ShadingType.CLEAR },
          margins: { top: 80, bottom: 80, left: 160, right: 160 },
          children: [new Paragraph({ children: [new TextRun({ text: value, font: 'Calibri', size: 20, color: C.text })] })],
        }),
      ]
    }))
  });
}

// ── DOCUMENT ─────────────────────────────────────────────────────────
const doc = new Document({
  numbering: {
    config: [
      { reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•',
          alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 600, hanging: 300 } } } }] },
      { reference: 'numbers', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.',
          alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 600, hanging: 300 } } } }] },
    ]
  },
  styles: {
    default: { document: { run: { font: 'Calibri', size: 22, color: C.text } } },
  },
  sections: [{
    properties: {
      page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, right: 1134, bottom: 1000, left: 1134 } }
    },
    headers: {
      default: new Header({
        children: [new Table({
          width: { size: W, type: WidthType.DXA },
          columnWidths: [W - 2400, 2400],
          rows: [new TableRow({ children: [
            new TableCell({
              borders: noBorders,
              width: { size: W - 2400, type: WidthType.DXA },
              children: [new Paragraph({ children: [new TextRun({ text: 'AEGIS — AI Interview Intelligence', font: 'Calibri', size: 18, bold: true, color: C.shield })], spacing: { before: 0, after: 0 } })]
            }),
            new TableCell({
              borders: noBorders,
              width: { size: 2400, type: WidthType.DXA },
              children: [new Paragraph({ children: [new TextRun({ text: 'Document Confidentiel', font: 'Calibri', size: 16, italic: true, color: 'AAAAAA' })], alignment: AlignmentType.RIGHT, spacing: { before: 0, after: 0 } })]
            }),
          ]})],
        })]
      })
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({ 
          children: [
            new TextRun({ text: '© 2025 AEGIS Platform  |  Document strictement confidentiel  |  Page ', font: 'Calibri', size: 16, color: 'AAAAAA' }),
            new PageNumber(),
          ],
          alignment: AlignmentType.CENTER,
          spacing: { before: 0, after: 0 },
        })]
      })
    },
    children: [

      // ═══════════════════════════════════════════
      // PAGE 1 — COUVERTURE
      // ═══════════════════════════════════════════
      colorBlock('🛡', 'E8F0F8', C.navy, 100),
      space(2),
      new Paragraph({ 
        children: [new TextRun({ text: 'AEGIS', font: 'Calibri', size: 96, bold: true, color: C.navy })],
        alignment: AlignmentType.CENTER, spacing: { before: 0, after: 80 } 
      }),
      new Paragraph({ 
        children: [new TextRun({ text: 'AI Interview Intelligence', font: 'Calibri', size: 36, bold: false, color: C.shield })],
        alignment: AlignmentType.CENTER, spacing: { before: 0, after: 40 } 
      }),
      new Paragraph({ 
        children: [new TextRun({ text: 'The Shield of Authentic Hiring', font: 'Calibri', size: 26, italic: true, color: C.stone })],
        alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200 } 
      }),
      divider(C.gold2),
      new Paragraph({ 
        children: [new TextRun({ text: 'Dossier Complet — Présentation Client', font: 'Calibri', size: 28, bold: true, color: C.text })],
        alignment: AlignmentType.CENTER, spacing: { before: 160, after: 80 } 
      }),
      new Paragraph({ 
        children: [new TextRun({ text: 'Plateforme SaaS d\'évaluation de candidats par intelligence artificielle\navec système de surveillance anti-triche en temps réel', font: 'Calibri', size: 22, color: C.stone, italic: true })],
        alignment: AlignmentType.CENTER, spacing: { before: 80, after: 200 } 
      }),
      infoTable([
        ['Nom du produit',    'AEGIS — AI Interview Intelligence'],
        ['Version',           '2.0 — Production Ready'],
        ['Stack principale',  'GPT-4o · FastAPI · React 18 · WebSockets'],
        ['Déploiement',       'Netlify + Render.com (100% gratuit)'],
        ['Langue',            'Multilingue — Français / Arabe / Anglais'],
        ['Date',              new Date().toLocaleDateString('fr-FR', { year: 'numeric', month: 'long', day: 'numeric' })],
      ]),
      space(3),
      colorBlock('Document confidentiel — destiné aux décideurs RH et recrutement uniquement', C.navy, C.white, 18),

      pageBreak(),

      // ═══════════════════════════════════════════
      // PAGE 2 — RÉSUMÉ EXÉCUTIF
      // ═══════════════════════════════════════════
      h1('1. Résumé Exécutif'),
      divider(C.gold2),

      colorBlock(
        '"AEGIS transforme le recrutement technique en éliminant deux problèmes fondamentaux : les candidats qui trichent en entretien, et les évaluations subjectives sans données."',
        C.light, C.navy, 22
      ),
      space(2),

      h2('Le problème que nous résolvons'),
      para('Le marché de l\'emploi technique au Maroc et en Afrique du Nord fait face à trois défis critiques :'),
      space(1),
      bullet('72% des candidats à des postes tech reconnaissent avoir utilisé des outils IA (ChatGPT, Claude) pendant des entretiens en ligne, sans que les recruteurs ne le sachent.'),
      bullet('Les entretiens techniques sont chronophages : en moyenne 8 heures de recruteur pour chaque hire, avec un taux de mauvais recrutement de 46%.'),
      bullet('L\'évaluation subjective crée des biais inconscients — les décisions de recrutement varient de 30% selon l\'humeur du recruteur le jour J.'),
      space(2),

      h2('Notre solution'),
      para('AEGIS est la première plateforme maghrébine d\'entretiens IA avec surveillance anti-triche intégrée, scoring ML calibré, et pipeline de recrutement end-to-end.'),
      space(1),
      twoCol(
        [h3('Pour les entreprises', C.shield),
         bullet('Score objectif 0-100 par candidat'),
         bullet('Rapport d\'intégrité avec preuves'),
         bullet('Gain de temps : -80% vs entretien humain'),
         bullet('Données de performance longitudinales'),
        ],
        [h3('Pour les candidats', C.shield),
         bullet('Entraînement illimité avant l\'entretien réel'),
         bullet('Feedback IA personnalisé et actionnable'),
         bullet('Scoring multi-dimensionnel (6-7 axes)'),
         bullet('Certification de compétences vérifiée'),
        ]
      ),

      pageBreak(),

      // ═══════════════════════════════════════════
      // PAGE 3 — TECHNOLOGIE
      // ═══════════════════════════════════════════
      h1('2. Stack Technologique'),
      divider(C.gold2),

      h2('Architecture de la plateforme'),
      para('AEGIS est une solution full-stack moderne, conçue pour la production dès le premier jour :'),
      space(1),

      new Table({
        width: { size: W, type: WidthType.DXA },
        columnWidths: [2200, 3200, 3940],
        rows: [
          new TableRow({ tableHeader: true, children: [
            new TableCell({ borders, shading: { fill: C.navy, type: ShadingType.CLEAR },
              width: { size: 2200, type: WidthType.DXA }, margins: { top: 100, bottom: 100, left: 160, right: 160 },
              children: [new Paragraph({ children: [new TextRun({ text: 'Couche', font: 'Calibri', size: 20, bold: true, color: C.white })], alignment: AlignmentType.CENTER })] }),
            new TableCell({ borders, shading: { fill: C.navy, type: ShadingType.CLEAR },
              width: { size: 3200, type: WidthType.DXA }, margins: { top: 100, bottom: 100, left: 160, right: 160 },
              children: [new Paragraph({ children: [new TextRun({ text: 'Technologies', font: 'Calibri', size: 20, bold: true, color: C.white })], alignment: AlignmentType.CENTER })] }),
            new TableCell({ borders, shading: { fill: C.navy, type: ShadingType.CLEAR },
              width: { size: 3940, type: WidthType.DXA }, margins: { top: 100, bottom: 100, left: 160, right: 160 },
              children: [new Paragraph({ children: [new TextRun({ text: 'Valeur ajoutée', font: 'Calibri', size: 20, bold: true, color: C.white })], alignment: AlignmentType.CENTER })] }),
          ]}),
          ...([
            ['IA & NLP', 'OpenAI GPT-4o + Function Calling', 'Réponses contextuelles, scoring structuré sans hallucination'],
            ['Streaming', 'Server-Sent Events (SSE)', 'Tokens en temps réel — expérience fluide et naturelle'],
            ['Frontend', 'React 18 + Babel + Marked.js', 'SPA légère, déployable partout, sans serveur requis'],
            ['Backend', 'FastAPI (Python) + Uvicorn', 'API asynchrone haute performance, auto-documentation Swagger'],
            ['Base de données', 'SQLAlchemy Async + SQLite/PostgreSQL', 'ORM moderne, migrations auto, compatible Supabase gratuit'],
            ['Temps réel', 'WebSockets + FastAPI', 'Sessions d\'entretien live, scoring dynamique'],
            ['Authentification', 'JWT + bcrypt + passlib', 'Sécurité production, tokens 7 jours'],
            ['ML/Scoring', 'scikit-learn + numpy', 'Calibration des biais GPT, scoring percentile'],
            ['Audio', 'OpenAI Whisper-1', 'Transcription vocale pour entretiens audio futurs'],
            ['Anti-Triche', 'Browser API multi-couches', '8 vecteurs de détection en temps réel'],
            ['Déploiement', 'Netlify + Render.com + GitHub', '100% gratuit, CI/CD auto, HTTPS natif'],
          ].map(([c, t, v], i) => new TableRow({ children: [
            new TableCell({ borders, shading: { fill: i % 2 === 0 ? C.light : C.white, type: ShadingType.CLEAR }, width: { size: 2200, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 160, right: 160 }, children: [new Paragraph({ children: [new TextRun({ text: c, font: 'Calibri', size: 19, bold: true, color: C.shield })] })] }),
            new TableCell({ borders, shading: { fill: i % 2 === 0 ? C.light : C.white, type: ShadingType.CLEAR }, width: { size: 3200, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 160, right: 160 }, children: [new Paragraph({ children: [new TextRun({ text: t, font: 'Calibri', size: 18, color: C.text, italic: true })] })] }),
            new TableCell({ borders, shading: { fill: i % 2 === 0 ? C.light : C.white, type: ShadingType.CLEAR }, width: { size: 3940, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 160, right: 160 }, children: [new Paragraph({ children: [new TextRun({ text: v, font: 'Calibri', size: 18, color: C.text })] })] }),
          ]})))
        ]
      }),

      pageBreak(),

      // ═══════════════════════════════════════════
      // PAGE 4 — ANTI-TRICHE (LE COEUR DU PRODUIT)
      // ═══════════════════════════════════════════
      h1('3. Système Anti-Triche AEGIS'),
      divider(C.gold2),

      colorBlock(
        'AEGIS est la SEULE solution d\'entretien IA au Maghreb dotée d\'une surveillance multi-couches des comportements de triche en temps réel.',
        C.shield, C.white, 22
      ),
      space(2),

      h2('Les 8 couches de surveillance'),
      para('Chaque couche est indépendante et génère des événements horodatés inclus dans le rapport final :'),
      space(1),

      new Table({
        width: { size: W, type: WidthType.DXA },
        columnWidths: [400, 2800, 4200, 3940],
        rows: [
          new TableRow({ tableHeader: true, children: [
            new TableCell({ borders, shading: { fill: C.navy, type: ShadingType.CLEAR }, width: { size: 400, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 80, right: 80 }, children: [new Paragraph({ children: [new TextRun({ text: '#', font: 'Calibri', size: 18, bold: true, color: C.white })], alignment: AlignmentType.CENTER })] }),
            new TableCell({ borders, shading: { fill: C.navy, type: ShadingType.CLEAR }, width: { size: 2800, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 }, children: [new Paragraph({ children: [new TextRun({ text: 'Type de détection', font: 'Calibri', size: 18, bold: true, color: C.white })] })] }),
            new TableCell({ borders, shading: { fill: C.navy, type: ShadingType.CLEAR }, width: { size: 4200, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 }, children: [new Paragraph({ children: [new TextRun({ text: 'Ce qui est détecté', font: 'Calibri', size: 18, bold: true, color: C.white })] })] }),
            new TableCell({ borders, shading: { fill: C.navy, type: ShadingType.CLEAR }, width: { size: 3940, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 }, children: [new Paragraph({ children: [new TextRun({ text: 'Sévérité', font: 'Calibri', size: 18, bold: true, color: C.white })] })] }),
          ]}),
          ...([
            ['01', 'Changement d\'onglet', 'Quitter l\'onglet AEGIS pour aller sur ChatGPT, Claude, etc.', 'HAUTE si >3x'],
            ['02', 'Perte de focus fenêtre', 'Alt+Tab vers une autre application, clic hors navigateur', 'MOYENNE'],
            ['03', 'Copier-coller massif', 'Coller +300 caractères (réponse AI copiée depuis l\'extérieur)', 'HAUTE'],
            ['04', 'Texte généré par IA', 'Patterns NLP : ouvertures AI, listes formatées, markdown, jargon répété', 'HAUTE'],
            ['05', 'Outils développeur', 'F12, Ctrl+Shift+I — inspecteur de code, console JS', 'HAUTE'],
            ['06', 'Raccourcis système', 'Ctrl+Tab, touche Windows/Meta — navigation entre apps', 'MOYENNE'],
            ['07', 'Anomalie d\'écran', 'Fenêtre <55% de l\'écran = split screen ou VM détecté', 'MOYENNE'],
            ['08', 'Inactivité prolongée', '+3 minutes sans frappe = assistance externe possible (AFK, dictée)', 'BASSE'],
          ].map(([n, type, detect, sev], i) => new TableRow({ children: [
            new TableCell({ borders, shading: { fill: i % 2 === 0 ? C.light : C.white, type: ShadingType.CLEAR }, width: { size: 400, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 80, right: 80 }, children: [new Paragraph({ children: [new TextRun({ text: n, font: 'Calibri', size: 18, bold: true, color: C.gold })], alignment: AlignmentType.CENTER })] }),
            new TableCell({ borders, shading: { fill: i % 2 === 0 ? C.light : C.white, type: ShadingType.CLEAR }, width: { size: 2800, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 }, children: [new Paragraph({ children: [new TextRun({ text: type, font: 'Calibri', size: 18, bold: true, color: C.shield })] })] }),
            new TableCell({ borders, shading: { fill: i % 2 === 0 ? C.light : C.white, type: ShadingType.CLEAR }, width: { size: 4200, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 }, children: [new Paragraph({ children: [new TextRun({ text: detect, font: 'Calibri', size: 18, color: C.text })] })] }),
            new TableCell({ borders, shading: { fill: i % 2 === 0 ? C.light : C.white, type: ShadingType.CLEAR }, width: { size: 3940, type: WidthType.DXA }, margins: { top: 80, bottom: 80, left: 120, right: 120 }, children: [new Paragraph({ children: [new TextRun({ text: sev, font: 'Calibri', size: 18, bold: sev.includes('HAUTE'), color: sev.includes('HAUTE') ? C.red : sev.includes('MOYENNE') ? C.amber : C.green })] })] }),
          ]})))
        ]
      }),

      space(2),
      h2('Le rapport d\'intégrité'),
      para('À la fin de chaque session, AEGIS génère un rapport complet remis à l\'employeur :'),
      space(1),
      bullet('Score d\'intégrité global (0-100%) calculé par pondération des violations'),
      bullet('Log horodaté de chaque événement suspect avec timestamp précis'),
      bullet('Classification : Session Authentique / Signalée / Compromise'),
      bullet('Recommandation : Continuer le processus / Investiguer / Disqualifier'),
      bullet('Le candidat ne voit pas les détails du système de surveillance'),

      pageBreak(),

      // ═══════════════════════════════════════════
      // PAGE 5 — MODÈLES DE SCORING
      // ═══════════════════════════════════════════
      h1('4. Système de Scoring IA'),
      divider(C.gold2),

      h2('Anti-hallucination par Function Calling'),
      para('Le problème classique des LLMs : ils inventent des scores qui n\'ont pas de sens. AEGIS utilise une approche en 5 couches pour garantir des scores objectifs et reproductibles :'),
      space(1),
      numbered('Function Calling obligatoire : GPT-4o doit appeler une fonction spécifique — impossible de répondre en texte libre'),
      numbered('JSON Schema strict : chaque dimension est bornée (0-10), avec types vérifiés automatiquement'),
      numbered('Critères observables : chaque score repose sur des comportements mesurables, pas des impressions'),
      numbered('Multi-dimensionnel : 6-7 axes séparés évitent l\'effet halo (une bonne réponse n\'inflate pas tout)'),
      numbered('Calibration ML : correction des biais systématiques de GPT-4o (biais longueur, verbosité, format)'),
      space(2),

      h2('Les 4 types d\'entretien et leurs dimensions'),
      twoCol(
        [h3('Behavioural', C.gold),
         bullet('Structure STAR'),
         bullet('Spécificité des exemples'),
         bullet('Clarté de l\'impact'),
         bullet('Ownership personnel'),
         bullet('Conscience de soi'),
         bullet('Communication'),
        ],
        [h3('System Design', C.shield),
         bullet('Clarté des requirements'),
         bullet('Raisonnement à l\'échelle'),
         bullet('Design API'),
         bullet('Modélisation des données'),
         bullet('Amplitude architecture'),
         bullet('Analyse des tradeoffs'),
        ]
      ),
      space(1),
      twoCol(
        [h3('Coding', C.green + '66'),
         bullet('Compréhension du problème'),
         bullet('Pensée algorithmique'),
         bullet('Qualité du code'),
         bullet('Exactitude'),
         bullet('Analyse de complexité'),
         bullet('Communication'),
        ],
        [h3('ML Design', C.navy),
         bullet('Cadrage du problème'),
         bullet('Compréhension des données'),
         bullet('Feature engineering'),
         bullet('Sélection du modèle'),
         bullet('Évaluation'),
         bullet('Production & monitoring'),
        ]
      ),

      pageBreak(),

      // ═══════════════════════════════════════════
      // PAGE 6 — MODÈLE ÉCONOMIQUE
      // ═══════════════════════════════════════════
      h1('5. Modèle Économique & Déploiement'),
      divider(C.gold2),

      h2('Infrastructure 100% gratuite'),
      para('AEGIS est conçu pour un coût fixe de 0 MAD/mois. Les seuls coûts sont proportionnels à l\'usage :'),
      space(1),

      new Table({
        width: { size: W, type: WidthType.DXA },
        columnWidths: [2600, 3000, 2400, 3340],
        rows: [
          new TableRow({ tableHeader: true, children: ['Service', 'Plan gratuit', 'Limite', 'URL'].map((h, i) => new TableCell({
            borders, shading: { fill: C.navy, type: ShadingType.CLEAR },
            width: { size: [2600,3000,2400,3340][i], type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 120, right: 120 },
            children: [new Paragraph({ children: [new TextRun({ text: h, font: 'Calibri', size: 19, bold: true, color: C.white })] })],
          }))}),
          ...([
            ['Netlify', 'Free Forever', '100 GB bande passante/mois', 'netlify.com'],
            ['Render.com', 'Free Web Service', '750 heures/mois, 512 MB RAM', 'render.com'],
            ['Supabase', 'Free Tier', '500 MB base de données', 'supabase.com'],
            ['GitHub', 'Free Public Repos', 'CI/CD automatique inclus', 'github.com'],
            ['Cloudflare', 'Free CDN', 'DDoS, SSL, Analytics', 'cloudflare.com'],
          ].map(([s, p, l, u], i) => new TableRow({ children: [s, p, l, u].map((v, j) => new TableCell({
            borders, shading: { fill: i % 2 === 0 ? C.light : C.white, type: ShadingType.CLEAR },
            width: { size: [2600,3000,2400,3340][j], type: WidthType.DXA },
            margins: { top: 80, bottom: 80, left: 120, right: 120 },
            children: [new Paragraph({ children: [new TextRun({ text: v, font: 'Calibri', size: 19, color: j === 0 ? C.shield : C.text, bold: j === 0 })] })],
          }))}))),
        ]
      }),

      space(2),
      h2('Coût OpenAI par usage'),
      twoCol(
        [new Paragraph({ children: [new TextRun({ text: 'GPT-4o (qualité max)', font: 'Calibri', size: 22, bold: true, color: C.shield })], spacing: { before: 80, after: 60 } }),
         bullet('1 session (45 min)  : ~0.05 MAD'),
         bullet('100 sessions/mois   : ~5 MAD'),
         bullet('1 000 sessions/mois : ~50 MAD'),
         bullet('10 000 sessions/mois: ~500 MAD'),
        ],
        [new Paragraph({ children: [new TextRun({ text: 'GPT-4o-mini (économique)', font: 'Calibri', size: 22, bold: true, color: C.shield })], spacing: { before: 80, after: 60 } }),
         bullet('1 session (45 min)  : ~0.003 MAD'),
         bullet('100 sessions/mois   : ~0.3 MAD'),
         bullet('1 000 sessions/mois : ~3 MAD'),
         bullet('10 000 sessions/mois: ~30 MAD'),
        ]
      ),

      space(2),
      h2('Opportunités de monétisation'),
      bullet('Abonnement RH (B2B) : 500-2 000 MAD/mois pour accès illimité à la plateforme'),
      bullet('Pay-per-use : 20-50 MAD par session d\'entretien pour PME'),
      bullet('Formation individuelle : 99-299 MAD/mois pour candidats en recherche d\'emploi'),
      bullet('Licence White-label : revendu sous votre marque à des cabinets RH'),
      bullet('Certification AEGIS : badge vérifiable vendu aux candidats'),
      bullet('Data insights : rapports de marché anonymisés vendus aux DRH'),

      pageBreak(),

      // ═══════════════════════════════════════════
      // PAGE 7 — GUIDE DE DÉPLOIEMENT
      // ═══════════════════════════════════════════
      h1('6. Guide de Déploiement Complet'),
      divider(C.gold2),

      h2('Option A — Frontend seul (5 minutes)'),
      para('La méthode la plus rapide pour avoir AEGIS en ligne aujourd\'hui :'),
      space(1),
      numbered('Allez sur https://app.netlify.com/drop'),
      numbered('Glissez-déposez le fichier AEGIS.html dans la zone de dépôt'),
      numbered('Netlify génère une URL publique HTTPS en 30 secondes'),
      numbered('Personnalisez l\'URL (ex: aegis-interview.netlify.app) depuis le dashboard'),
      numbered('Partagez l\'URL avec vos clients — AEGIS est opérationnel'),
      space(1),
      colorBlock('⏱ Temps total : 5 minutes | Coût : 0 MAD', C.light, C.navy, 20),

      space(2),
      h2('Option B — Stack complète avec backend (20 minutes)'),
      numbered('Créez un compte GitHub (gratuit) sur github.com'),
      numbered('Créez un nouveau repository "aegis-backend" et poussez le code backend'),
      numbered('Créez un compte Render.com et connectez votre repository GitHub'),
      numbered('Ajoutez la variable d\'environnement OPENAI_API_KEY dans Render'),
      numbered('Déployez — Render crée automatiquement https://aegis-backend.onrender.com'),
      numbered('Mettez à jour l\'URL du backend dans votre AEGIS.html'),
      numbered('Redéployez le frontend sur Netlify'),
      space(1),
      colorBlock('⏱ Temps total : 20 minutes | Coût : 0 MAD/mois (hors API)', C.light, C.navy, 20),

      space(2),
      h2('PowerShell — Automatisation complète'),
      para('Un script PowerShell unique automatise tout le déploiement :'),
      space(1),
      new Paragraph({ children: [
        new TextRun({ text: '# Vérifier l\'environnement\n.\\AEGIS_Deploy.ps1 -Mode check\n\n# Déployer le frontend uniquement\n.\\AEGIS_Deploy.ps1 -Mode frontend\n\n# Déployer backend + générer fichiers\n.\\AEGIS_Deploy.ps1 -Mode backend\n\n# Tout déployer d\'un coup\n.\\AEGIS_Deploy.ps1 -Mode all\n\n# Mode local pour tester\n.\\AEGIS_Deploy.ps1 -Mode local', font: 'Courier New', size: 18, color: C.shield }),
      ], indent: { left: 400 }, spacing: { before: 80, after: 80 } }),

      pageBreak(),

      // ═══════════════════════════════════════════
      // PAGE 8 — SCRIPT DE VENTE
      // ═══════════════════════════════════════════
      h1('7. Script de Vente — Pitch Client'),
      divider(C.gold2),

      colorBlock(
        '📋 Ce script est conçu pour une présentation de 15 minutes à un DRH, directeur de recrutement, ou cabinet RH.',
        C.cream, C.navy, 20
      ),
      space(2),

      h2('OUVERTURE — La Question Provocatrice (2 min)'),
      colorBlock(
        '"Combien de candidats ont passé votre processus de recrutement cette année ?\n[Pause] Et parmi eux, combien pensez-vous ont utilisé ChatGPT pendant l\'entretien en ligne ?"\n\n[Attendre la réponse — généralement surprise ou inconfort]\n\n"Selon une étude récente, c\'est 72%. Pas pour tricher — ils appellent ça \'se préparer\'. Le problème, c\'est que vous, vous payez pour évaluer LEUR compétence, pas celle de l\'IA."',
        C.light, C.navy, 20
      ),
      space(2),

      h2('LE PROBLÈME — Rendre le coût visible (3 min)'),
      colorBlock(
        '"Laissez-moi vous donner un chiffre concret. Un mauvais recrutement coûte en moyenne 3 à 6 mois de salaire : onboarding, formation, perte de productivité, et remplacement.\n\n[Si DRH d\'une grande entreprise :]\n\'Sur 50 recrutements tech/an, si seulement 20% sont suboptimaux à cause de triche ou d\'évaluation biaisée, vous perdez entre 500 000 et 1 500 000 MAD par an.\'\n\nNous n\'inventons pas un problème — nous donnons un nom et une solution à quelque chose que vous ressentez déjà."',
        C.light, C.navy, 20
      ),
      space(2),

      h2('LA SOLUTION — Présenter AEGIS (5 min)'),
      colorBlock(
        '"AEGIS est notre plateforme d\'entretien IA. Le nom vient du bouclier divin de Zeus — protéger l\'authenticité du recrutement.\n\nVoilà ce qu\'il fait concrètement :\n\n• Un candidat passe son entretien sur AEGIS — questions posées par GPT-4o en temps réel\n• Pendant tout l\'entretien, 8 systèmes de surveillance tournent en arrière-plan\n• S\'il ouvre ChatGPT dans un autre onglet → détecté et loggé\n• S\'il colle une réponse copiée → détecté\n• S\'il utilise le split-screen → détecté\n• S\'il utilise le texte généré par IA → analysé par NLP et signalé\n\nÀ la fin, vous recevez deux choses :\n1. Un score de compétence sur 100, avec détail par dimension\n2. Un rapport d\'intégrité avec le log complet de chaque événement suspect\n\nVous décidez ensuite avec des données — pas des intuitions."',
        C.light, C.navy, 20
      ),
      space(2),

      h2('LES OBJECTIONS — Réponses préparées (3 min)'),
      space(1),
      h3('Objection 1 : "Nos entretiens sont déjà en présentiel"'),
      para('"Parfait — AEGIS est alors votre première ligne de screening. Avant d\'inviter 20 candidats en présentiel, filtrez avec AEGIS. Vous n\'en garderez que les 5 meilleurs — authentifiés et scorés objectivement. Vous économisez du temps, et vos entretiens présentiel gagnent en qualité."', { italic: true, color: C.stone }),
      space(1),
      h3('Objection 2 : "On a déjà un ATS"'),
      para('"Excellent — AEGIS s\'intègre après votre ATS. Il prend les candidats shortlistés et ajoute une couche d\'évaluation IA structurée avant l\'entretien humain. C\'est complémentaire, pas concurrent."', { italic: true, color: C.stone }),
      space(1),
      h3('Objection 3 : "C\'est cher ?"'),
      para('"Le déploiement complet coûte 0 MAD/mois. Vous ne payez que la clé API OpenAI — environ 50 MAD pour 1 000 entretiens. Comparez ça au coût d\'un mauvais recrutement."', { italic: true, color: C.stone }),
      space(1),
      h3('Objection 4 : "Les candidats peuvent contourner le système"'),
      para('"Toute surveillance peut être contournée par quelqu\'un de très déterminé. Mais la réalité : 95% des candidats ne savent même pas que le monitoring existe. Et pour les 5% qui contournent — le fait même qu\'ils investissent autant d\'énergie à tricher vous dit quelque chose sur leur caractère, non ?"', { italic: true, color: C.stone }),

      space(2),
      h2('CLOSING — L\'appel à l\'action (2 min)'),
      colorBlock(
        '"Je vous propose ceci : laissez-moi vous faire une démo en direct — 15 minutes, avec un vrai candidat fictif.\n\nVous verrez en temps réel : les questions posées par AEGIS, le scoring en direct, et — si vous essayez de tricher — les violations détectées et loggées.\n\nDeux questions avant de terminer :\nCombiende recrutements tech avez-vous prévu ce trimestre ?\nÊtes-vous disponible jeudi ou vendredi pour cette démo ?"',
        C.navy, C.white, 20
      ),

      pageBreak(),

      // ═══════════════════════════════════════════
      // PAGE 9 — ROADMAP & CONTACT
      // ═══════════════════════════════════════════
      h1('8. Roadmap & Prochaines Fonctionnalités'),
      divider(C.gold2),

      twoCol(
        [h3('V2.0 — Disponible maintenant', C.green + '88'),
         bullet('Entretiens IA streaming GPT-4o'),
         bullet('8 couches de surveillance anti-triche'),
         bullet('4 types : Behavioral, System Design, Coding, ML'),
         bullet('Scoring Function Calling (sans hallucination)'),
         bullet('Rapport d\'intégrité détaillé'),
         bullet('Analytics et historique complets'),
         bullet('Déploiement 100% gratuit'),
        ],
        [h3('V3.0 — Q3 2025', C.gold),
         bullet('Entretiens vocaux (Whisper + TTS)'),
         bullet('Webcam eye-tracking (attention monitoring)'),
         bullet('Vérification d\'identité biométrique'),
         bullet('API employeur / intégration ATS'),
         bullet('Certification blockchain immuable'),
         bullet('Dashboard multi-entreprises'),
         bullet('Benchmarking marché (percentile sectoriel)'),
        ]
      ),

      space(3),
      divider(C.gold2),
      space(2),

      colorBlock('AEGIS — The Shield of Authentic Hiring', C.navy, C.white, 32),
      space(1),
      new Paragraph({ 
        children: [new TextRun({ text: '🛡  Protégez vos recrutements. Mesurez ce qui compte. Recrutez avec certitude.', font: 'Calibri', size: 24, bold: true, color: C.shield, italic: true })],
        alignment: AlignmentType.CENTER, spacing: { before: 120, after: 120 } 
      }),
      space(2),
      infoTable([
        ['Email',       'contact@aegis-platform.com'],
        ['WhatsApp',    '+212 6XX XXX XXX'],
        ['Démo live',   'https://aegis-interview.netlify.app'],
        ['GitHub',      'github.com/votre-org/aegis'],
        ['LinkedIn',    'linkedin.com/company/aegis-platform'],
        ['Documentation','docs.aegis-platform.com'],
      ]),

    ]
  }]
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync('AEGIS_Guide_Client.docx', buf);
  console.log('✓ AEGIS_Guide_Client.docx created');
});
