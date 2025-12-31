
    def generate_fix_repair_pdf(
        self,
        report_data: Dict[str, Any],
        logo_base64: Optional[str] = None
    ) -> bytes:
        """
        Generate PDF from fix & repair report data.
        
        Args:
            report_data: Complete fix & repair report dictionary
            logo_base64: Optional base64-encoded logo image
            
        Returns:
            PDF file as bytes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        elements = []
        
        # Cover Page
        elements.extend(self._build_fix_repair_cover(report_data, logo_base64))
        elements.append(PageBreak())
        
        # Problem Diagnosis Section
        if report_data.get('problem_diagnosis'):
            elements.extend(self._build_diagnosis_section(report_data['problem_diagnosis']))
            elements.append(Spacer(1, 0.3*inch))
        
        # Safety Considerations
        if report_data.get('safety_considerations'):
            elements.extend(self._build_safety_section(report_data['safety_considerations']))
            elements.append(Spacer(1, 0.3*inch))
        
        # Repair Instructions
        if report_data.get('repair_instructions'):
            elements.extend(self._build_repair_instructions_section(report_data['repair_instructions']))
            elements.append(PageBreak())
        
        # Parts & Tools
        if report_data.get('parts_and_tools'):
            elements.extend(self._build_parts_tools_section(report_data['parts_and_tools']))
            elements.append(Spacer(1, 0.3*inch))
        
        # Cost Analysis
        if report_data.get('cost_analysis'):
            elements.extend(self._build_cost_analysis_section(report_data['cost_analysis']))
            elements.append(Spacer(1, 0.3*inch))
        
        # YouTube Videos
        if report_data.get('youtube_videos'):
            elements.extend(self._build_youtube_section(report_data['youtube_videos']))
            elements.append(Spacer(1, 0.3*inch))
        
        # When to Call Professional
        if report_data.get('when_to_call_professional'):
            elements.extend(self._build_professional_section(report_data['when_to_call_professional']))
        
        # Build PDF
        doc.build(elements)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def _build_fix_repair_cover(self, report_data: Dict[str, Any], logo_base64: Optional[str] = None):
        """Build cover page for fix & repair PDF."""
        elements = []
        
        # Logo
        if logo_base64:
            try:
                logo_data = base64.b64decode(logo_base64)
                logo_buffer = BytesIO(logo_data)
                logo = Image(logo_buffer, width=2*inch, height=1*inch)
                elements.append(logo)
                elements.append(Spacer(1, 0.3*inch))
            except Exception as e:
                logger.warning(f"Could not add logo: {e}")
        
        # Title
        elements.append(Spacer(1, 1*inch))
        elements.append(Paragraph("Fix & Repair Guide", self.google_styles['Heading1']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Problem Type
        problem_type = report_data.get('problem_diagnosis', {}).get('problem_type', 'Home Repair')
        elements.append(Paragraph(problem_type.title(), self.google_styles['Heading2']))
        elements.append(Spacer(1, 0.5*inch))
        
        # Severity Badge
        severity = report_data.get('problem_diagnosis', {}).get('severity', 'moderate')
        severity_color = {
            'minor': BRAND_GREEN,
            'moderate': colors.HexColor('#FFA500'),
            'major': BRAND_CORAL,
            'critical': colors.HexColor('#DC2626')
        }.get(severity, MEDIUM_GRAY)
        
        severity_table = Table(
            [[Paragraph(f"<b>Severity: {severity.upper()}</b>", self.google_styles['BodyText'])]],
            colWidths=[3*inch]
        )
        severity_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), severity_color),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 14),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('ROUNDEDCORNERS', [10, 10, 10, 10]),
        ]))
        elements.append(severity_table)
        elements.append(Spacer(1, 0.5*inch))
        
        # Generated timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%B %d, %Y")
        elements.append(Paragraph(f"Generated: {timestamp}", self.google_styles['Caption']))
        elements.append(Spacer(1, 0.3*inch))
        elements.append(Paragraph("HomerView.AI - Your AI Home Assistant", self.google_styles['Caption']))
        
        return elements
    
    def _build_diagnosis_section(self, diagnosis: Dict[str, Any]):
        """Build diagnosis section."""
        elements = []
        elements.append(Paragraph("🔍 Problem Diagnosis", self.google_styles['Heading2']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Diagnosis details
        details = [
            ['Problem Type:', diagnosis.get('problem_type', 'N/A')],
            ['Severity:', diagnosis.get('severity', 'N/A').title()],
            ['Safety Level:', diagnosis.get('safety_level', 'N/A').replace('_', ' ').title()],
        ]
        
        table = Table(details, colW

idths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), LIGHT_GRAY),
            ('TEXTCOLOR', (0, 0), (-1, -1), DARK_GRAY),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Roboto-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, MEDIUM_GRAY),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))
        
        # Likely Cause
        if diagnosis.get('likely_cause'):
            elements.append(Paragraph("<b>Likely Cause:</b>", self.google_styles['BodyText']))
            elements.append(Paragraph(diagnosis['likely_cause'], self.google_styles['BodyText']))
        
        return elements
    
    def _build_safety_section(self, safety: Dict[str, Any]):
        """Build safety considerations section."""
        elements = []
        elements.append(Paragraph("⚠️ Safety First!", self.google_styles['Heading2']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Critical Warnings
        if safety.get('critical_warnings'):
            elements.append(Paragraph("<b>🛑 STOP - DO NOT PROCEED IF:</b>", self.google_styles['BodyText']))
            for warning in safety['critical_warnings']:
                elements.append(Paragraph(f"• {warning}", self.google_styles['BodyText']))
            elements.append(Spacer(1, 0.1*inch))
        
        # Safety Equipment
        if safety.get('safety_equipment_required'):
            elements.append(Paragraph("<b>Required Safety Equipment:</b>", self.google_styles['BodyText']))
            for item in safety['safety_equipment_required']:
                elements.append(Paragraph(f"• {item}", self.google_styles['BodyText']))
        
        return elements
    
    def _build_repair_instructions_section(self, instructions: Dict[str, Any]):
        """Build step-by-step repair instructions section."""
        elements = []
        elements.append(Paragraph("📝 Step-by-Step Instructions", self.google_styles['Heading2']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Summary
        elements.append(Paragraph(
            f"<b>Difficulty:</b> {instructions.get('difficulty_level', 'N/A').title()} | "
            f"<b>Estimated Time:</b> {instructions.get('estimated_time', 'N/A')}",
            self.google_styles['BodyText']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Steps
        for step in instructions.get('steps', []):
            elements.append(Paragraph(
                f"<b>Step {step.get('step_number', '?')}:</b> {step.get('instruction', '')}",
                self.google_styles['BodyText']
            ))
            if step.get('safety_note'):
                elements.append(Paragraph(f"⚠️ <i>Safety: {step['safety_note']}</i>", self.google_styles['Caption']))
            elements.append(Spacer(1, 0.15*inch))
        
        # Common Mistakes
        if instructions.get('common_mistakes'):
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph("<b>⚠️ Common Mistakes to Avoid:</b>", self.google_styles['BodyText']))
            for mistake in instructions['common_mistakes']:
                elements.append(Paragraph(f"• {mistake}", self.google_styles['BodyText']))
        
        # Pro Tips
        if instructions.get('pro_tips'):
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph("<b>💡 Pro Tips:</b>", self.google_styles['BodyText']))
            for tip in instructions['pro_tips']:
                elements.append(Paragraph(f"• {tip}", self.google_styles['BodyText']))
        
        return elements
    
    def _build_parts_tools_section(self, parts_tools: Dict[str, Any]):
        """Build parts and tools section."""
        elements = []
        elements.append(Paragraph("🛠️ Parts & Tools Needed", self.google_styles['Heading2']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Required Parts
        if parts_tools.get('required_parts'):
            elements.append(Paragraph("<b>Required Parts:</b>", self.google_styles['BodyText']))
            for part in parts_tools['required_parts']:
                elements.append(Paragraph(
                    f"• <b>{part.get('part_name', 'N/A')}</b> (Qty: {part.get('quantity', 'N/A')})",
                    self.google_styles['BodyText']
                ))
                if part.get('specifications'):
                    elements.append(Paragraph(f"  {part['specifications']}", self.google_styles['Caption']))
            elements.append(Spacer(1, 0.2*inch))
        
        # Required Tools
        if parts_tools.get('required_tools'):
            elements.append(Paragraph("<b>Required Tools:</b>", self.google_styles['BodyText']))
            for tool in parts_tools['required_tools']:
                elements.append(Paragraph(f"• {tool.get('tool_name', 'N/A')}", self.google_styles['BodyText']))
        
        return elements
    
    def _build_cost_analysis_section(self, cost: Dict[str, Any]):
        """Build cost analysis section."""
        elements = []
        elements.append(Paragraph("💰 Cost Analysis", self.google_styles['Heading2']))
        elements.append(Spacer(1, 0.2*inch))
        
        # DIY vs Professional comparison
        diy_cost = cost.get('diy_cost', {})
        pro_cost = cost.get('professional_cost', {})
        
        comparison_data = [
            ['', 'DIY', 'Professional'],
            ['Parts', f"${diy_cost.get('parts', 0):.2f}", f"${pro_cost.get('parts', 0):.2f}"],
            ['Tools', f"${diy_cost.get('tools', 0):.2f}", 'Included'],
            ['Labor', '$0', f"${pro_cost.get('labor', 0):.2f}"],
            ['Total', f"${diy_cost.get('total', 0):.2f}", f"${pro_cost.get('total_estimate', 0):.2f}"],
        ]
        
        table = Table(comparison_data, colWidths=[2*inch, 2*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BRAND_PRIMARY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Roboto-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, MEDIUM_GRAY),
            ('BACKGROUND', (0, -1), (-1, -1), LIGHT_GRAY),
            ('FONTNAME', (0, -1), (-1, -1), 'Roboto-Bold'),
        ]))
        elements.append(table)
        
        # Recommendation
        if cost.get('recommendation'):
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph(f"<b>💡 Recommendation:</b> {cost['recommendation']}", self.google_styles['BodyText']))
        
        return elements
    
    def _build_youtube_section(self, videos: List[Dict[str, Any]]):
        """Build YouTube videos section."""
        elements = []
        elements.append(Paragraph("📺 Recommended Video Tutorials", self.google_styles['Heading2']))
        elements.append(Spacer(1, 0.2*inch))
        
        for video in videos[:5]:  # Top 5 videos
            title = video.get('title', 'Video Tutorial')
            url = video.get('url', '')
            channel = video.get('channel_title', 'Unknown')
            
            elements.append(Paragraph(f"<b>{title}</b>", self.google_styles['BodyText']))
            elements.append(Paragraph(f"Channel: {channel}", self.google_styles['Caption']))
            if url:
                elements.append(Paragraph(f'<link href="{url}">{url}</link>', self.google_styles['Caption']))
            elements.append(Spacer(1, 0.15*inch))
        
        return elements
    
    def _build_professional_section(self, professional: Dict[str, Any]):
        """Build when to call professional section."""
        elements = []
        elements.append(Paragraph("📞 When to Call a Professional", self.google_styles['Heading2']))
        elements.append(Spacer(1, 0.2*inch))
        
        if professional.get('call_professional_if'):
            elements.append(Paragraph("<b>Call a professional if:</b>", self.google_styles['BodyText']))
            for reason in professional['call_professional_if']:
                elements.append(Paragraph(f"⚠️ {reason}", self.google_styles['BodyText']))
        
        return elements
