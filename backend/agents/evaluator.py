"""
Agent Evaluator Framework

Systematic evaluation and benchmarking for agents following Google ADK patterns.
Measures accuracy, latency, tool efficiency, and provides actionable insights.
"""

import logging
import time
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
import statistics

logger = logging.getLogger(__name__)


class MetricType(Enum):
    """Types of evaluation metrics."""
    ACCURACY = "accuracy"
    LATENCY = "latency"
    TOOL_EFFICIENCY = "tool_efficiency"
    COST = "cost"
    USER_SATISFACTION = "user_satisfaction"


@dataclass
class EvaluationResult:
    """Single evaluation result."""
    test_case_id: str
    agent_name: str
    metric_type: MetricType
    score: float
    expected: Optional[Any] = None
    actual: Optional[Any] = None
    latency_ms: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = asdict(self)
        result['metric_type'] = self.metric_type.value
        return result


@dataclass
class BenchmarkReport:
    """Comprehensive benchmark report."""
    agent_name: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    avg_accuracy: float
    avg_latency_ms: float
    avg_tool_calls: float
    detailed_results: List[EvaluationResult]
    recommendations: List[str]
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    @property
    def pass_rate(self) -> float:
        """Calculate pass rate percentage."""
        if self.total_tests == 0:
            return 0.0
        return (self.passed_tests / self.total_tests) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "agent_name": self.agent_name,
            "timestamp": self.timestamp,
            "summary": {
                "total_tests": self.total_tests,
                "passed_tests": self.passed_tests,
                "failed_tests": self.failed_tests,
                "pass_rate": round(self.pass_rate, 2),
                "avg_accuracy": round(self.avg_accuracy, 2),
                "avg_latency_ms": round(self.avg_latency_ms, 2),
                "avg_tool_calls": round(self.avg_tool_calls, 2)
            },
            "recommendations": self.recommendations,
            "detailed_results": [r.to_dict() for r in self.detailed_results]
        }


class AgentEvaluator:
    """
    Evaluation framework for agents.
    
    Provides systematic benchmarking against predefined metrics:
    - Accuracy: Correct output vs expected
    - Latency: Response time
    - Tool Efficiency: Number of tool calls
    - Cost: Token usage and API costs
    
    Example:
        evaluator = AgentEvaluator("fix_repair")
        evaluator.add_test_case(
            test_id="test_1",
            input={"problem": "leaky faucet"},
            expected_output={"diagnosis": "worn washer"},
            accuracy_threshold=0.8
        )
        report = await evaluator.run_benchmark(agent.execute)
    """
    
    def __init__(self, agent_name: str):
        """
        Initialize evaluator.
        
        Args:
            agent_name: Name of agent being evaluated
        """
        self.agent_name = agent_name
        self.test_cases: List[Dict[str, Any]] = []
        self.results: List[EvaluationResult] = []
        
        logger.info(f"✅ AgentEvaluator initialized for {agent_name}")
    
    def add_test_case(
        self,
        test_id: str,
        input_data: Dict[str, Any],
        expected_output: Dict[str, Any],
        accuracy_threshold: float = 0.7,
        max_latency_ms: Optional[float] = None,
        max_tool_calls: Optional[int] = None
    ) -> None:
        """
        Add test case for evaluation.
        
        Args:
            test_id: Unique test identifier
            input_data: Input to agent
            expected_output: Expected agent output
            accuracy_threshold: Minimum accuracy score (0-1)
            max_latency_ms: Maximum acceptable latency
            max_tool_calls: Maximum acceptable tool calls
        """
        test_case = {
            "test_id": test_id,
            "input": input_data,
            "expected": expected_output,
            "accuracy_threshold": accuracy_threshold,
            "max_latency_ms": max_latency_ms,
            "max_tool_calls": max_tool_calls
        }
        self.test_cases.append(test_case)
        logger.debug(f"📝 Added test case: {test_id}")
    
    async def run_benchmark(
        self,
        agent_execute_fn: Callable,
        verbose: bool = True
    ) -> BenchmarkReport:
        """
        Run benchmark on all test cases.
        
        Args:
            agent_execute_fn: Agent's execute method
            verbose: Log detailed progress
            
        Returns:
            Comprehensive benchmark report
        """
        logger.info(f"🏁 Starting benchmark for {self.agent_name} ({len(self.test_cases)} tests)")
        
        self.results = []
        passed = 0
        failed = 0
        
        for test_case in self.test_cases:
            if verbose:
                logger.info(f"  ▶️ Running: {test_case['test_id']}")
            
            # Execute agent and measure latency
            start_time = time.time()
            try:
                actual_output = await agent_execute_fn(**test_case['input'])
                latency_ms = (time.time() - start_time) * 1000
            except Exception as e:
                logger.error(f"  ❌ Test {test_case['test_id']} failed: {e}")
                failed += 1
                self.results.append(EvaluationResult(
                    test_case_id=test_case['test_id'],
                    agent_name=self.agent_name,
                    metric_type=MetricType.ACCURACY,
                    score=0.0,
                    expected=test_case['expected'],
                    actual={"error": str(e)},
                    metadata={"error": True}
                ))
                continue
            
            # Evaluate accuracy
            accuracy_score = self._calculate_accuracy(
                test_case['expected'],
                actual_output
            )
            
            # Evaluate latency
            latency_pass = True
            if test_case['max_latency_ms']:
                latency_pass = latency_ms <= test_case['max_latency_ms']
            
            # Overall pass/fail
            test_passed = (
                accuracy_score >= test_case['accuracy_threshold'] and
                latency_pass
            )
            
            if test_passed:
                passed += 1
            else:
                failed += 1
            
            # Store result
            self.results.append(EvaluationResult(
                test_case_id=test_case['test_id'],
                agent_name=self.agent_name,
                metric_type=MetricType.ACCURACY,
                score=accuracy_score,
                expected=test_case['expected'],
                actual=actual_output,
                latency_ms=latency_ms,
                metadata={
                    "passed": test_passed,
                    "latency_threshold_met": latency_pass
                }
            ))
            
            if verbose:
                status = "✅ PASS" if test_passed else "❌ FAIL"
                logger.info(f"  {status}: Accuracy={accuracy_score:.2f}, Latency={latency_ms:.0f}ms")
        
        # Generate report
        report = self._generate_report(passed, failed)
        logger.info(f"🏁 Benchmark complete: {passed}/{len(self.test_cases)} passed ({report.pass_rate:.1f}%)")
        
        return report
    
    def _calculate_accuracy(
        self,
        expected: Dict[str, Any],
        actual: Any
    ) -> float:
        """
        Calculate accuracy score between expected and actual output.
        
        Simple implementation: checks key overlap.
        Production should use semantic similarity.
        
        Args:
            expected: Expected output
            actual: Actual output
            
        Returns:
            Accuracy score 0-1
        """
        if not isinstance(actual, dict):
            # If agent returned AgentResponse, extract result
            if hasattr(actual, 'result'):
                actual = actual.result
            else:
                return 0.0
        
        # Count matching keys
        matching_keys = 0
        total_keys = len(expected)
        
        for key in expected.keys():
            if key in actual:
                matching_keys += 1
        
        return matching_keys / total_keys if total_keys > 0 else 0.0
    
    def _generate_report(self, passed: int, failed: int) -> BenchmarkReport:
        """Generate comprehensive benchmark report."""
        
        # Calculate averages
        accuracy_scores = [r.score for r in self.results if r.metric_type == MetricType.ACCURACY]
        latencies = [r.latency_ms for r in self.results if r.latency_ms is not None]
        
        avg_accuracy = statistics.mean(accuracy_scores) if accuracy_scores else 0.0
        avg_latency = statistics.mean(latencies) if latencies else 0.0
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            avg_accuracy,
            avg_latency,
            passed,
            failed
        )
        
        return BenchmarkReport(
            agent_name=self.agent_name,
            total_tests=len(self.test_cases),
            passed_tests=passed,
            failed_tests=failed,
            avg_accuracy=avg_accuracy,
            avg_latency_ms=avg_latency,
            avg_tool_calls=0.0,  # TODO: Track tool calls
            detailed_results=self.results,
            recommendations=recommendations
        )
    
    def _generate_recommendations(
        self,
        avg_accuracy: float,
        avg_latency: float,
        passed: int,
        failed: int
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        total = passed + failed
        pass_rate = (passed / total) * 100 if total > 0 else 0
        
        # Accuracy recommendations
        if avg_accuracy < 0.7:
            recommendations.append(
                f"⚠️ Low accuracy ({avg_accuracy:.1%}). Review prompt engineering and expected outputs."
            )
        elif avg_accuracy < 0.85:
            recommendations.append(
                f"📈 Moderate accuracy ({avg_accuracy:.1%}). Consider tuning temperature or adding examples."
            )
        else:
            recommendations.append(
                f"✅ Good accuracy ({avg_accuracy:.1%}). Maintain current approach."
            )
        
        # Latency recommendations
        if avg_latency > 5000:
            recommendations.append(
                f"🐌 High latency ({avg_latency:.0f}ms). Consider caching, parallel execution, or smaller models."
            )
        elif avg_latency > 2000:
            recommendations.append(
                f"⏱️ Moderate latency ({avg_latency:.0f}ms). Monitor for degradation."
            )
        
        # Overall recommendations
        if pass_rate < 70:
            recommendations.append(
                f"🔴 Low pass rate ({pass_rate:.1f}%). Prioritize fixing failing tests."
            )
        elif pass_rate < 90:
            recommendations.append(
                f"🟡 Acceptable pass rate ({pass_rate:.1f}%). Aim for 90%+ for production."
            )
        else:
            recommendations.append(
                f"🟢 Excellent pass rate ({pass_rate:.1f}%). Ready for production."
            )
        
        return recommendations
    
    def export_results(self, filepath: str) -> None:
        """
        Export results to JSON file.
        
        Args:
            filepath: Output file path
        """
        import json
        
        report = self._generate_report(
            sum(1 for r in self.results if r.metadata.get("passed")),
            sum(1 for r in self.results if not r.metadata.get("passed"))
        )
        
        with open(filepath, 'w') as f:
            json.dump(report.to_dict(), f, indent=2)
        
        logger.info(f"📄 Exported results to {filepath}")
