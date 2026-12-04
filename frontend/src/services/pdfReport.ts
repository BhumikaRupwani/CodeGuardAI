import { jsPDF } from 'jspdf'
import autoTable from 'jspdf-autotable'

import type { AnalyticsEntry } from './analyticsHistory'

import {
  calculateAnalytics,
  getRepositoryComparisons,
  scanLabels
} from './analytics'

export function downloadPDF(history: AnalyticsEntry[]) {
  const doc = new jsPDF()
  const stats = calculateAnalytics(history)
  const repositories = getRepositoryComparisons(history)

  const pageWidth = doc.internal.pageSize.getWidth()

  // Report header
  doc.setFillColor(15, 23, 42)
  doc.rect(0, 0, pageWidth, 42, 'F')

  doc.setTextColor(255, 255, 255)
  doc.setFontSize(24)
  doc.text('CodeGuardAI', 14, 17)

  doc.setFontSize(13)
  doc.text('Security Intelligence Report', 14, 27)

  doc.setFontSize(9)
  doc.text(
    `Generated: ${new Date().toISOString()}`,
    14,
    35
  )

  // Executive summary
  doc.setTextColor(15, 23, 42)
  doc.setFontSize(15)
  doc.text('Executive Summary', 14, 54)

  autoTable(doc, {
    startY: 59,
    head: [['Metric', 'Value']],
    body: [
      ['Total Scans', stats.totalScans],
      ['Reported Findings', stats.totalIssues],
      ['Critical Findings', stats.criticalIssues],
      ['High Severity Findings', stats.highIssues],
      ['Average Security Score', stats.averageSecurityScore ?? 'N/A'],
      ['Average Coverage', stats.averageCoverage === null
        ? 'N/A'
        : `${stats.averageCoverage}%`],
      ['Partial Scans', stats.partialScans]
    ],
    theme: 'striped',
    headStyles: {
      fillColor: [15, 118, 150]
    }
  })

  // Severity distribution
  autoTable(doc, {
    head: [['Severity', 'Reported Findings']],
    body: Object.entries(stats.severityCounts)
      .map(([severity, count]) => [
        severity.toUpperCase(),
        count
      ]),
    theme: 'striped',
    headStyles: {
      fillColor: [15, 118, 150]
    },
    margin: { top: 15 }
  })

  // Repository comparisons
  if (repositories.length > 0) {
    doc.addPage()

    doc.setFontSize(15)
    doc.text('Repository Security Comparison', 14, 20)

    autoTable(doc, {
      startY: 27,
      head: [[
        'Repository',
        'Score',
        'Findings',
        'Coverage',
        'Status'
      ]],
      body: repositories.map(repo => [
        repo.repository,
        repo.score ?? 'N/A',
        repo.issues,
        repo.coverage === null
          ? 'N/A'
          : `${repo.coverage}%`,
        repo.partial === null
          ? 'N/A'
          : repo.partial
            ? 'Partial'
            : 'Complete'
      ]),
      theme: 'striped',
      headStyles: {
        fillColor: [15, 118, 150]
      },
      styles: { fontSize: 9 }
    })
  }

  // Individual scan history
  doc.addPage()

  doc.setFontSize(15)
  doc.text('Scan History', 14, 20)

  autoTable(doc, {
    startY: 27,
    head: [[
      'Date (UTC)',
      'Scan Type',
      'Target',
      'Findings',
      'Score'
    ]],
    body: history.map(entry => [
      entry.scannedAt.slice(0, 10),
      scanLabels[entry.type],
      entry.target,
      entry.totalIssues,
      entry.securityScore ?? 'N/A'
    ]),
    theme: 'striped',
    headStyles: {
      fillColor: [15, 118, 150]
    },
    styles: {
      fontSize: 8,
      overflow: 'linebreak'
    }
  })

  // Report limitations
  doc.addPage()

  doc.setFontSize(15)
  doc.text('Report Methodology and Limitations', 14, 20)

  doc.setFontSize(11)

  const disclaimer = [
    'This report is generated from retained browser scan history.',
    'Repeated findings across scans are counted separately.',
    'Security scores are heuristic and are not security certifications.',
    'Partial scans may not cover all repository files or dependencies.',
    'Dependency findings represent package-advisory occurrences, not unique CVEs.',
    'A scan with no detected findings does not guarantee security.'
  ]

  let y = 32

  for (const paragraph of disclaimer) {
    const lines = doc.splitTextToSize(paragraph, 180)
    doc.text(lines, 14, y)
    y += lines.length * 6 + 5
  }

  // Page numbering
  const totalPages = doc.getNumberOfPages()

  for (let page = 1; page <= totalPages; page++) {
    doc.setPage(page)

    doc.setFontSize(8)
    doc.setTextColor(100, 116, 139)

    doc.text(
      'CodeGuardAI | Security Intelligence Report',
      14,
      287
    )

    doc.text(
      `Page ${page} of ${totalPages}`,
      pageWidth - 14,
      287,
      { align: 'right' }
    )
  }

  const date = new Date().toISOString().slice(0, 10)

  doc.save(`CodeGuardAI-Security-Report-${date}.pdf`)
}
