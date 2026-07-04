import React, { useState, useEffect } from 'react';
import './App.css';

const API_BASE = "http://localhost:8000/api";

function App() {
  const [bins, setBins] = useState([]);
  const [loading, setLoading] = useState(false);
  const [predictions, setPredictions] = useState({});

  // Form states
  const [location, setLocation] = useState('');
  const [wasteType, setWasteType] = useState('Plastic');
  const [fillLevel, setFillLevel] = useState(50);
  const [hoursCleared, setHoursCleared] = useState(12);
  const [occupancy, setOccupancy] = useState(70);

  useEffect(() => {
    fetchBins();
  }, []);

  const fetchBins = async () => {
    try {
      const res = await fetch(`${API_BASE}/bins`);
      const data = await res.json();
      setBins(data);
    } catch (err) {
      console.error("Error fetching bins:", err);
    }
  };

  const handleCreateBin = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/bins`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          location,
          waste_type: wasteType,
          fill_level: parseFloat(fillLevel),
          hours_since_cleared: parseFloat(hoursCleared),
          building_occupancy: parseFloat(occupancy)
        })
      });
      if (res.ok) {
        setLocation('');
        fetchBins();
      }
    } catch (err) {
      console.error("Error creating bin:", err);
    }
  };

  const handleDeleteBin = async (id) => {
    try {
      await fetch(`${API_BASE}/bins/${id}`, { method: 'DELETE' });
      fetchBins();
    } catch (err) {
      console.error("Error deleting bin:", err);
    }
  };

  const handlePredict = async (id) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/bins/${id}/predict`, { method: 'POST' });
      const data = await res.json();
      setPredictions(prev => ({ ...prev, [id]: data }));
    } catch (err) {
      console.error("Error running AI prediction:", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <header>
        <div>
          <h1>🌱 EcoTrack ESPRIT</h1>
          <p style={{ color: '#94a3b8', margin: 0 }}>Smart Campus Waste Management System</p>
        </div>
        <span className="badge">SDG 12: Responsible Consumption</span>
      </header>

      <div className="grid">
        {/* Panel 1: Create Waste Bin */}
        <div className="card">
          <h2>Register New Waste Bin</h2>
          <form onSubmit={handleCreateBin}>
            <div className="form-group">
              <label>Campus Location (e.g., Block A - Hall)</label>
              <input 
                type="text" 
                required 
                value={location} 
                onChange={(e) => setLocation(e.target.value)} 
                placeholder="Block B, Floor 2"
              />
            </div>
            <div className="form-group">
              <label>Waste Category</label>
              <select value={wasteType} onChange={(e) => setWasteType(e.target.value)}>
                <option value="Plastic">Plastic</option>
                <option value="Organic">Organic</option>
                <option value="Paper">Paper</option>
                <option value="E-Waste">E-Waste</option>
              </select>
            </div>
            <div className="form-group">
              <label>Current Fill Level ({fillLevel}%)</label>
              <input 
                type="range" 
                min="0" 
                max="100" 
                value={fillLevel} 
                onChange={(e) => setFillLevel(e.target.value)} 
              />
            </div>
            <div className="form-group">
              <label>Hours Since Last Cleared</label>
              <input 
                type="number" 
                value={hoursCleared} 
                onChange={(e) => setHoursCleared(e.target.value)} 
              />
            </div>
            <div className="form-group">
              <label>Building Occupancy Rate ({occupancy}%)</label>
              <input 
                type="range" 
                min="0" 
                max="100" 
                value={occupancy} 
                onChange={(e) => setOccupancy(e.target.value)} 
              />
            </div>
            <button type="submit">Add Waste Bin to System</button>
          </form>
        </div>

        {/* Panel 2: System Stats */}
        <div className="card">
          <h2>AI System Status</h2>
          <div style={{ padding: '1rem 0' }}>
            <p><strong>Total Bins Monitored:</strong> {bins.length}</p>
            <p><strong>Predictive Algorithm:</strong> Random Forest Regressor</p>
            <p><strong>Cloud Deployment:</strong> Private Docker Network</p>
            <p><strong>Database Connection:</strong> PostgreSQL Active</p>
          </div>
        </div>
      </div>

      <h2>Monitored Bins & Predictive Analytics</h2>
      <div className="grid">
        {bins.length === 0 ? (
          <p style={{ color: '#94a3b8' }}>No waste bins registered. Add one using the form above.</p>
        ) : (
          bins.map(bin => {
            const pred = predictions[bin.id];
            const fillPct = bin.fill_level;
            const fillStyle = {
              width: `${fillPct}%`,
              backgroundColor: fillPct > 80 ? '#ef4444' : fillPct > 50 ? '#f59e0b' : '#10b981'
            };

            return (
              <div key={bin.id} className="card bin-card">
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <h3 style={{ margin: 0 }}>{bin.location}</h3>
                    <span className="badge">{bin.waste_type}</span>
                  </div>
                  
                  <div style={{ margin: '1rem 0' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                      <span>Capacity Usage</span>
                      <span>{bin.fill_level}%</span>
                    </div>
                    <div className="progress-bar">
                      <div className="progress-fill" style={fillStyle}></div>
                    </div>
                    <small style={{ color: '#94a3b8' }}>Cleared {bin.hours_since_cleared}h ago | Building Occupancy: {bin.building_occupancy}%</small>
                  </div>

                  {pred && (
                    <div style={{ background: '#0f172a', padding: '0.8rem', borderRadius: '6px', border: '1px solid #334155', margin: '0.8rem 0' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span style={{ fontSize: '0.85rem' }}>AI Overflow Risk:</span>
                        <span className={`risk-badge risk-${pred.risk_level}`}>{pred.risk_level}</span>
                      </div>
                      <p style={{ fontSize: '0.85rem', margin: '0.5rem 0 0 0' }}>
                        ⏱️ Estimated overflow in: <strong>{pred.predicted_hours_to_overflow} hours</strong>
                      </p>
                      <small style={{ color: '#94a3b8', display: 'block', marginTop: '0.4rem' }}>
                        🤖 {pred.recommendation}
                      </small>
                    </div>
                  )}
                </div>

                <div>
                  <button onClick={() => handlePredict(bin.id)} disabled={loading}>
                    {loading ? "Running AI..." : "⚡ Run AI Overflow Prediction"}
                  </button>
                  <button className="btn-danger" onClick={() => handleDeleteBin(bin.id)}>Delete Bin</button>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

export default App;