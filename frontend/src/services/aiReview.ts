export interface AIFinding {
  title: string
  explanation: string
  impact: string
  recommendation: string
  corrected_code: string
}

export interface AIReview {
  summary: string
  risk_level: 'low' | 'medium' | 'high' | 'critical'
  findings: AIFinding[]
  best_practices: string[]
}

export interface AIReviewResult {
  status:
    | 'success'
    | 'disabled'
    | 'unavailable'
    | 'empty_input'
    | 'input_too_large'

  source: 'static_analysis' | 'generative_ai'
  review: AIReview | null
}
