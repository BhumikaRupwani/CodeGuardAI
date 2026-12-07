import api from "./api";
export interface RepositoryIssue {
  line?: number;
  type: string;
  message: string;
  severity: string;
}

export interface RepositoryFile {
  path: string;
  language: string;
  size: number;
  lines: number;
  issue_count: number;
  issues: RepositoryIssue[];
}

export interface RepositoryReport {
  repository: {
    name: string;
    full_name: string;
    description: string | null;
    url: string;
    language: string | null;
    default_branch: string;
    stars: number;
    forks: number;
  };

  summary: {
    supported_files: number;
    analyzed_files: number;
    failed_files: number;
    total_lines: number;
    total_issues: number;
    affected_files: number;
    severity_counts: Record<string, number>;
    language_counts: Record<string, number>;
    partial_analysis: boolean;
  };

  security: {
    score: number | null;
    grade: string;
    risk_level: string;
    coverage_percent: number;
    partial_analysis: boolean;
  };

  files: RepositoryFile[];

  errors: {
    path: string;
    error: string;
  }[];
}


export async function analyzeRepository(
  url: string,
  maxFiles = 10
): Promise<RepositoryReport> {
  try {
    const response = await api.post<RepositoryReport>(
  "/repository/analyze",
  {
    url,
    max_files: maxFiles,
  },
  {
    timeout: 120000,
  }
);

    return response.data;
  } catch (error: any) {
    const message =
      error.response?.data?.detail ||
      error.message ||
      "Repository analysis failed.";

    throw new Error(message);
  }
}
