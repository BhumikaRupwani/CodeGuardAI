export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface AssistantReference {
  cwe_id: string
  title: string
}

export interface AssistantRequest {
  question: string
  code?: string
  language?: string
  history?: ChatMessage[]
  use_ai?: boolean
}

export interface AssistantResponse {
  status: string
  answer: string
  source: 'knowledge_base' | 'generative_ai' | 'system'
  history: ChatMessage[]
  references: AssistantReference[]
}

export async function askAssistant(
  request: AssistantRequest
): Promise<AssistantResponse> {
  const response = await fetch('/api/v1/assistant/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(request)
  })

  if (!response.ok) {
    throw new Error(
      `Assistant request failed (${response.status})`
    )
  }

  return response.json()
}
