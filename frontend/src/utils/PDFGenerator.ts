import html2pdf from 'html2pdf.js';

interface PDFOptions {
  filename?: string;
  margin?: number;
  imageQuality?: number;
}

export const generatePDF = async (elementId: string, options: PDFOptions = {}) => {
  const element = document.getElementById(elementId);
  if (!element) {
    console.error(`Element with id ${elementId} not found`);
    return;
  }

  const opt = {
    margin: options.margin || 10,
    filename: options.filename || 'diy-guide.pdf',
    image: { type: 'jpeg', quality: options.imageQuality || 0.98 },
    html2canvas: { scale: 2, useCORS: true, logging: true },
    jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' }
  };

  try {
    // Add specific print class to body during generation
    document.body.classList.add('generating-pdf');
    
    await html2pdf().set(opt).from(element).save();
    
    document.body.classList.remove('generating-pdf');
  } catch (error) {
    console.error('Error generating PDF:', error);
    document.body.classList.remove('generating-pdf');
    throw error;
  }
};
