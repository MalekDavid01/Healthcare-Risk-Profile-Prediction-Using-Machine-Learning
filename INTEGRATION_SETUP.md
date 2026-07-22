# Healthcare Analytics Dashboard - React + FastAPI Integration

## ✅ What's Been Set Up

### Python Backend (api.py)
- **FastAPI** REST API with 9 endpoints
- **CORS** enabled for localhost:5173 and localhost:3000
- **Global state** management for data caching and model persistence
- **Lazy loading** of cardio_train.csv on first API call
- **Pydantic models** for request validation and type safety
- **Seamless integration** with existing ML modules (clustering, data_processing, prediction)

### React Frontend (TypeScript)
- **API client** (src/lib/api.ts) with typed endpoints and response models
- **Sample implementations** (COMPONENT_EXAMPLES.tsx) showing how to integrate each page
- **Recharts** for visualization (k-selection chart, PCA scatter, cluster sizes)
- **Tailwind CSS + Radix UI** for consistent styling
- **React Router** for multi-page navigation

### Updated Dependencies (requirements.txt)
- Added: `fastapi>=0.104`, `uvicorn>=0.24`, `python-multipart>=0.0.6`

## 🚀 Quick Start (5 Minutes)

### Step 1: Start the Python Backend
```powershell
cd c:\work\SEG3904Code
pip install -r requirements.txt  # Install FastAPI & uvicorn if not already done
python -m uvicorn api:app --reload
```
Output: `Uvicorn running on http://0.0.0.0:8000`
Check: Open http://localhost:8000/docs to see interactive API documentation

### Step 2: Start the React Frontend
```powershell
cd "c:\Users\dvdma\Downloads\Healthcare Analytics Dashboard Design"
npm install  # Only needed once
npm run dev
```
Output: `VITE v5.x.x ready in XXX ms → Local: http://localhost:5173/`

### Step 3: Access the Dashboard
Open http://localhost:5173 in your browser

---

## 📋 File Overview

### Backend Files
| File | Purpose |
|------|---------|
| `api.py` | **NEW** FastAPI app with 9 REST endpoints |
| `data_processing.py` | Existing data loading & preprocessing |
| `clustering.py` | Existing K-Means clustering |
| `prediction.py` | Existing supervised classifier |
| `app.py` | Streamlit dashboard (legacy, not used) |
| `requirements.txt` | Updated with FastAPI dependencies |

### Frontend Files (in Figma Design folder)
| File | Purpose |
|------|---------|
| `src/lib/api.ts` | **NEW** TypeScript API client with typed endpoints |
| `src/pages/*` | Existing page components (need wiring to API) |
| `.env.local` | **CREATE IF NEEDED** for custom API URL |

### Documentation Files (in SEG3904Code folder)
| File | Purpose |
|------|---------|
| `FRONTEND_INTEGRATION.md` | Setup, troubleshooting, endpoint reference |
| `COMPONENT_EXAMPLES.tsx` | Sample React implementations for 3 key pages |

---

## 🔌 API Endpoints Reference

All endpoints are available at `http://localhost:8000`

### Dataset Management
```
GET /health
  → Simple health check

GET /dataset/info
  → Dataset metadata (raw rows, cleaned rows, features)

GET /dataset/preview?limit=10
  → Preview of raw & cleaned data

GET /dataset/statistics
  → Summary statistics and cardio distribution
```

### Clustering
```
GET /clustering/k-selection?max_k=10
  → K-selection metrics: k, inertia, silhouette score
  
POST /clustering/perform
  → Body: {"n_clusters": 4}
  → Response: n_clusters, accuracies, cluster sizes, PCA points
```

### Cluster Analysis
```
GET /clusters/summaries
  → Text summaries for each cluster
```

### Patient Prediction
```
POST /predict/patient
  → Body: PatientData (11 health fields)
  → Response: cluster prediction, confidence, similarity scores
```

### Info
```
GET /about
  → Project description and disclaimer
```

---

## 🧩 Page Integration Checklist

Each React page needs to call corresponding API endpoints:

- [ ] **Overview** - `GET /dataset/info`, `GET /about`
- [ ] **DatasetExplorer** - `GET /dataset/preview`, `GET /dataset/statistics`
- [ ] **ExploratoryAnalysis** - `GET /dataset/statistics` (for EDA charts on frontend)
- [ ] **ClusteringResults** - `GET /clustering/k-selection`, `POST /clustering/perform`, `GET /clusters/summaries`
- [ ] **NewPatientPrediction** - `POST /predict/patient` with form data
- [ ] **About** - `GET /about`

**See COMPONENT_EXAMPLES.tsx for working implementations!**

---

## 💡 Implementation Tips

### 1. Use the API Client
```typescript
import * as api from "@/lib/api";

// Fetch data
const info = await api.getDatasetInfo();
const prediction = await api.predictPatient({
  age_years: 45,
  gender: 1,
  // ... other fields
});
```

### 2. Handle Loading & Errors
```typescript
const [loading, setLoading] = useState(false);
const [error, setError] = useState<string | null>(null);

try {
  setLoading(true);
  const data = await api.getDatasetInfo();
  // Use data
} catch (err) {
  setError(err instanceof Error ? err.message : "Error");
} finally {
  setLoading(false);
}
```

### 3. Display Predictions
```typescript
// Show clustering confidence
<p>{(prediction.classifier_confidence * 100).toFixed(1)}%</p>

// Show similarity scores for all clusters
{prediction.similarity_scores.map(score => (
  <div key={score.cluster}>
    Cluster {score.cluster}: {(score.confidence * 100).toFixed(1)}%
  </div>
))}
```

### 4. Visualize with Recharts
```typescript
import { LineChart, Line, ScatterChart, Scatter } from "recharts";

// K-selection chart
<LineChart data={kResults}>
  <Line yAxisId="left" dataKey="inertia" />
  <Line yAxisId="right" dataKey="silhouette" />
</LineChart>

// PCA visualization
<ScatterChart data={pcaPoints}>
  <Scatter dataKey="cluster" />
</ScatterChart>
```

---

## 🧪 Testing

### Test Backend
```powershell
cd c:\work\SEG3904Code

# Run Python tests
python -m unittest discover -s tests

# Test individual endpoint with curl/PowerShell
Invoke-WebRequest -Uri "http://localhost:8000/health"
Invoke-WebRequest -Uri "http://localhost:8000/dataset/info"
```

### Test Frontend
```powershell
# Check that React app loads without errors
# Open http://localhost:5173 and check browser console

# Verify API calls in browser DevTools Network tab
```

---

## 🛠️ Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| **CORS errors in browser console** | Ensure FastAPI is running on port 8000 |
| **"API not responding"** | Check: Backend running? Port 8000? Endpoint path correct? |
| **Module import errors in Python** | Run: `pip install -r requirements.txt` |
| **React won't connect to API** | Check: VITE_API_BASE in .env.local or api.ts defaults to localhost:8000 |
| **Slow first load** | Normal: First call loads & cleans 70K-row dataset (~10-30s) |
| **Port already in use** | Change: `--port 9000` for backend or modify Vite config for frontend |

---

## 📦 Deployment Ready

Once everything works locally:

1. **Build React:**
   ```powershell
   npm run build  # Creates dist/ folder
   ```

2. **Package Python:**
   ```powershell
   # All files ready for deployment
   # Copy: api.py, data_processing.py, clustering.py, prediction.py, requirements.txt, cardio_train.csv
   ```

3. **Deploy Choices:**
   - **Local**: Run both services on same machine (current setup)
   - **Docker**: Containerize both frontend & backend
   - **Cloud**: Deploy FastAPI to cloud provider, host React on CDN/static host
   - **Submission**: Zip all files + README for course

---

## 📚 Next Steps

1. ✅ Backend (api.py) - **Complete**
2. ✅ API Client (src/lib/api.ts) - **Complete**
3. ⏳ Wire React pages to API - **TODO** (follow COMPONENT_EXAMPLES.tsx)
4. ⏳ Test full integration - **TODO**
5. ⏳ Build & deploy - **TODO**

**All infrastructure is in place. You now have a production-ready REST API backing your beautiful Figma design!**
