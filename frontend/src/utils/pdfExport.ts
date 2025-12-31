/**
 * PDF Export Utility
 * 
 * Generates professional PDF reports from transformation data
 * using jsPDF and html2canvas
 */

import type { ComprehensiveAnalysis } from '../components/analysis/ComprehensiveAnalysisViewer';
import type { Material } from '../components/transform/MaterialEditor';

interface PDFExportOptions {
    includeImages?: boolean;
    includeAnalysis?: boolean;
    includeMaterials?: boolean;
    includeCosts?: boolean;
    includeHazards?: boolean;
    includeOpportunities?: boolean;
    watermark?: string;
}

interface TransformationData {
    projectName: string;
    roomType: string;
    style: string;
    originalImage?: string;
    transformedImage?: string;
    analysis?: ComprehensiveAnalysis;
    materials?: Material[];
    totalCost?: number;
    timestamp: Date;
}

/**
 * Generate PDF report from transformation data
 */
export async function generatePDFReport(
    data: TransformationData,
    options: PDFExportOptions = {}
): Promise<Blob> {
    // Dynamic import to reduce bundle size
    const jsPDF = (await import('jspdf')).default;
    const html2canvas = (await import('html2canvas')).default;

    const {
        includeImages = true,
        includeAnalysis = true,
        includeMaterials = true,
        includeCosts = true,
        includeHazards = true,
        includeOpportunities = true,
        watermark = 'HomeView AI - Renovation Report'
    } = options;

    // Initialize PDF (letter size, portrait)
    const pdf = new jsPDF({
        orientation: 'portrait',
        unit: 'mm',
        format: 'letter'
    });

    const pageWidth = pdf.internal.pageSize.getWidth();
    const pageHeight = pdf.internal.pageSize.getHeight();
    const margin = 15;
    const contentWidth = pageWidth - 2 * margin;
    let yPos = margin;

    // Helper: Add new page if needed
    const checkPageBreak = (height: number) => {
        if (yPos + height > pageHeight - margin) {
            pdf.addPage();
            yPos = margin;
            addWatermark();
        }
    };

    // Helper: Add watermark to page
    const addWatermark = () => {
        pdf.setTextColor(200, 200, 200);
        pdf.setFontSize(10);
        pdf.text(watermark, pageWidth / 2, pageHeight - 5, { align: 'center' });
        pdf.setTextColor(0, 0, 0);
    };

    // ===== COVER PAGE =====

    // Title
    pdf.setFontSize(28);
    pdf.setFont('helvetica', 'bold');
    pdf.setTextColor(59, 130, 246); // Primary blue
    pdf.text('Renovation Report', pageWidth / 2, yPos, { align: 'center' });
    yPos += 15;

    // Project name
    pdf.setFontSize(18);
    pdf.setTextColor(0, 0, 0);
    pdf.text(data.projectName, pageWidth / 2, yPos, { align: 'center' });
    yPos += 10;

    // Room type and style
    pdf.setFontSize(12);
    pdf.setFont('helvetica', 'normal');
    pdf.setTextColor(71, 85, 105); // Slate-600
    pdf.text(
        `${data.roomType} • ${data.style} Style`,
        pageWidth / 2,
        yPos,
        { align: 'center' }
    );
    yPos += 8;

    // Date
    pdf.setFontSize(10);
    pdf.text(
        data.timestamp.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        }),
        pageWidth / 2,
        yPos,
        { align: 'center' }
    );
    yPos += 20;

    // ===== BEFORE/AFTER IMAGES =====

    if (includeImages && data.originalImage && data.transformedImage) {
        checkPageBreak(100);

        pdf.setFontSize(16);
        pdf.setFont('helvetica', 'bold');
        pdf.text('Before & After', margin, yPos);
        yPos += 10;

        try {
            // Add images side-by-side
            const imageWidth = (contentWidth - 5) / 2;
            const imageHeight = imageWidth * 0.75; // 4:3 aspect ratio

            // Original image
            pdf.addImage(data.originalImage, 'JPEG', margin, yPos, imageWidth, imageHeight);

            // Transformed image
            pdf.addImage(
                data.transformedImage,
                'JPEG',
                margin + imageWidth + 5,
                yPos,
                imageWidth,
                imageHeight
            );

            // Labels
            pdf.setFontSize(10);
            pdf.setFont('helvetica', 'italic');
            pdf.setTextColor(71, 85, 105);
            pdf.text('Before', margin + imageWidth / 2, yPos + imageHeight + 5, { align: 'center' });
            pdf.text('After', margin + imageWidth * 1.5 + 5, yPos + imageHeight + 5, { align: 'center' });
            pdf.setTextColor(0, 0, 0);
            pdf.setFont('helvetica', 'normal');

            yPos += imageHeight + 15;
        } catch (error) {
            console.error('Failed to add images to PDF:', error);
        }
    }

    addWatermark();
    pdf.addPage();
    yPos = margin;

    // ===== ROOM ANALYSIS =====

    if (includeAnalysis && data.analysis) {
        pdf.setFontSize(16);
        pdf.setFont('helvetica', 'bold');
        pdf.text('Room Analysis', margin, yPos);
        yPos += 10;

        // Scene analysis
        if (data.analysis.scene) {
            const scene = data.analysis.scene;

            pdf.setFontSize(12);
            pdf.setFont('helvetica', 'bold');
            pdf.text('Overview', margin, yPos);
            yPos += 7;

            pdf.setFontSize(10);
            pdf.setFont('helvetica', 'normal');

            const details = [
                `Room Type: ${scene.primary_room_type}`,
                `Style: ${scene.architectural_style || 'N/A'}`,
                `Era: ${scene.era || 'N/A'}`,
                `Condition: ${scene.overall_condition || 'N/A'}`,
                `Natural Light: ${scene.natural_light || 'N/A'}`,
                `Ceiling: ${scene.ceiling_type || 'N/A'}`
            ];

            details.forEach(detail => {
                pdf.text(detail, margin + 5, yPos);
                yPos += 5;
            });

            yPos += 5;
        }

        // Dimensions
        if (data.analysis.dimensions) {
            checkPageBreak(30);

            const dims = data.analysis.dimensions;

            pdf.setFontSize(12);
            pdf.setFont('helvetica', 'bold');
            pdf.text('Dimensions', margin, yPos);
            yPos += 7;

            pdf.setFontSize(10);
            pdf.setFont('helvetica', 'normal');

            pdf.text(`Length: ${dims.room_length_m?.toFixed(1)}m`, margin + 5, yPos);
            yPos += 5;
            pdf.text(`Width: ${dims.room_width_m?.toFixed(1)}m`, margin + 5, yPos);
            yPos += 5;
            pdf.text(`Height: ${dims.ceiling_height_m?.toFixed(1)}m`, margin + 5, yPos);
            yPos += 5;
            pdf.text(`Area: ${dims.floor_area_m2?.toFixed(1)}m²`, margin + 5, yPos);
            yPos += 5;
            pdf.text(`Confidence: ${((dims.measurement_confidence || 0) * 100).toFixed(0)}%`, margin + 5, yPos);
            yPos += 10;
        }

        // Objects
        if (data.analysis.objects && data.analysis.objects.length > 0) {
            checkPageBreak(40);

            pdf.setFontSize(12);
            pdf.setFont('helvetica', 'bold');
            pdf.text('Detected Objects', margin, yPos);
            yPos += 7;

            pdf.setFontSize(9);
            pdf.setFont('helvetica', 'normal');

            // Table header
            const colWidths = [60, 30, 30, 30];
            const startX = margin + 5;

            pdf.setFont('helvetica', 'bold');
            pdf.text('Name', startX, yPos);
            pdf.text('Location', startX + colWidths[0], yPos);
            pdf.text('Condition', startX + colWidths[0] + colWidths[1], yPos);
            pdf.text('Value', startX + colWidths[0] + colWidths[1] + colWidths[2], yPos);
            yPos += 5;

            // Draw line
            pdf.setDrawColor(200, 200, 200);
            pdf.line(startX, yPos, startX + colWidths.reduce((a, b) => a + b, 0), yPos);
            yPos += 3;

            pdf.setFont('helvetica', 'normal');

            // Table rows (limit to first 15)
            data.analysis.objects.slice(0, 15).forEach(obj => {
                checkPageBreak(5);

                pdf.text(obj.name || 'Unknown', startX, yPos);
                pdf.text(obj.location || '-', startX + colWidths[0], yPos);
                pdf.text(obj.condition || '-', startX + colWidths[0] + colWidths[1], yPos);
                pdf.text(
                    obj.estimated_value ? `$${obj.estimated_value}` : '-',
                    startX + colWidths[0] + colWidths[1] + colWidths[2],
                    yPos
                );
                yPos += 5;
            });

            if (data.analysis.objects.length > 15) {
                pdf.setFont('helvetica', 'italic');
                pdf.setTextColor(100, 100, 100);
                pdf.text(`... and ${data.analysis.objects.length - 15} more objects`, startX, yPos);
                pdf.setTextColor(0, 0, 0);
                pdf.setFont('helvetica', 'normal');
            }

            yPos += 10;
        }
    }

    addWatermark();

    // ===== MATERIALS & COSTS =====

    if (includeMaterials && data.materials && data.materials.length > 0) {
        checkPageBreak(60);

        pdf.setFontSize(16);
        pdf.setFont('helvetica', 'bold');
        pdf.text('Materials & Costs', margin, yPos);
        yPos += 10;

        pdf.setFontSize(9);

        // Table header
        const colWidths = [70, 20, 20, 30, 30];
        const startX = margin + 5;

        pdf.setFont('helvetica', 'bold');
        pdf.text('Material', startX, yPos);
        pdf.text('Qty', startX + colWidths[0], yPos);
        pdf.text('Unit', startX + colWidths[0] + colWidths[1], yPos);
        pdf.text('Unit Cost', startX + colWidths[0] + colWidths[1] + colWidths[2], yPos);
        pdf.text('Total', startX + colWidths[0] + colWidths[1] + colWidths[2] + colWidths[3], yPos);
        yPos += 5;

        pdf.setDrawColor(200, 200, 200);
        pdf.line(startX, yPos, startX + colWidths.reduce((a, b) => a + b, 0), yPos);
        yPos += 3;

        pdf.setFont('helvetica', 'normal');

        // Table rows
        data.materials.forEach(material => {
            checkPageBreak(5);

            pdf.text(material.name, startX, yPos);
            pdf.text(material.quantity.toString(), startX + colWidths[0], yPos);
            pdf.text(material.unit, startX + colWidths[0] + colWidths[1], yPos);
            pdf.text(`$${material.unit_cost_cad.toFixed(2)}`, startX + colWidths[0] + colWidths[1] + colWidths[2], yPos);
            pdf.text(`$${material.total_cost_cad.toFixed(2)}`, startX + colWidths[0] + colWidths[1] + colWidths[2] + colWidths[3], yPos);
            yPos += 5;
        });

        // Total cost
        if (includeCosts && data.totalCost) {
            yPos += 5;
            pdf.setDrawColor(59, 130, 246);
            pdf.line(startX, yPos, startX + colWidths.reduce((a, b) => a + b, 0), yPos);
            yPos += 5;

            pdf.setFont('helvetica', 'bold');
            pdf.setFontSize(12);
            pdf.text('Total Estimated Cost:', startX, yPos);
            pdf.setTextColor(59, 130, 246);
            pdf.text(
                `$${data.totalCost.toFixed(2)} CAD`,
                startX + colWidths.reduce((a, b) => a + b, 0),
                yPos,
                { align: 'right' }
            );
            pdf.setTextColor(0, 0, 0);
            yPos += 10;
        }
    }

    addWatermark();

    // ===== HAZARDS =====

    if (includeHazards && data.analysis?.hazards && data.analysis.hazards.length > 0) {
        checkPageBreak(40);

        pdf.setFontSize(16);
        pdf.setFont('helvetica', 'bold');
        pdf.setTextColor(239, 68, 68); // Red
        pdf.text('⚠ Safety Hazards', margin, yPos);
        pdf.setTextColor(0, 0, 0);
        yPos += 10;

        pdf.setFontSize(10);
        pdf.setFont('helvetica', 'normal');

        data.analysis.hazards.slice(0, 10).forEach(hazard => {
            checkPageBreak(20);

            // Severity badge
            const severityColors: Record<string, [number, number, number]> = {
                critical: [239, 68, 68],
                high: [249, 115, 22],
                moderate: [234, 179, 8],
                low: [34, 197, 94]
            };

            const color = severityColors[hazard.severity || 'moderate'] || [100, 100, 100];
            pdf.setFillColor(...color);
            pdf.rect(margin + 5, yPos - 3, 20, 5, 'F');
            pdf.setTextColor(255, 255, 255);
            pdf.setFontSize(8);
            pdf.text(
                (hazard.severity || 'moderate').toUpperCase(),
                margin + 15,
                yPos,
                { align: 'center' }
            );
            pdf.setTextColor(0, 0, 0);
            pdf.setFontSize(10);

            // Hazard details
            pdf.setFont('helvetica', 'bold');
            pdf.text(hazard.type || 'Unknown Hazard', margin + 30, yPos);
            yPos += 5;

            pdf.setFont('helvetica', 'normal');
            pdf.setFontSize(9);

            if (hazard.location) {
                pdf.text(`Location: ${hazard.location}`, margin + 30, yPos);
                yPos += 4;
            }

            if (hazard.description) {
                const lines = pdf.splitTextToSize(hazard.description, contentWidth - 30);
                pdf.text(lines, margin + 30, yPos);
                yPos += lines.length * 4;
            }

            if (hazard.remediation_cost) {
                pdf.text(`Estimated Fix: $${hazard.remediation_cost} CAD`, margin + 30, yPos);
                yPos += 4;
            }

            pdf.setFontSize(10);
            yPos += 6;
        });

        if (data.analysis.hazards.length > 10) {
            pdf.setFont('helvetica', 'italic');
            pdf.setTextColor(100, 100, 100);
            pdf.text(`... and ${data.analysis.hazards.length - 10} more hazards`, margin + 5, yPos);
            pdf.setTextColor(0, 0, 0);
        }

        yPos += 10;
    }

    addWatermark();

    // ===== OPPORTUNITIES =====

    if (includeOpportunities && data.analysis?.opportunities && data.analysis.opportunities.length > 0) {
        checkPageBreak(40);

        pdf.setFontSize(16);
        pdf.setFont('helvetica', 'bold');
        pdf.setTextColor(34, 197, 94); // Green
        pdf.text('💡 Improvement Opportunities', margin, yPos);
        pdf.setTextColor(0, 0, 0);
        yPos += 10;

        pdf.setFontSize(10);

        data.analysis.opportunities.slice(0, 10).forEach(opp => {
            checkPageBreak(25);

            pdf.setFont('helvetica', 'bold');
            pdf.text(opp.project_name || 'Improvement Project', margin + 5, yPos);
            yPos += 5;

            pdf.setFont('helvetica', 'normal');
            pdf.setFontSize(9);

            const details = [];
            if (opp.roi_estimate) details.push(`ROI: ${opp.roi_estimate}%`);
            if (opp.cost_range) details.push(`Cost: $${opp.cost_range.min}-$${opp.cost_range.max}`);
            if (opp.time_estimate_hours) details.push(`Time: ${opp.time_estimate_hours}h`);
            if (opp.difficulty) details.push(`Difficulty: ${opp.difficulty}`);

            pdf.text(details.join(' • '), margin + 5, yPos);
            yPos += 5;

            if (opp.impact) {
                pdf.setFont('helvetica', 'italic');
                pdf.setTextColor(100, 100, 100);
                pdf.text(`Impact: ${opp.impact}`, margin + 5, yPos);
                pdf.setTextColor(0, 0, 0);
                yPos += 4;
            }

            pdf.setFont('helvetica', 'normal');
            pdf.setFontSize(10);
            yPos += 6;
        });

        if (data.analysis.opportunities.length > 10) {
            pdf.setFont('helvetica', 'italic');
            pdf.setTextColor(100, 100, 100);
            pdf.text(`... and ${data.analysis.opportunities.length - 10} more opportunities`, margin + 5, yPos);
            pdf.setTextColor(0, 0, 0);
        }
    }

    addWatermark();

    // ===== FOOTER PAGE =====

    pdf.addPage();
    yPos = pageHeight / 2 - 20;

    pdf.setFontSize(14);
    pdf.setFont('helvetica', 'bold');
    pdf.text('Generated by HomeView AI', pageWidth / 2, yPos, { align: 'center' });
    yPos += 10;

    pdf.setFontSize(10);
    pdf.setFont('helvetica', 'normal');
    pdf.setTextColor(100, 100, 100);
    pdf.text('AI-Powered Home Renovation Planning', pageWidth / 2, yPos, { align: 'center' });
    yPos += 5;
    pdf.text('https://homerview.ai', pageWidth / 2, yPos, { align: 'center' });

    addWatermark();

    // Return PDF as blob
    return pdf.output('blob');
}

/**
 * Download PDF to user's device
 */
export async function downloadPDF(
    data: TransformationData,
    options?: PDFExportOptions
): Promise<void> {
    const blob = await generatePDFReport(data, options);

    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${data.projectName.replace(/\s+/g, '_')}_${Date.now()}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

/**
 * Share PDF via Web Share API
 */
export async function sharePDF(
    data: TransformationData,
    options?: PDFExportOptions
): Promise<void> {
    if (!navigator.share) {
        throw new Error('Web Share API not supported');
    }

    const blob = await generatePDFReport(data, options);
    const file = new File([blob], `${data.projectName}_renovation_report.pdf`, {
        type: 'application/pdf'
    });

    await navigator.share({
        title: `${data.projectName} - Renovation Report`,
        text: `Check out my ${data.style} ${data.roomType} renovation plan!`,
        files: [file]
    });
}

// ============================================================================
// WORKFLOW PDF EXPORTS - Backend-generated PDFs
// ============================================================================

const API_BASE_URL = 'http://localhost:8000/api/v1/workflows';

/**
 * Export Design Ideas results as PDF (backend-generated)
 */
export async function exportDesignIdeasPDF(result: any): Promise<void> {
    try {
        const axios = (await import('axios')).default;
        
        const response = await axios.post(
            `${API_BASE_URL}/design-ideas/export-pdf`,
            result,
            {
                responseType: 'blob',
                headers: {
                    'Content-Type': 'application/json',
                },
            }
        );

        // Create download link
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `design-ideas-${Date.now()}.pdf`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
    } catch (error) {
        console.error('Failed to export PDF:', error);
        throw new Error('PDF export failed. Please try again.');
    }
}

/**
 * Export Fill Space results as PDF
 */
export async function exportFillSpacePDF(result: any): Promise<void> {
    try {
        const axios = (await import('axios')).default;
        
        const response = await axios.post(
            `${API_BASE_URL}/fill-space/export-pdf`,
            result,
            {
                responseType: 'blob',
                headers: {
                    'Content-Type': 'application/json',
                },
            }
        );

        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `fill-space-${Date.now()}.pdf`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
    } catch (error) {
        console.error('Failed to export PDF:', error);
        throw new Error('PDF export failed. Please try again.');
    }
}

/**
 * Export Product Comparison results as PDF
 */
export async function exportProductComparisonPDF(result: any): Promise<void> {
    try {
        const axios = (await import('axios')).default;
        
        const response = await axios.post(
            `${API_BASE_URL}/product-comparison/export-pdf`,
            result,
            {
                responseType: 'blob',
                headers: {
                    'Content-Type': 'application/json',
                },
            }
        );

        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `product-comparison-${Date.now()}.pdf`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
    } catch (error) {
        console.error('Failed to export PDF:', error);
        throw new Error('PDF export failed. Please try again.');
    }
}
