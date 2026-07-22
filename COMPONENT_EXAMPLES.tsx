/**
 * Sample React page implementations for API integration
 * These examples show how to use the api.ts client in your pages
 */

// ============================================================================
// EXAMPLE 1: Overview Page (Dashboard Summary)
// ============================================================================

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import * as api from "@/lib/api";

export function OverviewPageExample() {
  const [datasetInfo, setDatasetInfo] = useState<api.DatasetInfo | null>(null);
  const [statistics, setStatistics] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const [info, stats] = await Promise.all([
          api.getDatasetInfo(),
          api.getDatasetStatistics(),
        ]);
        setDatasetInfo(info);
        setStatistics(stats);
        setError(null);
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Failed to load data"
        );
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  if (loading) return <div>Loading...</div>;
  if (error) return <div className="text-red-500">Error: {error}</div>;

  return (
    <div className="space-y-4">
      <h1 className="text-3xl font-bold">Healthcare Data Analytics</h1>

      <div className="grid grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle>Raw Rows</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{datasetInfo?.raw_rows}</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Cleaned Rows</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{datasetInfo?.cleaned_rows}</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Rows Removed</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{datasetInfo?.rows_removed}</p>
          </CardContent>
        </Card>
      </div>

      {statistics && (
        <Card>
          <CardHeader>
            <CardTitle>Cardiovascular Disease Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex gap-4">
              {Object.entries(statistics.cardio_distribution).map(
                ([key, value]: [string, any]) => (
                  <div key={key}>
                    <p className="font-semibold">{key}</p>
                    <p className="text-2xl">{value}</p>
                  </div>
                )
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

// ============================================================================
// EXAMPLE 2: NewPatientPrediction Page (Form + Results)
// ============================================================================

export function NewPatientPredictionPageExample() {
  const [formData, setFormData] = useState({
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
  });

  const [prediction, setPrediction] = useState<api.PredictionResult | null>(
    null
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleInputChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>
  ) => {
    const { name, value, type } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]:
        type === "number" || type === "select-one" ? Number(value) : value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setLoading(true);
      setError(null);
      const result = await api.predictPatient(formData);
      setPrediction(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to predict");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Patient Health Prediction</h1>

      <Card>
        <CardHeader>
          <CardTitle>Enter Patient Health Information</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium">Age (years)</label>
                <input
                  type="number"
                  name="age_years"
                  value={formData.age_years}
                  onChange={handleInputChange}
                  min="18"
                  max="100"
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                />
              </div>

              <div>
                <label className="block text-sm font-medium">Gender</label>
                <select
                  name="gender"
                  value={formData.gender}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                >
                  <option value={1}>Female</option>
                  <option value={2}>Male</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium">
                  Height (cm)
                </label>
                <input
                  type="number"
                  name="height"
                  value={formData.height}
                  onChange={handleInputChange}
                  min="120"
                  max="220"
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                />
              </div>

              <div>
                <label className="block text-sm font-medium">Weight (kg)</label>
                <input
                  type="number"
                  name="weight"
                  value={formData.weight}
                  onChange={handleInputChange}
                  min="35"
                  max="250"
                  step="0.1"
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                />
              </div>

              <div>
                <label className="block text-sm font-medium">
                  Systolic BP (ap_hi)
                </label>
                <input
                  type="number"
                  name="ap_hi"
                  value={formData.ap_hi}
                  onChange={handleInputChange}
                  min="70"
                  max="250"
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                />
              </div>

              <div>
                <label className="block text-sm font-medium">
                  Diastolic BP (ap_lo)
                </label>
                <input
                  type="number"
                  name="ap_lo"
                  value={formData.ap_lo}
                  onChange={handleInputChange}
                  min="40"
                  max="150"
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                />
              </div>

              <div>
                <label className="block text-sm font-medium">Cholesterol</label>
                <select
                  name="cholesterol"
                  value={formData.cholesterol}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                >
                  <option value={1}>Normal</option>
                  <option value={2}>Above Normal</option>
                  <option value={3}>Well Above Normal</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium">Glucose</label>
                <select
                  name="gluc"
                  value={formData.gluc}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                >
                  <option value={1}>Normal</option>
                  <option value={2}>Above Normal</option>
                  <option value={3}>Well Above Normal</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium">Smoker</label>
                <select
                  name="smoke"
                  value={formData.smoke}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                >
                  <option value={0}>No</option>
                  <option value={1}>Yes</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium">
                  Alcohol Consumption
                </label>
                <select
                  name="alco"
                  value={formData.alco}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                >
                  <option value={0}>No</option>
                  <option value={1}>Yes</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium">
                  Physically Active
                </label>
                <select
                  name="active"
                  value={formData.active}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded"
                >
                  <option value={0}>No</option>
                  <option value={1}>Yes</option>
                </select>
              </div>
            </div>

            <Button
              type="submit"
              disabled={loading}
              className="w-full"
            >
              {loading ? "Predicting..." : "Predict Cluster"}
            </Button>
          </form>
        </CardContent>
      </Card>

      {error && (
        <Card className="border-red-300 bg-red-50">
          <CardContent className="pt-6">
            <p className="text-red-600">{error}</p>
          </CardContent>
        </Card>
      )}

      {prediction && (
        <Card>
          <CardHeader>
            <CardTitle>Prediction Results</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm font-medium text-gray-600">
                  Predicted Cluster
                </p>
                <p className="text-2xl font-bold">
                  {prediction.similarity_cluster}
                </p>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-600">
                  Confidence Score
                </p>
                <p className="text-2xl font-bold">
                  {(prediction.classifier_confidence * 100).toFixed(1)}%
                </p>
              </div>
            </div>

            <div>
              <p className="text-sm font-medium text-gray-600 mb-2">
                Cluster Summary
              </p>
              <p className="text-sm text-gray-700">{prediction.cluster_summary}</p>
            </div>

            <div>
              <p className="text-sm font-medium text-gray-600 mb-2">
                Similarity Scores (All Clusters)
              </p>
              <div className="space-y-2">
                {prediction.similarity_scores.map((score) => (
                  <div
                    key={score.cluster}
                    className="flex justify-between items-center p-2 bg-gray-50 rounded"
                  >
                    <span>Cluster {score.cluster}</span>
                    <span className="font-semibold">
                      {(score.confidence * 100).toFixed(1)}%
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

// ============================================================================
// EXAMPLE 3: ClusteringResults Page (K-Selection + PCA Visualization)
// ============================================================================

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ScatterChart, Scatter } from "recharts";

export function ClusteringResultsPageExample() {
  const [nClusters, setNClusters] = useState(4);
  const [kResults, setKResults] = useState<api.KSelectionResult[] | null>(null);
  const [clusteringResult, setClusteringResult] =
    useState<api.ClusteringResult | null>(null);
  const [clusterSummaries, setClusterSummaries] =
    useState<api.ClusterSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load k-selection data on mount
  useEffect(() => {
    const loadKSelection = async () => {
      try {
        const data = await api.getKSelection(10);
        setKResults(data.results);
      } catch (err) {
        setError("Failed to load k-selection data");
      }
    };

    loadKSelection();
  }, []);

  // Perform clustering when n_clusters changes
  const handleCluster = async () => {
    try {
      setLoading(true);
      const [result, summaries] = await Promise.all([
        api.performClustering(nClusters),
        api.getClusterSummaries(),
      ]);
      setClusteringResult(result);
      setClusterSummaries(summaries);
      setError(null);
    } catch (err) {
      setError("Failed to perform clustering");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Clustering Results</h1>

      {/* K-Selection Chart */}
      {kResults && (
        <Card>
          <CardHeader>
            <CardTitle>K-Selection: Elbow & Silhouette Analysis</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={400}>
              <LineChart data={kResults}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="k" />
                <YAxis yAxisId="left" />
                <YAxis yAxisId="right" orientation="right" />
                <Tooltip />
                <Legend />
                <Line
                  yAxisId="left"
                  type="monotone"
                  dataKey="inertia"
                  stroke="#8884d8"
                  name="Inertia"
                />
                <Line
                  yAxisId="right"
                  type="monotone"
                  dataKey="silhouette"
                  stroke="#82ca9d"
                  name="Silhouette Score"
                />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}

      {/* Clustering Control */}
      <Card>
        <CardHeader>
          <CardTitle>Perform Clustering</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">
              Number of Clusters: {nClusters}
            </label>
            <input
              type="range"
              min="2"
              max="10"
              value={nClusters}
              onChange={(e) => setNClusters(Number(e.target.value))}
              className="w-full"
            />
          </div>
          <Button onClick={handleCluster} disabled={loading}>
            {loading ? "Clustering..." : "Perform Clustering"}
          </Button>
        </CardContent>
      </Card>

      {/* PCA Visualization */}
      {clusteringResult && (
        <Card>
          <CardHeader>
            <CardTitle>PCA Visualization (2D)</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={400}>
              <ScatterChart>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="pca_1" />
                <YAxis dataKey="pca_2" />
                <Tooltip />
                <Scatter
                  name="Patients"
                  data={clusteringResult.pca_points}
                  fill="#8884d8"
                />
              </ScatterChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}

      {/* Cluster Summaries */}
      {clusterSummaries && (
        <div className="space-y-4">
          <h2 className="text-2xl font-bold">Cluster Summaries</h2>
          {Object.entries(clusterSummaries).map(([clusterId, summary]) => (
            <Card key={clusterId}>
              <CardHeader>
                <CardTitle>Cluster {clusterId}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                <p>{summary.summary_text}</p>
                <p className="text-sm">
                  Size: {summary.size} | Cardio Rate:{" "}
                  {(summary.cardio_rate! * 100).toFixed(1)}%
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
