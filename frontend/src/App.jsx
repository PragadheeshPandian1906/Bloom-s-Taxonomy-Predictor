import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Upload, FileText, Plus, List, Download, Sparkles, Send, Trash2, CheckCircle2 } from 'lucide-react';

const API_BASE = 'http://127.0.0.1:8000';

function App() {
  const [tab, setTab] = useState('doc'); // 'doc' or 'manual'
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState([]);
  const [fileId, setFileId] = useState(null);
  const [downloadName, setDownloadName] = useState('');

  // Manual Mode state
  const [manualCount, setManualCount] = useState(1);
  const [manualQuestions, setManualQuestions] = useState(['']);

  const handleManualCountChange = (e) => {
    const val = parseInt(e.target.value) || 0;
    setManualCount(val);
    const newQuestions = [...manualQuestions];
    if (val > newQuestions.length) {
      for (let i = newQuestions.length; i < val; i++) newQuestions.push('');
    } else {
      newQuestions.splice(val);
    }
    setManualQuestions(newQuestions);
  };

  const updateManualQuestion = (idx, val) => {
    const newQuestions = [...manualQuestions];
    newQuestions[idx] = val;
    setManualQuestions(newQuestions);
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setIsLoading(true);
    setResults([]);
    setFileId(null);

    try {
      const response = await axios.post(`${API_BASE}/analyze-question-paper`, formData);
      setResults(response.data.results);
      setFileId(response.data.file_id);
      setDownloadName(response.data.filename);
    } catch (err) {
      alert('Error processing file. Ensure the backend is running and you uploaded a valid .docx');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleManualPredict = async () => {
    const validQuestions = manualQuestions.filter(q => q.trim().length > 0);
    if (validQuestions.length === 0) return;

    setIsLoading(true);
    setResults([]);

    try {
      const response = await axios.post(`${API_BASE}/predict-batch`, {
        questions: validQuestions
      });
      setResults(response.data.results);
    } catch (err) {
      alert('Error predicting questions.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const triggerDownload = () => {
    if (!fileId) return;
    window.open(`${API_BASE}/download/${fileId}`, '_blank');
  };

  return (
    <div className="container">
      <header>
        <h1>Bloom's Taxonomy Tagger</h1>
        <p className="subtitle">ML-Powered analysis for exam question papers</p>
      </header>

      <div className="tabs-nav">
        <button
          className={`tab-btn ${tab === 'doc' ? 'active' : ''}`}
          onClick={() => { setTab('doc'); setResults([]); setFileId(null); }}
        >
          <FileText size={18} /> Document Mode
        </button>
        <button
          className={`tab-btn ${tab === 'manual' ? 'active' : ''}`}
          onClick={() => { setTab('manual'); setResults([]); setFileId(null); }}
        >
          <List size={18} /> Manual Batch Entry
        </button>
      </div>

      <main className="tab-content">
        {tab === 'doc' ? (
          <div className="doc-section">
            <div className="dropzone" onClick={() => document.getElementById('fileInput').click()}>
              <input
                type="file"
                id="fileInput"
                hidden
                accept=".docx"
                onChange={handleFileUpload}
              />
              <Upload className="dropzone-icon" />
              <h3>Upload Question Paper</h3>
              <p>Click to browse or drag and drop your .docx file</p>
              {isLoading && <div className="spinner" style={{ margin: '1rem auto' }}></div>}
            </div>

            {results.length > 0 && (
              <div className="results-panel">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '2rem' }}>
                  <h2>Extracted Questions</h2>
                  <button className="btn" onClick={triggerDownload}>
                    <Download size={18} /> Download Processed Doc
                  </button>
                </div>
                <ResultsTable results={results} />
              </div>
            )}
          </div>
        ) : (
          <div className="manual-section">
            <div style={{ marginBottom: '2rem' }}>
              <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>
                Number of Questions
              </label>
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                <input
                  type="number"
                  min="1"
                  max="50"
                  value={manualCount}
                  onChange={handleManualCountChange}
                  style={{ width: '100px' }}
                />
                <p style={{ color: 'var(--text-secondary)' }}>Adjust to generate form fields</p>
              </div>
            </div>

            <div className="manual-form" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {manualQuestions.map((q, idx) => (
                <div key={idx} style={{ display: 'flex', gap: '0.5rem' }}>
                  <span style={{ color: 'var(--text-secondary)', padding: '0.8rem 0' }}>Q{idx + 1}</span>
                  <input
                    type="text"
                    placeholder="Enter question text here..."
                    value={q}
                    onChange={(e) => updateManualQuestion(idx, e.target.value)}
                  />
                </div>
              ))}
            </div>

            <button
              className="btn"
              style={{ marginTop: '2rem', width: '100%' }}
              onClick={handleManualPredict}
              disabled={isLoading}
            >
              {isLoading ? <div className="spinner"></div> : <><Sparkles size={18} /> Compute Bloom Levels</>}
            </button>

            {results.length > 0 && (
              <div className="results-panel" style={{ marginTop: '3rem' }}>
                <h2>Predictions</h2>
                <ResultsTable results={results} />
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

function ResultsTable({ results }) {
  return (
    <div className="results-table-container">
      <table>
        <thead>
          <tr>
            <th style={{ width: '50px' }}>#</th>
            <th>Question</th>
            <th style={{ width: '120px' }}>Bloom Level</th>
          </tr>
        </thead>
        <tbody>
          {results.map((res, i) => (
            <tr key={i}>
              <td style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>{i + 1}</td>
              <td style={{ fontSize: '0.95rem', lineHeight: '1.5' }}>{res.question}</td>
              <td>
                <span className={`bl-badge bl-${res.label}`}>{res.label}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default App;
