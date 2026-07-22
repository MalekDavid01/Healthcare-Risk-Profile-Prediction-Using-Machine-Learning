import { useState } from 'react'
import type { FormEvent } from 'react'
import {
  getDatasetInfo,
  getKSelection,
  performClustering,
  getClusterSummaries,
  predictPatient,
  type ClusterSummary,
  type DatasetInfo,
  type KSelectionResult,
  type PredictionResult,
} from './api'
import './App.css'

type ClusteringResponse = {
  n_clusters: number
  train_accuracy: number
  test_accuracy: number
  cluster_sizes: Record<string, number>
}

type PatientForm = {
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
}

const initialPatient: PatientForm = {
  age_years: 45,
  gender: 1,
  height: 175,
  weight: 75,
  ap_hi: 120,
  ap_lo: 80,
  cholesterol: 1,
  gluc: 1,
  smoke: 0,
  alco: 0,
  active: 1,
}

function App() {
  const [datasetInfo, setDatasetInfo] = useState<DatasetInfo | null>(null)
  const [kSelection, setKSelection] = useState<KSelectionResult[]>([])
  const [clusterResult, setClusterResult] = useState<ClusteringResponse | null>(null)
  const [clusterSummaries, setClusterSummaries] = useState<ClusterSummary | null>(null)
  const [prediction, setPrediction] = useState<PredictionResult | null>(null)
  const [patient, setPatient] = useState<PatientForm>(initialPatient)

  const [clusterK, setClusterK] = useState(4)
  const [loadingInfo, setLoadingInfo] = useState(false)
  const [loadingK, setLoadingK] = useState(false)
  const [loadingCluster, setLoadingCluster] = useState(false)
  const [loadingPrediction, setLoadingPrediction] = useState(false)
  const [error, setError] = useState('')

  const loadDatasetInfo = async () => {
    setLoadingInfo(true)
    setError('')
    try {
      const data = await getDatasetInfo()
      setDatasetInfo(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load dataset info')
    } finally {
      setLoadingInfo(false)
    }
  }

  const loadKSelection = async () => {
    setLoadingK(true)
    setError('')
    try {
      const data = await getKSelection(6)
      setKSelection(data.results)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load k selection')
    } finally {
      setLoadingK(false)
    }
  }

  const runClustering = async () => {
    setLoadingCluster(true)
    setError('')
    try {
      const [clustering, summaries] = await Promise.all([
        performClustering(clusterK),
        getClusterSummaries(),
      ])
      setClusterResult(clustering)
      setClusterSummaries(summaries)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to run clustering')
    } finally {
      setLoadingCluster(false)
    }
  }

  const submitPrediction = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setLoadingPrediction(true)
    setError('')
    try {
      const result = await predictPatient(patient)
      setPrediction(result)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to predict')
    } finally {
      setLoadingPrediction(false)
    }
  }

  const updatePatient = (name: keyof PatientForm, value: number) => {
    setPatient((previous) => ({ ...previous, [name]: value }))
  }

  return (
    <main className="page">
      <header className="hero">
        <h1>Healthcare Data Analytics Dashboard</h1>
        <p>React frontend connected to FastAPI machine learning backend.</p>
      </header>

      {error && <div className="error">{error}</div>}

      <section className="panel">
        <h2>1) Dataset Status</h2>
        <button type="button" onClick={loadDatasetInfo} disabled={loadingInfo}>
          {loadingInfo ? 'Loading...' : 'Load Dataset Info'}
        </button>
        {datasetInfo && (
          <div className="grid three">
            <div className="metric">
              <span>Raw rows</span>
              <strong>{datasetInfo.raw_rows}</strong>
            </div>
            <div className="metric">
              <span>Cleaned rows</span>
              <strong>{datasetInfo.cleaned_rows}</strong>
            </div>
            <div className="metric">
              <span>Rows removed</span>
              <strong>{datasetInfo.rows_removed}</strong>
            </div>
          </div>
        )}
      </section>

      <section className="panel">
        <h2>2) K Selection</h2>
        <button type="button" onClick={loadKSelection} disabled={loadingK}>
          {loadingK ? 'Computing...' : 'Evaluate K (2..6)'}
        </button>
        {kSelection.length > 0 && (
          <table>
            <thead>
              <tr>
                <th>K</th>
                <th>Inertia</th>
                <th>Silhouette</th>
              </tr>
            </thead>
            <tbody>
              {kSelection.map((row) => (
                <tr key={row.k}>
                  <td>{row.k}</td>
                  <td>{row.inertia.toFixed(2)}</td>
                  <td>{row.silhouette.toFixed(4)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section className="panel">
        <h2>3) Train Clustering + Classifier</h2>
        <div className="row">
          <label htmlFor="clusterK">Clusters</label>
          <input
            id="clusterK"
            type="number"
            min={2}
            max={10}
            value={clusterK}
            onChange={(event) => setClusterK(Number(event.target.value))}
          />
          <button type="button" onClick={runClustering} disabled={loadingCluster}>
            {loadingCluster ? 'Training...' : 'Run'}
          </button>
        </div>
        {clusterResult && (
          <>
            <div className="grid two">
              <div className="metric">
                <span>Train accuracy</span>
                <strong>{(clusterResult.train_accuracy * 100).toFixed(2)}%</strong>
              </div>
              <div className="metric">
                <span>Test accuracy</span>
                <strong>{(clusterResult.test_accuracy * 100).toFixed(2)}%</strong>
              </div>
            </div>
            <h3>Cluster sizes</h3>
            <ul>
              {Object.entries(clusterResult.cluster_sizes).map(([name, size]) => (
                <li key={name}>
                  {name}: {size}
                </li>
              ))}
            </ul>
          </>
        )}
        {clusterSummaries && (
          <>
            <h3>Cluster summaries</h3>
            <ul>
              {Object.entries(clusterSummaries).map(([name, details]) => (
                <li key={name}>
                  <strong>{name}</strong>: {details.summary_text}
                </li>
              ))}
            </ul>
          </>
        )}
      </section>

      <section className="panel">
        <h2>4) New Patient Prediction</h2>
        <form className="grid three" onSubmit={submitPrediction}>
          <label>
            Age
            <input
              type="number"
              value={patient.age_years}
              onChange={(event) => updatePatient('age_years', Number(event.target.value))}
            />
          </label>
          <label>
            Gender (1/2)
            <input
              type="number"
              min={1}
              max={2}
              value={patient.gender}
              onChange={(event) => updatePatient('gender', Number(event.target.value))}
            />
          </label>
          <label>
            Height
            <input
              type="number"
              value={patient.height}
              onChange={(event) => updatePatient('height', Number(event.target.value))}
            />
          </label>
          <label>
            Weight
            <input
              type="number"
              value={patient.weight}
              onChange={(event) => updatePatient('weight', Number(event.target.value))}
            />
          </label>
          <label>
            Systolic BP
            <input
              type="number"
              value={patient.ap_hi}
              onChange={(event) => updatePatient('ap_hi', Number(event.target.value))}
            />
          </label>
          <label>
            Diastolic BP
            <input
              type="number"
              value={patient.ap_lo}
              onChange={(event) => updatePatient('ap_lo', Number(event.target.value))}
            />
          </label>
          <label>
            Cholesterol (1-3)
            <input
              type="number"
              min={1}
              max={3}
              value={patient.cholesterol}
              onChange={(event) => updatePatient('cholesterol', Number(event.target.value))}
            />
          </label>
          <label>
            Glucose (1-3)
            <input
              type="number"
              min={1}
              max={3}
              value={patient.gluc}
              onChange={(event) => updatePatient('gluc', Number(event.target.value))}
            />
          </label>
          <label>
            Smoke (0/1)
            <input
              type="number"
              min={0}
              max={1}
              value={patient.smoke}
              onChange={(event) => updatePatient('smoke', Number(event.target.value))}
            />
          </label>
          <label>
            Alcohol (0/1)
            <input
              type="number"
              min={0}
              max={1}
              value={patient.alco}
              onChange={(event) => updatePatient('alco', Number(event.target.value))}
            />
          </label>
          <label>
            Active (0/1)
            <input
              type="number"
              min={0}
              max={1}
              value={patient.active}
              onChange={(event) => updatePatient('active', Number(event.target.value))}
            />
          </label>
          <button type="submit" disabled={loadingPrediction}>
            {loadingPrediction ? 'Predicting...' : 'Predict'}
          </button>
        </form>
        {prediction && (
          <div className="result">
            <p>
              Similarity cluster: <strong>{prediction.similarity_cluster}</strong>
            </p>
            <p>
              Classifier cluster: <strong>{prediction.classifier_cluster}</strong>
            </p>
            <p>
              Confidence: <strong>{(prediction.classifier_confidence * 100).toFixed(2)}%</strong>
            </p>
            <p>{prediction.cluster_summary}</p>
          </div>
        )}
      </section>
    </main>
  )
}

export default App
