/**
 * Print Layout Component
 * Optimized layout for printing DIY guides
 */

import React from 'react';
import { DIYGuide } from '../../hooks/useDIYStreaming';

interface PrintLayoutProps {
  guide: DIYGuide;
  stepImages?: Record<number, string>;
}

export const PrintLayout: React.FC<PrintLayoutProps> = ({ guide, stepImages = {} }) => {
  const handlePrint = () => {
    window.print();
  };

  return (
    <>
      {/* Print Button - Hidden when printing */}
      <div className="print-button-container no-print">
        <button onClick={handlePrint} className="print-button">
          🖨️ Print Guide
        </button>
      </div>

      {/* Print-Optimized Content */}
      <div className="print-layout">
        {/* Header */}
        <div className="print-header">
          <h1 className="print-title">{guide.title}</h1>
          <p className="print-summary">{guide.summary}</p>
          
          <div className="print-metadata">
            <div className="metadata-item">
              <strong>Project Type:</strong> {guide.project_type}
            </div>
            <div className="metadata-item">
              <strong>Difficulty:</strong> {'⭐'.repeat(guide.difficulty_level || 3)}
            </div>
            <div className="metadata-item">
              <strong>Estimated Time:</strong> {Math.round((guide.total_time_minutes || 0) / 60)} hours
            </div>
            {guide.estimated_cost_diy && (
              <div className="metadata-item">
                <strong>Estimated Cost:</strong> ${guide.estimated_cost_diy.toFixed(2)} CAD
              </div>
            )}
          </div>
        </div>

        {/* Safety Overview */}
        {guide.safety_overview && guide.safety_overview.length > 0 && (
          <div className="print-section">
            <h2 className="section-title">⚠️ Safety Information</h2>
            <ul className="safety-list">
              {guide.safety_overview.map((item: any, idx: number) => (
                <li key={idx}>{item.warning || item}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Required PPE */}
        {guide.required_ppe && guide.required_ppe.length > 0 && (
          <div className="print-section">
            <h3 className="subsection-title">Required Safety Equipment</h3>
            <ul className="ppe-list">
              {guide.required_ppe.map((ppe: string, idx: number) => (
                <li key={idx}>{ppe}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Materials */}
        {guide.things_you_need?.materials && guide.things_you_need.materials.length > 0 && (
          <div className="print-section page-break-before">
            <h2 className="section-title">📦 Materials Needed</h2>
            <table className="materials-table">
              <thead>
                <tr>
                  <th>Material</th>
                  <th>Quantity</th>
                  <th>Est. Cost</th>
                </tr>
              </thead>
              <tbody>
                {guide.things_you_need.materials.map((material: any, idx: number) => (
                  <tr key={idx}>
                    <td>{material.name}</td>
                    <td>{material.quantity || 'As needed'}</td>
                    <td>{material.estimated_cost ? `$${material.estimated_cost.toFixed(2)}` : 'N/A'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Tools */}
        {guide.things_you_need?.tools && guide.things_you_need.tools.length > 0 && (
          <div className="print-section">
            <h2 className="section-title">🔧 Tools Required</h2>
            <ul className="tools-list">
              {guide.things_you_need.tools.map((tool: any, idx: number) => (
                <li key={idx}>{tool.name || tool}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Steps */}
        {guide.steps && guide.steps.length > 0 && (
          <div className="print-section page-break-before">
            <h2 className="section-title">📋 Step-by-Step Instructions</h2>
            {guide.steps.map((step: any, idx: number) => (
              <div key={idx} className="print-step">
                <div className="step-header">
                  <h3 className="step-title">
                    Step {step.step_number}: {step.title}
                  </h3>
                  <div className="step-meta">
                    ⏱️ {step.estimated_time_minutes || 15} min | 
                    📊 {step.difficulty || 'Medium'}
                  </div>
                </div>

                {stepImages[step.step_number] && (
                  <div className="step-image-container">
                    <img 
                      src={stepImages[step.step_number]} 
                      alt={step.title} 
                      className="step-image"
                    />
                  </div>
                )}

                <ol className="step-instructions">
                  {step.instructions?.map((instruction: string, iIdx: number) => (
                    <li key={iIdx}>{instruction}</li>
                  ))}
                </ol>

                {step.pro_tips && step.pro_tips.length > 0 && (
                  <div className="pro-tips">
                    <strong>💡 Pro Tips:</strong>
                    <ul>
                      {step.pro_tips.map((tip: string, tIdx: number) => (
                        <li key={tIdx}>{tip}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Footer */}
        <div className="print-footer">
          <p>Generated by HomeView AI - DIY Guide Generator</p>
          <p>Date: {new Date().toLocaleDateString()}</p>
        </div>
      </div>

      <style>{printStyles}</style>
    </>
  );
};

const printStyles = `
  /* Screen styles */
  .print-button-container {
    position: fixed;
    bottom: 2rem;
    right: 2rem;
    z-index: 1000;
  }

  .print-button {
    background: #4299e1;
    color: white;
    border: none;
    padding: 1rem 2rem;
    border-radius: 8px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(66, 153, 225, 0.3);
    transition: all 0.2s ease;
  }

  .print-button:hover {
    background: #3182ce;
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(66, 153, 225, 0.4);
  }

  .print-layout {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    background: white;
  }

  .print-header {
    margin-bottom: 2rem;
    padding-bottom: 1rem;
    border-bottom: 2px solid #e2e8f0;
  }

  .print-title {
    font-size: 2rem;
    font-weight: 700;
    color: #2d3748;
    margin-bottom: 0.5rem;
  }

  .print-summary {
    font-size: 1.125rem;
    color: #718096;
    margin-bottom: 1rem;
  }

  .print-metadata {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
    margin-top: 1rem;
  }

  .metadata-item {
    font-size: 0.875rem;
    color: #4a5568;
  }

  .metadata-item strong {
    color: #2d3748;
  }

  .print-section {
    margin-bottom: 2rem;
  }

  .section-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: #2d3748;
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 2px solid #e2e8f0;
  }

  .subsection-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.75rem;
  }

  .safety-list,
  .ppe-list,
  .tools-list {
    list-style: disc;
    padding-left: 1.5rem;
    margin: 0.5rem 0;
  }

  .safety-list li,
  .ppe-list li,
  .tools-list li {
    margin-bottom: 0.5rem;
    color: #4a5568;
    line-height: 1.6;
  }

  .materials-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 1rem;
  }

  .materials-table th,
  .materials-table td {
    padding: 0.75rem;
    text-align: left;
    border: 1px solid #e2e8f0;
  }

  .materials-table th {
    background: #f7fafc;
    font-weight: 600;
    color: #2d3748;
  }

  .materials-table td {
    color: #4a5568;
  }

  .print-step {
    margin-bottom: 2rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid #e2e8f0;
  }

  .print-step:last-child {
    border-bottom: none;
  }

  .step-header {
    margin-bottom: 1rem;
  }

  .step-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #2d3748;
    margin-bottom: 0.25rem;
  }

  .step-meta {
    font-size: 0.875rem;
    color: #718096;
  }

  .step-image-container {
    margin: 1rem 0;
  }

  .step-image {
    max-width: 100%;
    height: auto;
    border-radius: 8px;
    border: 1px solid #e2e8f0;
  }

  .step-instructions {
    margin: 1rem 0;
    padding-left: 1.5rem;
  }

  .step-instructions li {
    margin-bottom: 0.5rem;
    color: #4a5568;
    line-height: 1.6;
  }

  .pro-tips {
    background: #f0fff4;
    border-left: 4px solid #48bb78;
    padding: 1rem;
    margin-top: 1rem;
    border-radius: 4px;
  }

  .pro-tips strong {
    color: #2d3748;
  }

  .pro-tips ul {
    margin: 0.5rem 0 0 0;
    padding-left: 1.5rem;
  }

  .pro-tips li {
    margin-bottom: 0.25rem;
    color: #4a5568;
  }

  .print-footer {
    margin-top: 3rem;
    padding-top: 1rem;
    border-top: 2px solid #e2e8f0;
    text-align: center;
    color: #718096;
    font-size: 0.875rem;
  }

  .print-footer p {
    margin: 0.25rem 0;
  }

  /* Print-specific styles */
  @media print {
    /* Hide non-essential elements */
    .no-print,
    .print-button-container,
    nav,
    header,
    footer,
    .sidebar,
    button:not(.print-button) {
      display: none !important;
    }

    /* Reset page layout */
    body {
      margin: 0;
      padding: 0;
      background: white;
    }

    .print-layout {
      max-width: 100%;
      margin: 0;
      padding: 0.5in;
    }

    /* Page breaks */
    .page-break-before {
      page-break-before: always;
    }

    .print-step {
      page-break-inside: avoid;
    }

    .step-image-container {
      page-break-inside: avoid;
    }

    /* Typography optimization for print */
    .print-title {
      font-size: 24pt;
      color: black;
    }

    .print-summary {
      font-size: 12pt;
      color: #333;
    }

    .section-title {
      font-size: 18pt;
      color: black;
      margin-top: 0.5in;
    }

    .subsection-title {
      font-size: 14pt;
      color: black;
    }

    .step-title {
      font-size: 14pt;
      color: black;
    }

    /* Ensure text is black for print */
    body,
    p,
    li,
    td,
    th {
      color: black !important;
    }

    /* Optimize images for print */
    .step-image {
      max-width: 100%;
      max-height: 4in;
      page-break-inside: avoid;
    }

    /* Table optimization */
    .materials-table {
      border: 1px solid black;
    }

    .materials-table th,
    .materials-table td {
      border: 1px solid black;
      padding: 0.1in;
    }

    .materials-table th {
      background: #f0f0f0 !important;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }

    /* Pro tips box */
    .pro-tips {
      background: #f5f5f5 !important;
      border-left: 4pt solid #666;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }

    /* Safety section */
    .safety-list li::marker {
      color: black;
    }

    /* Footer */
    .print-footer {
      position: fixed;
      bottom: 0.5in;
      left: 0.5in;
      right: 0.5in;
      font-size: 9pt;
    }

    /* Page margins */
    @page {
      margin: 0.75in;
      size: letter;
    }

    /* Avoid orphans and widows */
    p,
    li {
      orphans: 3;
      widows: 3;
    }

    h1,
    h2,
    h3 {
      page-break-after: avoid;
    }
  }
`;

