interface Props {
  enabled: boolean
  onChange: (enabled: boolean) => void
}

export default function AIReviewToggle({
  enabled,
  onChange,
}: Props) {
  return (
    <div style={{
      padding: '14px',
      border: '1px solid #64748b',
      borderRadius: '10px',
      marginBottom: '12px'
    }}>
      <label style={{
        display: 'flex',
        alignItems: 'center',
        gap: '10px',
        cursor: 'pointer'
      }}>
        <input
          type="checkbox"
          checked={enabled}
          onChange={(event) =>
            onChange(event.target.checked)
          }
        />
        <strong>Generative AI Review</strong>
      </label>

      <p style={{
        fontSize: '12px',
        opacity: 0.75,
        marginTop: '8px'
      }}>
        Optional AI-powered security explanations and
        code improvements. When enabled, submitted code
        may be sent to the configured AI provider.
        Do not submit confidential code or credentials.
      </p>
    </div>
  )
}
