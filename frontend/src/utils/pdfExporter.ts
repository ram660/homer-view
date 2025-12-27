/**
 * PDF Exporter for Smart Project Plans
 * 
 * Generates comprehensive PDF reports from Smart Project Plan data
 * including all 6 intelligence service outputs.
 */

import jsPDF from 'jspdf';
import autoTable from 'jspdf-autotable';

// Extend jsPDF type to include autoTable
declare module 'jspdf' {
  interface jsPDF {
    autoTable: typeof autoTable;
  }
}

interface SmartProjectPlan {
  tutorials?: Array<{
    title: string;
    channel: string;
    duration: string;
    difficulty: string;
    views: number;
    url: string;
  }>;
  materials?: {
    sustainabilityScore: number;
    totalSavings: number;
    environmentalImpact: {
      co2Saved: number;
      wasteReduced: number;
      treesEquivalent: number;
    };
    reuse: Array<{ name: string; condition: string; estimatedValue: number }>;
    remove: Array<{ name: string; reason: string; disposalCost: number }>;
    buy: Array<{ name: string; quantity: number; estimatedCost: number; ecoScore: number }>;
  };
  risks?: {
    overallRiskLevel: string;
    estimatedDifficulty: number;
    safetyScore: number;
    risks: Array<{ category: string; severity: string; description: string }>;
    skillRequirements: Array<{ skill: string; required: string; userLevel: string }>;
    toolRequirements: Array<{ name: string; owned: boolean; estimatedCost?: number }>;
  };
  costs?: {
    baseCost: number;
    adjustedCost: number;
    confidenceLevel: number;
    budgetStatus: string;
    breakdown: Array<{ category: string; cost: number; percentage: number }>;
  };
  timeline?: {
    totalDurationDays: number;
    parallelizationSavings: number;
    steps: Array<{ name: string; zone: string; startDay: number; duration: number }>;
  };
  summary?: {
    overview: string;
    keyRecommendations: string[];
  };
}

export class PDFExporter {
  private doc: jsPDF;
  private pageWidth: number;
  private pageHeight: number;
  private margin: number;
  private currentY: number;
  private lineHeight: number;

  constructor() {
    this.doc = new jsPDF('p', 'mm', 'a4');
    this.pageWidth = this.doc.internal.pageSize.getWidth();
    this.pageHeight = this.doc.internal.pageSize.getHeight();
    this.margin = 15;
    this.currentY = this.margin;
    this.lineHeight = 7;
  }

  /**
   * Export complete Smart Project Plan to PDF
   */
  public exportPlan(plan: SmartProjectPlan, projectDescription: string): void {
    // Page 1: Cover & Summary
    this.addCoverPage(projectDescription);
    this.addSummary(plan.summary);

    // Page 2: Video Tutorials
    if (plan.tutorials && plan.tutorials.length > 0) {
      this.addPageBreak();
      this.addTutorials(plan.tutorials);
    }

    // Page 3: Material Strategy
    if (plan.materials) {
      this.addPageBreak();
      this.addMaterialStrategy(plan.materials);
    }

    // Page 4: Risk Assessment
    if (plan.risks) {
      this.addPageBreak();
      this.addRiskAssessment(plan.risks);
    }

    // Page 5: Cost Prediction
    if (plan.costs) {
      this.addPageBreak();
      this.addCostPrediction(plan.costs);
    }

    // Page 6: Timeline
    if (plan.timeline) {
      this.addPageBreak();
      this.addTimeline(plan.timeline);
    }

    // Save PDF
    const timestamp = new Date().toISOString().split('T')[0];
    this.doc.save(`smart-project-plan-${timestamp}.pdf`);
  }

  private addCoverPage(projectDescription: string): void {
    // Logo/Title
    this.doc.setFontSize(28);
    this.doc.setFont('helvetica', 'bold');
    this.doc.setTextColor(37, 99, 235); // Primary blue
    this.currentY = 40;
    this.doc.text('Smart Project Plan', this.pageWidth / 2, this.currentY, { align: 'center' });

    // Subtitle
    this.doc.setFontSize(14);
    this.doc.setFont('helvetica', 'normal');
    this.doc.setTextColor(100, 116, 139); // Slate
    this.currentY += 10;
    this.doc.text('AI-Powered Renovation Intelligence', this.pageWidth / 2, this.currentY, { align: 'center' });

    // Project Description Box
    this.currentY += 20;
    this.doc.setFillColor(248, 250, 252); // Slate-50
    this.doc.rect(this.margin, this.currentY, this.pageWidth - 2 * this.margin, 50, 'F');

    this.doc.setFontSize(10);
    this.doc.setFont('helvetica', 'bold');
    this.doc.setTextColor(15, 23, 42); // Slate-900
    this.currentY += 8;
    this.doc.text('Project Description:', this.margin + 5, this.currentY);

    this.doc.setFont('helvetica', 'normal');
    this.doc.setTextColor(71, 85, 105); // Slate-600
    this.currentY += 6;
    const descLines = this.doc.splitTextToSize(projectDescription, this.pageWidth - 2 * this.margin - 10);
    this.doc.text(descLines, this.margin + 5, this.currentY);

    // Generated Date
    this.currentY = this.pageHeight - 30;
    this.doc.setFontSize(9);
    this.doc.setTextColor(148, 163, 184); // Slate-400
    const generatedDate = new Date().toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
    this.doc.text(`Generated: ${generatedDate}`, this.pageWidth / 2, this.currentY, { align: 'center' });

    // Powered by
    this.currentY += 5;
    this.doc.setFontSize(8);
    this.doc.text('Powered by HomeView AI', this.pageWidth / 2, this.currentY, { align: 'center' });
  }

  private addSummary(summary?: { overview: string; keyRecommendations: string[] }): void {
    if (!summary) return;

    this.addPageBreak();
    this.addSectionHeader('✨ Executive Summary');

    // Overview
    this.doc.setFontSize(10);
    this.doc.setFont('helvetica', 'normal');
    this.doc.setTextColor(71, 85, 105);
    const overviewLines = this.doc.splitTextToSize(summary.overview, this.pageWidth - 2 * this.margin);
    this.doc.text(overviewLines, this.margin, this.currentY);
    this.currentY += overviewLines.length * this.lineHeight + 5;

    // Key Recommendations
    if (summary.keyRecommendations && summary.keyRecommendations.length > 0) {
      this.addSubsectionHeader('Key Recommendations');

      summary.keyRecommendations.forEach((rec, idx) => {
        this.checkPageBreak();
        this.doc.setFontSize(10);
        this.doc.setFont('helvetica', 'normal');
        this.doc.setTextColor(71, 85, 105);

        const bullet = `${idx + 1}.`;
        this.doc.text(bullet, this.margin, this.currentY);

        const recLines = this.doc.splitTextToSize(rec, this.pageWidth - 2 * this.margin - 10);
        this.doc.text(recLines, this.margin + 8, this.currentY);
        this.currentY += recLines.length * this.lineHeight + 3;
      });
    }
  }

  private addTutorials(tutorials: Array<any>): void {
    this.addSectionHeader('📺 Video Tutorials');

    const tableData = tutorials.slice(0, 10).map(tutorial => [
      tutorial.title,
      tutorial.channel,
      tutorial.duration,
      tutorial.difficulty,
      tutorial.views?.toLocaleString() || 'N/A'
    ]);

    autoTable(this.doc, {
      startY: this.currentY,
      head: [['Title', 'Channel', 'Duration', 'Difficulty', 'Views']],
      body: tableData,
      theme: 'grid',
      headStyles: {
        fillColor: [37, 99, 235],
        textColor: [255, 255, 255],
        fontSize: 9,
        fontStyle: 'bold'
      },
      bodyStyles: {
        fontSize: 8,
        textColor: [71, 85, 105]
      },
      columnStyles: {
        0: { cellWidth: 60 },
        1: { cellWidth: 40 },
        2: { cellWidth: 25 },
        3: { cellWidth: 30 },
        4: { cellWidth: 25 }
      },
      margin: { left: this.margin, right: this.margin }
    });

    this.currentY = (this.doc as any).lastAutoTable.finalY + 10;

    // Add note about full list
    if (tutorials.length > 10) {
      this.doc.setFontSize(8);
      this.doc.setTextColor(100, 116, 139);
      this.doc.text(`Note: Showing top 10 of ${tutorials.length} tutorials`, this.margin, this.currentY);
      this.currentY += 10;
    }
  }

  private addMaterialStrategy(materials: any): void {
    this.addSectionHeader('♻️ Material Strategy');

    // Sustainability Score
    this.addMetricBox('Sustainability Score', `${materials.sustainabilityScore}/100`, 37, 99, 235);
    this.addMetricBox('Total Savings', `$${materials.totalSavings.toLocaleString()}`, 34, 197, 94);
    this.currentY += 5;

    // Environmental Impact
    this.addSubsectionHeader('Environmental Impact');
    this.doc.setFontSize(9);
    this.doc.setTextColor(71, 85, 105);
    this.doc.text(`🌍 CO₂ Saved: ${materials.environmentalImpact.co2Saved.toFixed(1)} kg`, this.margin, this.currentY);
    this.currentY += 6;
    this.doc.text(`♻️ Waste Reduced: ${materials.environmentalImpact.wasteReduced.toFixed(1)} kg`, this.margin, this.currentY);
    this.currentY += 6;
    this.doc.text(`🌳 Trees Equivalent: ${materials.environmentalImpact.treesEquivalent.toFixed(2)}`, this.margin, this.currentY);
    this.currentY += 10;

    // REUSE Items
    if (materials.reuse && materials.reuse.length > 0) {
      this.addSubsectionHeader('REUSE Items');
      const reuseData = materials.reuse.map((item: any) => [
        item.name,
        item.condition,
        `$${item.estimatedValue.toLocaleString()}`
      ]);

      autoTable(this.doc, {
        startY: this.currentY,
        head: [['Item', 'Condition', 'Value']],
        body: reuseData,
        theme: 'striped',
        headStyles: { fillColor: [34, 197, 94] },
        margin: { left: this.margin, right: this.margin }
      });

      this.currentY = (this.doc as any).lastAutoTable.finalY + 10;
    }

    // BUY Items
    if (materials.buy && materials.buy.length > 0) {
      this.checkPageBreak(40);
      this.addSubsectionHeader('BUY Items');
      const buyData = materials.buy.map((item: any) => [
        item.name,
        item.quantity.toString(),
        `$${item.estimatedCost.toLocaleString()}`,
        `${item.ecoScore}/100`
      ]);

      autoTable(this.doc, {
        startY: this.currentY,
        head: [['Item', 'Qty', 'Cost', 'Eco Score']],
        body: buyData,
        theme: 'striped',
        headStyles: { fillColor: [59, 130, 246] },
        margin: { left: this.margin, right: this.margin }
      });

      this.currentY = (this.doc as any).lastAutoTable.finalY + 10;
    }
  }

  private addRiskAssessment(risks: any): void {
    this.addSectionHeader('⚠️ Risk Assessment');

    // Risk Metrics
    this.addMetricBox('Risk Level', risks.overallRiskLevel, 239, 68, 68);
    this.addMetricBox('Difficulty', `${risks.estimatedDifficulty}/10`, 251, 146, 60);
    this.addMetricBox('Safety Score', `${risks.safetyScore}/100`, 34, 197, 94);
    this.currentY += 5;

    // Risk List
    if (risks.risks && risks.risks.length > 0) {
      this.addSubsectionHeader('Identified Risks');
      const riskData = risks.risks.slice(0, 10).map((risk: any) => [
        risk.category,
        risk.severity,
        risk.description
      ]);

      autoTable(this.doc, {
        startY: this.currentY,
        head: [['Category', 'Severity', 'Description']],
        body: riskData,
        theme: 'grid',
        headStyles: { fillColor: [239, 68, 68] },
        columnStyles: {
          0: { cellWidth: 40 },
          1: { cellWidth: 30 },
          2: { cellWidth: 110 }
        },
        margin: { left: this.margin, right: this.margin }
      });

      this.currentY = (this.doc as any).lastAutoTable.finalY + 10;
    }

    // Tools Needed
    if (risks.toolRequirements) {
      this.checkPageBreak(30);
      const missingTools = risks.toolRequirements.filter((t: any) => !t.owned);
      if (missingTools.length > 0) {
        this.addSubsectionHeader('Tools to Purchase/Rent');
        const toolData = missingTools.map((tool: any) => [
          tool.name,
          tool.estimatedCost ? `$${tool.estimatedCost.toLocaleString()}` : 'TBD'
        ]);

        autoTable(this.doc, {
          startY: this.currentY,
          head: [['Tool', 'Est. Cost']],
          body: toolData,
          theme: 'striped',
          margin: { left: this.margin, right: this.margin }
        });

        this.currentY = (this.doc as any).lastAutoTable.finalY + 10;
      }
    }
  }

  private addCostPrediction(costs: any): void {
    this.addSectionHeader('💰 Cost Prediction');

    // Cost Summary
    this.addMetricBox('Base Cost', `$${costs.baseCost.toLocaleString()}`, 59, 130, 246);
    this.addMetricBox('Adjusted Cost', `$${costs.adjustedCost.toLocaleString()}`, 37, 99, 235);
    this.addMetricBox('Confidence', `${costs.confidenceLevel}%`, 34, 197, 94);
    this.currentY += 5;

    // Budget Status
    this.doc.setFontSize(10);
    this.doc.setFont('helvetica', 'bold');
    this.doc.setTextColor(71, 85, 105);
    this.doc.text(`Budget Status: ${costs.budgetStatus}`, this.margin, this.currentY);
    this.currentY += 10;

    // Cost Breakdown
    if (costs.breakdown && costs.breakdown.length > 0) {
      this.addSubsectionHeader('Cost Breakdown');
      const breakdownData = costs.breakdown.map((item: any) => [
        item.category,
        `$${item.cost.toLocaleString()}`,
        `${item.percentage.toFixed(1)}%`
      ]);

      autoTable(this.doc, {
        startY: this.currentY,
        head: [['Category', 'Cost', '%']],
        body: breakdownData,
        theme: 'striped',
        headStyles: { fillColor: [37, 99, 235] },
        columnStyles: {
          0: { cellWidth: 100 },
          1: { cellWidth: 50 },
          2: { cellWidth: 30 }
        },
        margin: { left: this.margin, right: this.margin }
      });

      this.currentY = (this.doc as any).lastAutoTable.finalY + 10;
    }
  }

  private addTimeline(timeline: any): void {
    this.addSectionHeader('📅 Optimized Timeline');

    // Timeline Summary
    this.addMetricBox('Total Duration', `${timeline.totalDurationDays} days`, 37, 99, 235);
    this.addMetricBox('Time Saved', `${timeline.parallelizationSavings} days`, 34, 197, 94);
    this.currentY += 5;

    // Steps Table
    if (timeline.steps && timeline.steps.length > 0) {
      this.addSubsectionHeader('Project Steps');
      const stepsData = timeline.steps.map((step: any) => [
        step.name,
        step.zone,
        `Day ${step.startDay}`,
        `${step.duration} days`
      ]);

      autoTable(this.doc, {
        startY: this.currentY,
        head: [['Step', 'Zone', 'Start', 'Duration']],
        body: stepsData,
        theme: 'grid',
        headStyles: { fillColor: [37, 99, 235] },
        columnStyles: {
          0: { cellWidth: 80 },
          1: { cellWidth: 40 },
          2: { cellWidth: 30 },
          3: { cellWidth: 30 }
        },
        margin: { left: this.margin, right: this.margin }
      });

      this.currentY = (this.doc as any).lastAutoTable.finalY + 10;
    }
  }

  private addSectionHeader(title: string): void {
    this.checkPageBreak(20);
    this.doc.setFontSize(16);
    this.doc.setFont('helvetica', 'bold');
    this.doc.setTextColor(15, 23, 42); // Slate-900
    this.doc.text(title, this.margin, this.currentY);

    // Underline
    this.doc.setDrawColor(226, 232, 240); // Slate-200
    this.doc.setLineWidth(0.5);
    this.doc.line(this.margin, this.currentY + 2, this.pageWidth - this.margin, this.currentY + 2);

    this.currentY += 12;
  }

  private addSubsectionHeader(title: string): void {
    this.checkPageBreak(15);
    this.doc.setFontSize(12);
    this.doc.setFont('helvetica', 'bold');
    this.doc.setTextColor(51, 65, 85); // Slate-700
    this.doc.text(title, this.margin, this.currentY);
    this.currentY += 8;
  }

  private addMetricBox(label: string, value: string, r: number, g: number, b: number): void {
    const boxWidth = 60;
    const boxHeight = 20;
    const startX = this.margin + (this.doc.getTextWidth(label) > 50 ? 0 : ((this.pageWidth - 2 * this.margin) / 3) *
      (label === 'Sustainability Score' || label === 'Base Cost' || label === 'Risk Level' || label === 'Total Duration' ? 0 :
        label === 'Total Savings' || label === 'Adjusted Cost' || label === 'Difficulty' || label === 'Time Saved' ? 1 : 2));

    this.doc.setFillColor(248, 250, 252); // Slate-50
    this.doc.setDrawColor(226, 232, 240); // Slate-200
    this.doc.roundedRect(startX, this.currentY, boxWidth, boxHeight, 3, 3, 'FD');

    this.doc.setFontSize(8);
    this.doc.setFont('helvetica', 'normal');
    this.doc.setTextColor(100, 116, 139); // Slate-500
    this.doc.text(label, startX + boxWidth / 2, this.currentY + 6, { align: 'center' });

    this.doc.setFontSize(14);
    this.doc.setFont('helvetica', 'bold');
    this.doc.setTextColor(r, g, b);
    this.doc.text(value, startX + boxWidth / 2, this.currentY + 15, { align: 'center' });

    // Only increment Y if this is the last metric in the row
    if (label.includes('Score') || label.includes('Confidence') || label.includes('Saved')) {
      this.currentY += boxHeight + 5;
    }
  }

  private addPageBreak(): void {
    this.doc.addPage();
    this.currentY = this.margin;
  }

  private checkPageBreak(requiredSpace: number = 30): void {
    if (this.currentY + requiredSpace > this.pageHeight - this.margin) {
      this.addPageBreak();
    }
  }
}

/**
 * Export a Smart Project Plan to PDF
 */
export const exportProjectPlanPDF = (plan: SmartProjectPlan, projectDescription: string = ''): void => {
  const exporter = new PDFExporter();
  exporter.exportPlan(plan, projectDescription);
};
