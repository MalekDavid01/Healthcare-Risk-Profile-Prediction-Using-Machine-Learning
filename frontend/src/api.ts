export type DatasetInfo = {
  raw_rows: number
  cleaned_rows: number
  rows_removed: number
  age_converted_from_days: boolean
  features_used: string[]
}

export type KSelectionResult = {
  k: number
  inertia: number
  silhouette: number
}

export type KSelectionResponse = {
  results: KSelectionResult[]
}

export type ClusteringResponse = {
  n_clusters: number
  train_accuracy: number
  test_accuracy: number
  cluster_sizes: Record<string, number>
}

export type ClusterSummary = Record<
  string,
  {
    summary_text: string
    size: number
    cardio_rate: number | null
    medians: Record<string, number>
  }
>

export type PredictionResult = {
  similarity_cluster: number
  classifier_cluster: number
  classifier_confidence: number
  similarity_scores: Array<{ cluster: number; distance: number; confidence: number }>
  cluster_summary: string
}

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://127.0.0.1:8000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init)
  if (!response.ok) {
    throw new Error(`API ${response.status}: ${response.statusText}`)
  }
  return response.json() as Promise<T>
}

export function getDatasetInfo(): Promise<DatasetInfo> {
  return request('/dataset/info')
}

export function getKSelection(maxK = 6): Promise<KSelectionResponse> {
  return request(`/clustering/k-selection?max_k=${maxK}`)
}

export function performClustering(nClusters: number): Promise<ClusteringResponse> {
  return request('/clustering/perform', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ n_clusters: nClusters }),
  })
}

export function getClusterSummaries(): Promise<ClusterSummary> {
  return request('/clusters/summaries')
}

export function predictPatient(payload: {
  age_years: number
  gender: number
  height: number
  weight: number
  ap_hi: number
  ap_lo: number
  cholesterol: number
  gluc: number
  smoke: number
  alco: number
  active: number
}): Promise<PredictionResult> {
  return request('/predict/patient', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}
