# Frontend-Backend Integration Guide

## Setup

### 1. Python Backend (FastAPI)

From the `c:\work\SEG3904Code` directory:

```powershell
# Install dependencies (if not already installed)
pip install -r requirements.txt

# Start the FastAPI server
python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

### 2. React Frontend

From the `Healthcare Analytics Dashboard Design` directory:

```powershell
# Install dependencies
npm install
# or
pnpm install

# Start the development server
npm run dev
# or
pnpm dev
```

The frontend will be available at `http://localhost:5173`

## Environment Configuration

Create a `.env.local` file in the React project root if you need a custom API URL:

```
VITE_API_BASE=http://localhost:8000
```

Default: `http://localhost:8000`

## API Endpoints

- `GET /health` - Health check
- `GET /dataset/info` - Dataset metadata
- `GET /dataset/preview?limit=10` - Dataset preview
- `GET /dataset/statistics` - Summary statistics and cardio distribution
- `GET /clustering/k-selection?max_k=10` - K-selection metrics for elbow/silhouette
- `POST /clustering/perform` - Perform clustering with specified k
- `GET /clusters/summaries` - Get cluster summaries
- `POST /predict/patient` - Predict cluster for new patient
- `GET /about` - Project info and disclaimer

## Integration with Figma Design Pages

### Overview.tsx
- Display dataset info, preprocessing summary
- Show basic statistics cards

### DatasetExplorer.tsx
- Load dataset preview and statistics
- Display data tables and distributions

### ExploratoryAnalysis.tsx
- Show statistical summaries
- Display correlation heatmaps

### ClusteringResults.tsx
- Show k-selection chart (inertia + silhouette)
- Display PCA visualization with scatter plot
- Show cluster size distribution
- Display cluster summaries

### NewPatientPrediction.tsx
- Form with patient health inputs
- Submit form to `/predict/patient` endpoint
- Display prediction result and similarity scores

### About.tsx
- Display project information and disclaimer

## File Structure

```
React Frontend:
  src/
    lib/
      api.ts - API client with TypeScript types
    pages/
      Overview.tsx - Dashboard overview
      DatasetExplorer.tsx - Data exploration
      ExploratoryAnalysis.tsx - EDA
      ClusteringResults.tsx - Clustering visualization
      NewPatientPrediction.tsx - Prediction form
      About.tsx - About & disclaimer

Python Backend:
  api.py - FastAPI application
  data_processing.py - Data loading and preprocessing
  clustering.py - K-Means clustering
  prediction.py - Supervised classifier
  visualizations.py - Matplotlib charts (legacy, not used by API)
  app.py - Streamlit app (legacy, not used by API)
```

## Running Both Services

### Option 1: Separate Terminals
```powershell
# Terminal 1: Backend
cd c:\work\SEG3904Code
python -m uvicorn api:app --reload

# Terminal 2: Frontend
cd 'Healthcare Analytics Dashboard Design'
npm run dev
```

### Option 2: Background Jobs
```powershell
# Start backend in background
Start-Job { cd c:\work\SEG3904Code; python -m uvicorn api:app --reload }

# Start frontend
cd 'Healthcare Analytics Dashboard Design'
npm run dev
```

## Troubleshooting

- **CORS errors**: The FastAPI server allows localhost:5173 by default
- **API not responding**: Ensure backend is running on port 8000
- **Port already in use**: Change port with `--port` flag for backend or modify vite.config.ts for frontend
- **Module not found**: Install dependencies with `pip install -r requirements.txt`

## Testing

Backend smoke tests:
```powershell
cd c:\work\SEG3904Code
python -m unittest discover -s tests
```
