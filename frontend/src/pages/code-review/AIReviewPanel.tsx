import type { AIReviewResult } from '../../services/aiReview'

interface Props {
  result?: AIReviewResult
}

export default function AIReviewPanel({ result }: Props) {
  if (!result) return null

  if (result.status !== 'success' || !result.review) {
    return (
      <section style={{
        padding: '16px',
        border: '1px solid #64748b',
        borderRadius: '12px',
        marginTop: '16px'
      }}>
        <h3>Generative AI Review</h3>
        <p>
          {result.status === 'disabled'
            ? 'The AI provider is not configured.'
            : 'AI review is unavailable for this request.'}
        </p>
        <p>Static code analysis remains available.</p>
      </section>
    )
  }

  const review = result.review

  const colors = {
    low: '#22c55e',
    medium: '#eab308',
    high: '#f97316',
    critical: '#ef4444'
  }

  return (
    <section style={{
      padding: '20px',
      border: '1px solid #64748b',
      borderRadius: '12px',
      marginTop: '16px'
    }}>
      <h2>Generative AI Security Review</h2>

      <p style={{
        color: colors[review.risk_level],
        fontWeight: 700
      }}>
        Risk level: {review.risk_level.toUpperCase()}
      </p>

      <h3>Review Summary</h3>
      <p>{review.summary}</p>

      {review.findings.map((finding, index) => (
        <article key={index} style={{
          padding: '16px',
          border: '1px solid #475569',
          borderRadius: '10px',
          marginTop: '16px'
        }}>
          <h3>{finding.title}</h3>

          <h4>Explanation</h4>
          <p>{finding.explanation}</p>

          <h4>Security Impact</h4>
          <p>{finding.impact}</p>

          <h4>Recommendation</h4>
          <p>{finding.recommendation}</p>

          {finding.corrected_code && (
            <>
              <h4>Suggested Corrected Code</h4>
              <pre style={{
                padding: '14px',
                background: '#0f172a',
                color: '#e2e8f0',
                borderRadius: '8px',
                overflowX: 'auto'
              }}>
                <code>{finding.corrected_code}</code>
              </pre>
            </>
          )}
        </article>
      ))}

      <h3>Security Best Practices</h3>

      <ul>
        {review.best_practices.map((practice, index) => (
          <li key={index}>{practice}</li>
        ))}
      </ul>

      <small>
        AI-generated suggestions require manual
        verification before use in production.
      </small>
    </section>
  )
}
