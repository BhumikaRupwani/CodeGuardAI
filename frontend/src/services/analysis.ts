import type { AIReviewResult } from './aiReview'

export interface AnalysisIssue {
  line: number | null
  type: string
  message: string
  severity: string
  recommendation?: string
  suggested_fix?: string | null
  knowledge?: {
    cwe_id: string;
    title: string;
    explanation: string;
    impact: string;
    recommendation: string;
    reference: string;
  } | null;

}

export interface AnalysisResult {
  ai_review?: AIReviewResult
  status: string
  total_issues: number
  issues: AnalysisIssue[]
}

export async function analyzeCode(
  code: string,
  language: string = 'python',
  aiReview: boolean = false
): Promise<AnalysisResult> {
  const response = await fetch('/api/v1/analyze', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ code, language, ai_review: aiReview }),
  })

  if (!response.ok) {
    throw new Error(`Analysis failed: ${response.status}`)
  }

  return response.json()
}
