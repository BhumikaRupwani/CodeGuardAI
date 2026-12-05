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
  const response = await fetch(
    "/api/v1/repository/analyze",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        url,
        max_files: maxFiles
      })
    }
  );

 
const responseText = await response.text();

let data: any = {};

if (responseText.trim()) {
  try {
    data = JSON.parse(responseText);
  } catch {
    throw new Error(
      `Repository analysis returned an invalid response (HTTP ${response.status}).`
    );
  }
}

if (!response.ok) {
  throw new Error(
    typeof data.detail === "string"
      ? data.detail
      : "Repository analysis failed."
  );
}

if (!responseText.trim()) {
  throw new Error("Backend returned an empty response.");
}


  return data;
}
