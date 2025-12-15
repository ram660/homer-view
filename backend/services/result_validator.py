"""
Result Validation Service

Validates accuracy and quality of AI-generated results across all workflow stages:
- Dimension extraction accuracy
- Prompt generation quality
- Pricing accuracy
- Product relevance
- Overall data integrity
- Execution flow validation
"""

import re
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import math


@dataclass
class ValidationResult:
    """Result of a validation check"""
    is_valid: bool
    score: float  # 0.0 to 1.0
    issues: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AccuracyReport:
    """Comprehensive accuracy report for a workflow session"""
    session_id: str
    timestamp: str
    overall_score: float  # 0.0 to 1.0
    
    # Component scores
    dimension_accuracy: ValidationResult
    prompt_quality: ValidationResult
    pricing_accuracy: ValidationResult
    product_relevance: ValidationResult
    flow_integrity: ValidationResult
    
    # Aggregated insights
    critical_issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class DimensionValidator:
    """Validate dimension extraction accuracy"""
    
    # Known reference dimensions for common objects (in meters)
    REFERENCE_OBJECTS = {
        'door': {'height': 2.1, 'width': 0.9, 'tolerance': 0.15},
        'window': {'height': 1.5, 'width': 1.2, 'tolerance': 0.2},
        'kitchen_counter': {'height': 0.9, 'width': 0.6, 'tolerance': 0.1},
        'ceiling_standard': {'height': 2.7, 'tolerance': 0.3},
        'ceiling_high': {'height': 3.0, 'tolerance': 0.3},
    }
    
    # Realistic dimension ranges
    DIMENSION_RANGES = {
        'width_m': (2.0, 8.0),      # 2m to 8m
        'length_m': (2.0, 10.0),     # 2m to 10m
        'ceiling_height_m': (2.4, 4.0),  # 2.4m to 4m
        'floor_area_m2': (4.0, 80.0),    # 4m² to 80m²
    }
    
    @classmethod
    def validate(cls, dimensions: Dict[str, Any], ground_truth: Optional[Dict] = None) -> ValidationResult:
        """
        Validate dimension extraction.
        
        Args:
            dimensions: Extracted dimensions from AI
            ground_truth: Optional known correct dimensions for comparison
        
        Returns:
            ValidationResult with accuracy score and issues
        """
        issues = []
        warnings = []
        metadata = {}
        
        # Check required fields
        required = ['width_m', 'length_m', 'ceiling_height_m', 'floor_area_m2']
        missing = [f for f in required if f not in dimensions or dimensions[f] is None]
        
        if missing:
            issues.append(f"Missing required dimensions: {', '.join(missing)}")
        
        # Validate ranges
        for field, (min_val, max_val) in cls.DIMENSION_RANGES.items():
            if field in dimensions and dimensions[field] is not None:
                value = dimensions[field]
                if not isinstance(value, (int, float)):
                    issues.append(f"{field} must be numeric, got {type(value).__name__}")
                elif value < min_val or value > max_val:
                    issues.append(f"{field}={value:.2f}m out of realistic range [{min_val}-{max_val}]")
        
        # Validate mathematical consistency
        if all(dimensions.get(k) for k in ['width_m', 'length_m', 'floor_area_m2']):
            width = dimensions['width_m']
            length = dimensions['length_m']
            area = dimensions['floor_area_m2']
            expected_area = width * length
            
            # Allow 15% tolerance for irregular shapes
            area_diff_pct = abs(area - expected_area) / expected_area * 100
            
            if area_diff_pct > 15:
                warnings.append(
                    f"Area inconsistency: {width}m × {length}m = {expected_area:.1f}m², "
                    f"but reported area is {area:.1f}m² ({area_diff_pct:.1f}% difference)"
                )
            
            metadata['area_consistency_pct'] = 100 - area_diff_pct
        
        # Compare against ground truth if provided
        if ground_truth:
            accuracy_scores = []
            for field in required:
                if field in ground_truth and field in dimensions:
                    true_val = ground_truth[field]
                    pred_val = dimensions[field]
                    
                    if true_val > 0:
                        error_pct = abs(true_val - pred_val) / true_val * 100
                        accuracy = max(0, 100 - error_pct)
                        accuracy_scores.append(accuracy)
                        
                        metadata[f'{field}_error_pct'] = error_pct
                        metadata[f'{field}_accuracy'] = accuracy
                        
                        if error_pct > 20:
                            issues.append(
                                f"{field}: {error_pct:.1f}% error "
                                f"(expected {true_val:.2f}, got {pred_val:.2f})"
                            )
            
            if accuracy_scores:
                metadata['ground_truth_avg_accuracy'] = sum(accuracy_scores) / len(accuracy_scores)
        
        # Calculate validation method confidence
        if 'method' in dimensions:
            method = dimensions['method']
            confidence_map = {
                'door_reference': 0.9,
                'window_reference': 0.8,
                'tile_counting': 0.95,
                'perspective_analysis': 0.7,
                'object_detection': 0.75,
                'estimation': 0.5
            }
            metadata['extraction_method'] = method
            metadata['method_confidence'] = confidence_map.get(method, 0.6)
        
        # Calculate overall score
        score = 1.0
        if issues:
            score -= len(issues) * 0.2  # -20% per critical issue
        if warnings:
            score -= len(warnings) * 0.05  # -5% per warning
        
        score = max(0.0, min(1.0, score))
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            score=score,
            issues=issues,
            warnings=warnings,
            metadata=metadata
        )


class PromptQualityValidator:
    """Validate AI prompt generation quality"""
    
    # Quality indicators
    QUALITY_KEYWORDS = {
        'specificity': ['specific', 'detailed', 'exact', 'precise', 'particular'],
        'constraints': ['preserve', 'maintain', 'keep', 'unchanged', 'identical'],
        'style_terms': ['modern', 'rustic', 'coastal', 'industrial', 'traditional', 'scandinavian'],
        'material_terms': ['wood', 'tile', 'granite', 'marble', 'laminate', 'quartz'],
        'color_terms': ['white', 'black', 'gray', 'beige', 'blue', 'green', 'warm', 'cool']
    }
    
    @classmethod
    def validate(cls, prompt: str, context: Dict[str, Any]) -> ValidationResult:
        """
        Validate prompt quality.
        
        Args:
            prompt: Generated prompt text
            context: Context that should be reflected in prompt (style, room_type, dimensions)
        
        Returns:
            ValidationResult with quality score
        """
        issues = []
        warnings = []
        metadata = {}
        
        if not prompt or not prompt.strip():
            issues.append("Prompt is empty")
            return ValidationResult(is_valid=False, score=0.0, issues=issues)
        
        prompt_lower = prompt.lower()
        
        # Check length (optimal: 50-500 characters)
        prompt_len = len(prompt)
        metadata['prompt_length'] = prompt_len
        
        if prompt_len < 20:
            warnings.append(f"Prompt too short ({prompt_len} chars) - may lack detail")
        elif prompt_len > 1000:
            warnings.append(f"Prompt too long ({prompt_len} chars) - may confuse model")
        
        # Check for dimension preservation instructions
        has_dimension_constraints = any(
            keyword in prompt_lower 
            for keyword in ['preserve', 'maintain', 'exact', 'dimension', 'size', 'unchanged']
        )
        
        if 'dimensions' in context and not has_dimension_constraints:
            warnings.append("Prompt doesn't explicitly preserve dimensions")
        
        metadata['has_dimension_constraints'] = has_dimension_constraints
        
        # Check for style terms
        if 'style' in context:
            expected_style = context['style'].lower()
            if expected_style not in prompt_lower:
                issues.append(f"Prompt missing expected style: '{context['style']}'")
        
        # Check for room type mention
        if 'room_type' in context:
            room_type = context['room_type'].lower()
            if room_type not in prompt_lower:
                warnings.append(f"Prompt doesn't mention room type: '{context['room_type']}'")
        
        # Analyze quality indicators
        quality_scores = {}
        for category, keywords in cls.QUALITY_KEYWORDS.items():
            matches = sum(1 for kw in keywords if kw in prompt_lower)
            quality_scores[f'{category}_count'] = matches
        
        metadata['quality_indicators'] = quality_scores
        
        # Check for vague terms (red flags)
        vague_terms = ['nice', 'good', 'better', 'improve', 'enhance', 'upgrade']
        vague_count = sum(1 for term in vague_terms if term in prompt_lower)
        
        if vague_count > 2:
            warnings.append(f"Prompt contains {vague_count} vague terms - may lack specificity")
        
        metadata['vague_term_count'] = vague_count
        
        # Check for measurements
        has_measurements = bool(re.search(r'\d+\.?\d*\s*(m|meter|meters|ft|feet)', prompt_lower))
        metadata['includes_measurements'] = has_measurements
        
        if 'dimensions' in context and not has_measurements:
            warnings.append("Prompt doesn't include specific measurements")
        
        # Calculate overall quality score
        score = 0.7  # Base score
        
        # Bonuses
        if has_dimension_constraints:
            score += 0.1
        if has_measurements:
            score += 0.1
        if sum(quality_scores.values()) >= 3:
            score += 0.1
        
        # Penalties
        score -= vague_count * 0.03
        score -= len(issues) * 0.2
        score -= len(warnings) * 0.05
        
        score = max(0.0, min(1.0, score))
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            score=score,
            issues=issues,
            warnings=warnings,
            metadata=metadata
        )


class PricingValidator:
    """Validate pricing accuracy"""
    
    # Market price ranges (CAD) - updated regularly
    MATERIAL_PRICE_RANGES = {
        'ceramic_tile_sqft': (2.0, 8.0),
        'porcelain_tile_sqft': (4.0, 15.0),
        'hardwood_flooring_sqft': (5.0, 20.0),
        'laminate_flooring_sqft': (2.0, 6.0),
        'granite_countertop_sqft': (40.0, 100.0),
        'quartz_countertop_sqft': (50.0, 120.0),
        'cabinet_linear_ft': (100.0, 500.0),
        'paint_gallon': (30.0, 80.0),
    }
    
    # Labor rates (CAD per hour)
    LABOR_RATES = {
        'general': (30.0, 60.0),
        'plumbing': (60.0, 120.0),
        'electrical': (70.0, 130.0),
        'tiling': (40.0, 80.0),
        'carpentry': (50.0, 100.0),
    }
    
    @classmethod
    def validate(
        cls, 
        cost_estimate: Dict[str, Any],
        dimensions: Optional[Dict] = None
    ) -> ValidationResult:
        """
        Validate pricing accuracy.
        
        Args:
            cost_estimate: Generated cost estimate with materials and labor
            dimensions: Room dimensions for quantity validation
        
        Returns:
            ValidationResult with pricing accuracy score
        """
        issues = []
        warnings = []
        metadata = {}
        
        if not cost_estimate:
            issues.append("Cost estimate is empty")
            return ValidationResult(is_valid=False, score=0.0, issues=issues)
        
        # Validate material costs
        materials = cost_estimate.get('materials', [])
        total_material_cost = 0
        material_count = 0
        
        for idx, material in enumerate(materials):
            material_count += 1
            
            # Check required fields
            required_fields = ['name', 'quantity', 'unit_cost_cad', 'total_cost_cad']
            missing = [f for f in required_fields if f not in material]
            
            if missing:
                issues.append(f"Material {idx+1} missing fields: {', '.join(missing)}")
                continue
            
            name = material['name'].lower()
            quantity = material['quantity']
            unit_cost = material['unit_cost_cad']
            total_cost = material['total_cost_cad']
            
            # Validate math
            expected_total = quantity * unit_cost
            cost_diff_pct = abs(total_cost - expected_total) / expected_total * 100 if expected_total > 0 else 100
            
            if cost_diff_pct > 1:  # Allow 1% rounding tolerance
                issues.append(
                    f"Material '{material['name']}': "
                    f"{quantity} × ${unit_cost:.2f} = ${expected_total:.2f}, "
                    f"but total is ${total_cost:.2f}"
                )
            
            total_material_cost += total_cost
            
            # Check unit price against market ranges
            material_type = cls._classify_material(name)
            if material_type in cls.MATERIAL_PRICE_RANGES:
                min_price, max_price = cls.MATERIAL_PRICE_RANGES[material_type]
                
                if unit_cost < min_price * 0.5:
                    warnings.append(
                        f"Material '{material['name']}': ${unit_cost:.2f}/{material['unit']} "
                        f"seems too low (market: ${min_price:.2f}-${max_price:.2f})"
                    )
                elif unit_cost > max_price * 1.5:
                    warnings.append(
                        f"Material '{material['name']}': ${unit_cost:.2f}/{material['unit']} "
                        f"seems too high (market: ${min_price:.2f}-${max_price:.2f})"
                    )
        
        metadata['material_count'] = material_count
        metadata['total_material_cost'] = total_material_cost
        
        # Validate labor costs
        labor_hours = cost_estimate.get('estimated_labor_hours', 0)
        labor_cost = cost_estimate.get('estimated_labor_cost', 0)
        
        if labor_hours > 0:
            hourly_rate = labor_cost / labor_hours
            metadata['implied_hourly_rate'] = hourly_rate
            
            min_rate, max_rate = cls.LABOR_RATES['general']
            
            if hourly_rate < min_rate * 0.8:
                warnings.append(f"Labor rate ${hourly_rate:.2f}/hr seems low (typical: ${min_rate:.2f}-${max_rate:.2f})")
            elif hourly_rate > max_rate * 1.5:
                warnings.append(f"Labor rate ${hourly_rate:.2f}/hr seems high (typical: ${min_rate:.2f}-${max_rate:.2f})")
        
        # Validate quantity reasonableness
        if dimensions and 'floor_area_m2' in dimensions:
            floor_area_sqft = dimensions['floor_area_m2'] * 10.764  # Convert to sq ft
            
            for material in materials:
                name = material['name'].lower()
                quantity = material['quantity']
                unit = material.get('unit', '').lower()
                
                if 'floor' in name or 'tile' in name:
                    if 'sqft' in unit or 'sq ft' in unit:
                        # Floor materials should roughly match floor area
                        if quantity < floor_area_sqft * 0.8 or quantity > floor_area_sqft * 1.3:
                            warnings.append(
                                f"Flooring quantity {quantity:.1f} {unit} doesn't match "
                                f"floor area {floor_area_sqft:.1f} sq ft"
                            )
        
        # Calculate overall score
        score = 1.0
        score -= len(issues) * 0.15
        score -= len(warnings) * 0.05
        score = max(0.0, min(1.0, score))
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            score=score,
            issues=issues,
            warnings=warnings,
            metadata=metadata
        )
    
    @staticmethod
    def _classify_material(name: str) -> str:
        """Classify material by name to match price ranges"""
        name_lower = name.lower()
        
        if 'ceramic' in name_lower and 'tile' in name_lower:
            return 'ceramic_tile_sqft'
        elif 'porcelain' in name_lower and 'tile' in name_lower:
            return 'porcelain_tile_sqft'
        elif 'hardwood' in name_lower:
            return 'hardwood_flooring_sqft'
        elif 'laminate' in name_lower:
            return 'laminate_flooring_sqft'
        elif 'granite' in name_lower:
            return 'granite_countertop_sqft'
        elif 'quartz' in name_lower:
            return 'quartz_countertop_sqft'
        elif 'cabinet' in name_lower:
            return 'cabinet_linear_ft'
        elif 'paint' in name_lower:
            return 'paint_gallon'
        
        return 'unknown'


class ProductRelevanceValidator:
    """Validate product suggestions and links"""
    
    @classmethod
    def validate(
        cls,
        products: Dict[str, Any],
        context: Dict[str, Any]
    ) -> ValidationResult:
        """
        Validate product relevance and links.
        
        Args:
            products: Product links and suggestions
            context: Context (style, materials, room_type)
        
        Returns:
            ValidationResult with relevance score
        """
        issues = []
        warnings = []
        metadata = {}
        
        if not products:
            warnings.append("No product suggestions provided")
            return ValidationResult(is_valid=True, score=0.5, warnings=warnings)
        
        # Check for search links
        search_links = products.get('search_links', {})
        expected_retailers = ['home_depot', 'lowes', 'amazon']
        
        link_count = 0
        for retailer in expected_retailers:
            if retailer in search_links and search_links[retailer]:
                link_url = search_links[retailer]
                
                # Validate URL format
                if not link_url.startswith('http'):
                    issues.append(f"{retailer} link invalid: {link_url}")
                else:
                    link_count += 1
                    
                    # Check if URL contains relevant search terms
                    if 'style' in context:
                        style = context['style'].lower()
                        if style not in link_url.lower():
                            warnings.append(f"{retailer} link may not include style '{style}'")
        
        metadata['retailer_link_count'] = link_count
        metadata['expected_retailers'] = len(expected_retailers)
        
        if link_count == 0:
            issues.append("No valid retailer links provided")
        
        # Check tutorial links
        tutorial_links = products.get('tutorial_links', [])
        metadata['tutorial_count'] = len(tutorial_links)
        
        for idx, tutorial in enumerate(tutorial_links):
            if 'url' not in tutorial:
                issues.append(f"Tutorial {idx+1} missing URL")
            elif not tutorial['url'].startswith('http'):
                issues.append(f"Tutorial {idx+1} invalid URL: {tutorial['url']}")
            
            if 'title' not in tutorial or not tutorial['title']:
                warnings.append(f"Tutorial {idx+1} missing title")
        
        # Calculate score
        score = 0.5  # Base score
        
        # Bonuses
        score += (link_count / len(expected_retailers)) * 0.3
        if len(tutorial_links) >= 2:
            score += 0.2
        
        # Penalties
        score -= len(issues) * 0.2
        score -= len(warnings) * 0.05
        
        score = max(0.0, min(1.0, score))
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            score=score,
            issues=issues,
            warnings=warnings,
            metadata=metadata
        )


class FlowIntegrityValidator:
    """Validate execution flow and data propagation"""
    
    @classmethod
    def validate(cls, execution_log: List[Dict[str, Any]]) -> ValidationResult:
        """
        Validate execution flow integrity.
        
        Args:
            execution_log: List of execution events
        
        Returns:
            ValidationResult with flow integrity score
        """
        issues = []
        warnings = []
        metadata = {}
        
        if not execution_log:
            issues.append("Execution log is empty")
            return ValidationResult(is_valid=False, score=0.0, issues=issues)
        
        # Expected event sequence
        expected_sequence = [
            'session_start',
            'llm_prompt',     # Dimension extraction
            'llm_response',
            'llm_prompt',     # Image generation prompt
            'image_generation',
            'session_end'
        ]
        
        # Extract event types
        event_types = [event.get('type') for event in execution_log]
        metadata['event_count'] = len(event_types)
        metadata['event_sequence'] = event_types
        
        # Check for required events
        required_events = ['session_start', 'session_end']
        missing_required = [e for e in required_events if e not in event_types]
        
        if missing_required:
            issues.append(f"Missing required events: {', '.join(missing_required)}")
        
        # Check session consistency
        session_ids = set()
        for event in execution_log:
            if 'session_id' in event:
                session_ids.add(event['session_id'])
        
        if len(session_ids) > 1:
            warnings.append(f"Multiple session IDs in log: {session_ids}")
        
        metadata['session_id_count'] = len(session_ids)
        
        # Check for errors
        error_events = [e for e in execution_log if e.get('type') == 'error']
        metadata['error_count'] = len(error_events)
        
        if error_events:
            for err in error_events:
                issues.append(f"Error in execution: {err.get('data', {}).get('error', 'Unknown error')}")
        
        # Check timing progression
        timestamps = []
        for event in execution_log:
            if 'timestamp' in event:
                try:
                    ts = datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00'))
                    timestamps.append(ts)
                except:
                    pass
        
        if timestamps:
            # Check if timestamps are monotonically increasing
            for i in range(1, len(timestamps)):
                if timestamps[i] < timestamps[i-1]:
                    warnings.append(f"Timestamp out of order at event {i}")
            
            # Calculate total duration
            if len(timestamps) >= 2:
                total_duration = (timestamps[-1] - timestamps[0]).total_seconds()
                metadata['total_duration_seconds'] = total_duration
                
                # Warn if execution took too long
                if total_duration > 60:
                    warnings.append(f"Execution took {total_duration:.1f}s (>60s threshold)")
        
        # Check data propagation
        dimension_extracted = False
        dimension_used = False
        
        for event in execution_log:
            data = event.get('data', {})
            
            # Check if dimensions were extracted
            if 'dimensions' in data and data['dimensions']:
                dimension_extracted = True
            
            # Check if dimensions were used in prompts
            if event.get('type') == 'llm_prompt':
                prompt = str(data.get('prompt', ''))
                if any(kw in prompt.lower() for kw in ['dimension', 'width', 'length', 'meter', 'size']):
                    dimension_used = True
        
        metadata['dimension_extracted'] = dimension_extracted
        metadata['dimension_used_in_prompt'] = dimension_used
        
        if dimension_extracted and not dimension_used:
            warnings.append("Dimensions extracted but not used in generation prompt")
        
        # Calculate overall score
        score = 1.0
        score -= len(issues) * 0.2
        score -= len(warnings) * 0.05
        score = max(0.0, min(1.0, score))
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            score=score,
            issues=issues,
            warnings=warnings,
            metadata=metadata
        )


class ResultValidator:
    """Main validator orchestrator"""
    
    @classmethod
    def validate_session(
        cls,
        session_data: Dict[str, Any],
        execution_log: List[Dict[str, Any]],
        ground_truth: Optional[Dict[str, Any]] = None
    ) -> AccuracyReport:
        """
        Comprehensive validation of a workflow session.
        
        Args:
            session_data: Session data including dimensions, cost_estimate, products
            execution_log: Execution events log
            ground_truth: Optional known correct values for comparison
        
        Returns:
            AccuracyReport with detailed accuracy assessment
        """
        session_id = session_data.get('session_id', 'unknown')
        
        # Validate each component
        dimension_result = DimensionValidator.validate(
            dimensions=session_data.get('dimensions', {}),
            ground_truth=ground_truth.get('dimensions') if ground_truth else None
        )
        
        # Extract prompt from execution log
        prompt = ""
        for event in execution_log:
            if event.get('type') == 'llm_prompt' and 'image_generation' in str(event.get('data', {})):
                prompt = event['data'].get('prompt', '')
                break
        
        prompt_result = PromptQualityValidator.validate(
            prompt=prompt,
            context={
                'style': session_data.get('style'),
                'room_type': session_data.get('dimensions', {}).get('room_type'),
                'dimensions': session_data.get('dimensions')
            }
        )
        
        pricing_result = PricingValidator.validate(
            cost_estimate=session_data.get('cost_estimate', {}),
            dimensions=session_data.get('dimensions')
        )
        
        product_result = ProductRelevanceValidator.validate(
            products={
                'search_links': session_data.get('product_links', {}),
                'tutorial_links': session_data.get('tutorial_links', [])
            },
            context={
                'style': session_data.get('style'),
                'room_type': session_data.get('dimensions', {}).get('room_type')
            }
        )
        
        flow_result = FlowIntegrityValidator.validate(execution_log)
        
        # Calculate overall score (weighted average)
        weights = {
            'dimension': 0.25,
            'prompt': 0.20,
            'pricing': 0.25,
            'product': 0.10,
            'flow': 0.20
        }
        
        overall_score = (
            dimension_result.score * weights['dimension'] +
            prompt_result.score * weights['prompt'] +
            pricing_result.score * weights['pricing'] +
            product_result.score * weights['product'] +
            flow_result.score * weights['flow']
        )
        
        # Collect critical issues
        critical_issues = []
        for result in [dimension_result, prompt_result, pricing_result, product_result, flow_result]:
            critical_issues.extend(result.issues)
        
        # Generate recommendations
        recommendations = []
        
        if dimension_result.score < 0.7:
            recommendations.append("Improve dimension extraction: consider using tile counting or multiple reference objects")
        
        if prompt_result.score < 0.7:
            recommendations.append("Enhance prompt generation: include specific measurements and preservation constraints")
        
        if pricing_result.score < 0.7:
            recommendations.append("Review pricing data sources: ensure material costs are current")
        
        if product_result.score < 0.5:
            recommendations.append("Add more product links and DIY tutorials")
        
        if flow_result.score < 0.8:
            recommendations.append("Review execution flow: check for missing steps or errors")
        
        return AccuracyReport(
            session_id=session_id,
            timestamp=datetime.now().isoformat(),
            overall_score=overall_score,
            dimension_accuracy=dimension_result,
            prompt_quality=prompt_result,
            pricing_accuracy=pricing_result,
            product_relevance=product_result,
            flow_integrity=flow_result,
            critical_issues=critical_issues,
            recommendations=recommendations
        )
    
    @classmethod
    def print_report(cls, report: AccuracyReport):
        """Print formatted accuracy report"""
        
        print("\n" + "="*80)
        print(f"ACCURACY REPORT - Session {report.session_id}")
        print("="*80)
        
        print(f"\n⭐ Overall Score: {report.overall_score:.1%}")
        print(f"   Generated: {report.timestamp}")
        
        # Component scores
        print("\n📊 Component Scores:")
        scores = [
            ("Dimension Extraction", report.dimension_accuracy),
            ("Prompt Quality", report.prompt_quality),
            ("Pricing Accuracy", report.pricing_accuracy),
            ("Product Relevance", report.product_relevance),
            ("Flow Integrity", report.flow_integrity)
        ]
        
        for name, result in scores:
            status = "✅" if result.is_valid else "❌"
            print(f"   {status} {name:25s} {result.score:.1%}")
        
        # Critical issues
        if report.critical_issues:
            print(f"\n⚠️  Critical Issues ({len(report.critical_issues)}):")
            for issue in report.critical_issues:
                print(f"   • {issue}")
        else:
            print("\n✅ No critical issues found")
        
        # Recommendations
        if report.recommendations:
            print(f"\n💡 Recommendations:")
            for rec in report.recommendations:
                print(f"   • {rec}")
        
        print("\n" + "="*80 + "\n")
