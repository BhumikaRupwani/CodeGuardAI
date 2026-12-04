export interface DependencyUpgrade {
  package: string
  current_version: string
  fixed_versions: string[]
  status: string
  recommendation: string
}

export interface Vulnerability {
  id: string
  cve_ids: string[]
  aliases: string[]
  summary: string
  details: string
  cvss_score: number | null
  severity: string
  published: string | null
  modified: string | null
  references: {
    type: string
    url: string
  }[]
  upgrade: DependencyUpgrade
}

export interface Dependency {
  name: string
  ecosystem: string
  version: string | null
  constraint?: string
  exact_version: boolean
  status: string
  vulnerability_count: number
  vulnerabilities: Vulnerability[]
  direct?: boolean | null
  dependency_type?: string
}

export interface DependencySummary {
  total_dependencies: number
  scanned_packages: number
  vulnerable_packages: number
  unresolved_packages: number
  failed_packages: number
  skipped_by_limit: number
  total_vulnerabilities: number
  severity_counts: Record<string, number>
  coverage_percent: number
  partial_scan: boolean
}

export interface DependencyReport {
  filename: string
  source: string
  summary: DependencySummary
  dependencies: Dependency[]
  errors: {
    package: string
    version: string
    error: string
  }[]
  parser_warnings: Record<string, unknown>[]
}

export interface RepositoryDependencyReport {
  repository: {
    name: string
    full_name: string
    url: string
    default_branch: string
  }
  source: string
  summary: DependencySummary & {
    discovered_manifests: number
    supported_manifests: number
    scanned_manifests: number
    failed_manifests: number
  }
  manifests: DependencyReport[]
  errors: {
    path: string
    error: string
  }[]
}

async function request<T>(
  endpoint: string,
  body: Record<string, unknown>
): Promise<T> {
  const response = await fetch(
    `/api/v1/dependencies/${endpoint}`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(body)
    }
  )

  const data = await response.json()

  if (!response.ok) {
    throw new Error(
      typeof data.detail === 'string'
        ? data.detail
        : 'Dependency scanning failed'
    )
  }

  return data as T
}

export function scanDependencies(
  filename: string,
  content: string,
  maxPackages = 20
): Promise<DependencyReport> {
  return request<DependencyReport>('scan', {
    filename,
    content,
    max_packages: maxPackages
  })
}

export function scanRepositoryDependencies(
  url: string,
  maxManifests = 2,
  maxPackages = 10
): Promise<RepositoryDependencyReport> {
  return request<RepositoryDependencyReport>('repository', {
    url,
    max_manifests: maxManifests,
    max_packages: maxPackages
  })
}
export interface LicensePackage {
  package: string
  version: string | null
  license: string | null
  spdx_id: string | null
  category: string
  risk: string
  status: string
  metadata_status?: string
}

export interface LicenseSummary {
  total_packages: number
  identified_licenses: number
  unknown_licenses: number
  packages_requiring_review: number
  license_distribution: Record<string, number>
  coverage_percent: number
  scanned_packages: number
  failed_metadata_requests: number
  skipped_by_limit: number
  partial_scan: boolean
}

export interface LicenseReport {
  filename: string
  source: string
  summary: LicenseSummary
  packages: LicensePackage[]
  findings: {
    package: string
    version: string | null
    license: string | null
    category: string
    finding: string
    status: string
  }[]
  metadata_errors: {
    package: string
    version: string
    error: string
  }[]
  parser_warnings: Record<string, unknown>[]
}

export function scanDependencyLicenses(
  filename: string,
  content: string,
  maxPackages = 20
): Promise<LicenseReport> {
  return request<LicenseReport>('license-scan', {
    filename,
    content,
    max_packages: maxPackages
  })
}