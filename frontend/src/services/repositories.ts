import type { Repository } from '../types/repository'

const STORAGE_KEY = 'codeguard-repositories'

export function getRepositories(): Repository[] {
  try {
    const data = localStorage.getItem(STORAGE_KEY)
    const parsed = data ? JSON.parse(data) : []
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

export function saveRepositories(
  repositories: Repository[]
) {
  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(repositories)
  )
}

export function parseRepositoryUrl(input: string) {
  const url = new URL(input.trim())

  if (
    url.protocol !== 'https:' ||
    url.hostname !== 'github.com' ||
    url.username ||
    url.password ||
    url.port ||
    url.search ||
    url.hash
  ) {
    throw new Error('Enter a valid HTTPS GitHub repository URL.')
  }

  const parts = url.pathname
    .split('/')
    .filter(Boolean)

  if (parts.length !== 2) {
    throw new Error('Use the format https://github.com/owner/repository')
  }

  const owner = parts[0]
  const name = parts[1].replace(/\.git$/, '')

  if (
    !/^[a-zA-Z0-9-]+$/.test(owner) ||
    !/^[a-zA-Z0-9_.-]+$/.test(name) ||
    name === '.' ||
    name === '..'
  ) {
    throw new Error('Invalid repository name or owner.')
  }

  return {
    owner,
    name,
    url: `https://github.com/${owner}/${name}`,
  }
}
