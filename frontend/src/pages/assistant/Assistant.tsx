import { useState } from 'react'
import { askAssistant } from '../../services/assistant'
import type {
  ChatMessage,
  AssistantReference
} from '../../services/assistant'

export default function Assistant() {
  const [question, setQuestion] = useState('')
  const [code, setCode] = useState('')
  const [language, setLanguage] = useState('python')
  const [history, setHistory] = useState<ChatMessage[]>([])
  const [references, setReferences] = useState<AssistantReference[]>([])
  const [useAI, setUseAI] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [source, setSource] = useState('')

  async function sendMessage() {
    if (!question.trim() || loading) return

    setLoading(true)
    setError('')

    try {
      const result = await askAssistant({
        question,
        code,
        language,
        history,
        use_ai: useAI
      })

      if (result.status !== 'success') {
        setError(result.answer)
        return
      }

      setHistory(result.history)
      setReferences(result.references)
      setSource(result.source)
      setQuestion('')
    } catch {
      setError('Unable to connect to the AI assistant.')
    } finally {
      setLoading(false)
    }
  }

  function clearChat() {
    setHistory([])
    setReferences([])
    setSource('')
    setError('')
  }

  return (
    <main style={{ padding: '24px' }}>
      <h1>CodeGuardAI Assistant</h1>

      <p>
        Ask questions about programming, debugging,
        vulnerabilities and secure coding practices.
      </p>

      <div style={{
        display: 'flex',
        gap: '12px',
        flexWrap: 'wrap',
        marginBottom: '20px'
      }}>
        <select
          value={language}
          onChange={e => setLanguage(e.target.value)}
          disabled={loading}
        >
          <option value="python">Python</option>
          <option value="javascript">JavaScript</option>
        </select>

        <button onClick={clearChat} disabled={loading}>
          Clear Conversation
        </button>
      </div>

      <label>
        <input
          type="checkbox"
          checked={useAI}
          disabled={loading}
          onChange={e => setUseAI(e.target.checked)}
        />
        {' '}Enable Generative AI
      </label>

      <p style={{ fontSize: '12px', opacity: 0.75 }}>
        When enabled, questions, code and conversation
        history may be sent to the configured AI provider.
        Never submit confidential information or credentials.
      </p>

      <textarea
        value={code}
        onChange={e => setCode(e.target.value)}
        placeholder="Optional: Paste your source code here"
        maxLength={20000}
        disabled={loading}
        style={{
          width: '100%',
          minHeight: '120px',
          padding: '12px',
          boxSizing: 'border-box',
          fontFamily: 'monospace'
        }}
      />

      <section style={{
        minHeight: '300px',
        maxHeight: '550px',
        overflowY: 'auto',
        border: '1px solid #475569',
        borderRadius: '12px',
        padding: '16px',
        margin: '20px 0'
      }}>
        {history.length === 0 && (
          <p>Start by asking a security or coding question.</p>
        )}

        {history.map((message, index) => (
          <article key={index} style={{
            padding: '14px',
            marginBottom: '12px',
            border: '1px solid #475569',
            borderRadius: '10px'
          }}>
            <strong>
              {message.role === 'user'
                ? 'You'
                : 'CodeGuardAI'}
            </strong>

            <p style={{
              whiteSpace: 'pre-wrap',
              overflowWrap: 'anywhere'
            }}>
              {message.content}
            </p>
          </article>
        ))}

        {loading && <p>Analyzing your question...</p>}
      </section>

      {source && (
        <p>
          Response source: {
            source === 'generative_ai'
              ? 'Generative AI'
              : 'Security Knowledge Base'
          }
        </p>
      )}

      {references.length > 0 && (
        <section>
          <h3>Security References</h3>
          {references.map(reference => (
            <p key={reference.cwe_id}>
              <a
                href={
                  'https://cwe.mitre.org/data/definitions/'
                  + reference.cwe_id.replace('CWE-', '')
                  + '.html'
                }
                target="_blank"
                rel="noopener noreferrer"
              >
                {reference.cwe_id}: {reference.title}
              </a>
            </p>
          ))}
        </section>
      )}

      {error && (
        <p role="alert" style={{ color: '#ef4444' }}>
          {error}
        </p>
      )}

      <textarea
        value={question}
        onChange={e => setQuestion(e.target.value)}
        placeholder="Ask CodeGuardAI a question..."
        maxLength={4000}
        disabled={loading}
        style={{
          width: '100%',
          minHeight: '90px',
          padding: '12px',
          boxSizing: 'border-box'
        }}
      />

      <button
        onClick={sendMessage}
        disabled={loading || !question.trim()}
        style={{
          padding: '12px 24px',
          marginTop: '12px'
        }}
      >
        {loading ? 'Processing...' : 'Send Message'}
      </button>
    </main>
  )
}
