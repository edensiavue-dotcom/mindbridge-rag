"""
A/B Testing Framework
Framework for comparing OpenAI and local AI responses
"""
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import statistics
from scipy import stats
from .korean_quality_assessor import KoreanQualityAssessor

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ABTestingFramework:
    """
    A/B Testing Framework for comparing OpenAI vs Local AI responses
    """
    
    def __init__(self):
        """Initialize A/B Testing Framework"""
        self.quality_assessor = KoreanQualityAssessor()
        self.baseline_score = None
        self.confidence_level = 0.95
        
        logger.info("ABTestingFramework initialized")
    
    def compare_responses(self, openai_response: str, local_ai_response: str) -> Dict[str, Any]:
        """
        Compare OpenAI and local AI responses
        
        Args:
            openai_response: Response from OpenAI
            local_ai_response: Response from local AI
            
        Returns:
            Comparison results with scores and winner
        """
        # Assess both responses
        openai_scores = self.quality_assessor.assess_comprehensive_quality(openai_response)
        local_ai_scores = self.quality_assessor.assess_comprehensive_quality(local_ai_response)
        
        # Determine winner
        openai_overall = openai_scores['overall_score']
        local_ai_overall = local_ai_scores['overall_score']
        
        if openai_overall > local_ai_overall:
            winner = 'openai'
            confidence = min((openai_overall - local_ai_overall) * 2, 1.0)
        elif local_ai_overall > openai_overall:
            winner = 'local_ai'
            confidence = min((local_ai_overall - openai_overall) * 2, 1.0)
        else:
            winner = 'tie'
            confidence = 0.0
        
        return {
            'openai_response': openai_response,
            'local_ai_response': local_ai_response,
            'openai_scores': openai_scores,
            'local_ai_scores': local_ai_scores,
            'winner': winner,
            'confidence': confidence,
            'quality_difference': abs(openai_overall - local_ai_overall),
            'timestamp': datetime.now()
        }
    
    def run_ab_test(self, test_cases: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Run A/B test on multiple test cases
        
        Args:
            test_cases: List of test cases with prompt, openai_response, local_ai_response
            
        Returns:
            Complete A/B test results with summary statistics
        """
        results = []
        
        for i, test_case in enumerate(test_cases):
            logger.info(f"Processing test case {i+1}/{len(test_cases)}")
            
            comparison = self.compare_responses(
                test_case['openai_response'],
                test_case['local_ai_response']
            )
            
            # Add test case info
            comparison['prompt'] = test_case['prompt']
            comparison['test_case_id'] = i + 1
            
            results.append(comparison)
        
        # Calculate summary statistics
        summary = self._calculate_summary_statistics(results)
        
        return {
            'test_results': results,
            'summary': summary,
            'test_metadata': {
                'total_test_cases': len(test_cases),
                'framework_version': '1.0',
                'timestamp': datetime.now()
            }
        }
    
    def _calculate_summary_statistics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate summary statistics from A/B test results"""
        total_tests = len(results)
        openai_wins = len([r for r in results if r['winner'] == 'openai'])
        local_ai_wins = len([r for r in results if r['winner'] == 'local_ai'])
        ties = len([r for r in results if r['winner'] == 'tie'])
        
        # Calculate average scores
        openai_scores = [r['openai_scores']['overall_score'] for r in results]
        local_ai_scores = [r['local_ai_scores']['overall_score'] for r in results]
        
        avg_openai_score = statistics.mean(openai_scores)
        avg_local_ai_score = statistics.mean(local_ai_scores)
        avg_quality_difference = statistics.mean([r['quality_difference'] for r in results])
        
        # Calculate win rates
        openai_win_rate = openai_wins / total_tests if total_tests > 0 else 0
        local_ai_win_rate = local_ai_wins / total_tests if total_tests > 0 else 0
        
        # Calculate detailed score breakdowns
        score_breakdown = self._calculate_score_breakdown(results)
        
        # Test statistical significance if enough data
        statistical_significance = None
        if len(results) >= 5:  # Need at least 5 samples for meaningful statistics
            openai_overall_scores = [r['openai_scores']['overall_score'] for r in results]
            local_ai_overall_scores = [r['local_ai_scores']['overall_score'] for r in results]
            statistical_significance = self.test_statistical_significance(
                openai_overall_scores, local_ai_overall_scores
            )
        
        return {
            'total_tests': total_tests,
            'openai_wins': openai_wins,
            'local_ai_wins': local_ai_wins,
            'ties': ties,
            'openai_win_rate': openai_win_rate,
            'local_ai_win_rate': local_ai_win_rate,
            'average_openai_score': avg_openai_score,
            'average_local_ai_score': avg_local_ai_score,
            'average_quality_difference': avg_quality_difference,
            'score_breakdown': score_breakdown,
            'statistical_significance': statistical_significance
        }
    
    def _calculate_score_breakdown(self, results: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
        """Calculate detailed score breakdown by category"""
        categories = ['grammar_score', 'naturalness_score', 'counseling_tone_score', 
                     'empathy_score', 'cultural_appropriateness_score']
        
        breakdown = {}
        
        for category in categories:
            openai_category_scores = [r['openai_scores'][category] for r in results]
            local_ai_category_scores = [r['local_ai_scores'][category] for r in results]
            
            breakdown[category] = {
                'openai_average': statistics.mean(openai_category_scores),
                'local_ai_average': statistics.mean(local_ai_category_scores),
                'difference': statistics.mean(openai_category_scores) - statistics.mean(local_ai_category_scores)
            }
        
        return breakdown
    
    def generate_comparison_report(self, ab_test_results: Dict[str, Any]) -> str:
        """
        Generate detailed comparison report
        
        Args:
            ab_test_results: Results from run_ab_test
            
        Returns:
            Formatted report string
        """
        summary = ab_test_results['summary']
        
        report = f"""
# A/B 테스트 비교 리포트

## 전체 요약
- 총 테스트 케이스: {summary['total_tests']}개
- OpenAI 승리: {summary['openai_wins']}개 ({summary['openai_win_rate']:.1%})
- Local AI 승리: {summary['local_ai_wins']}개 ({summary['local_ai_win_rate']:.1%})
- 무승부: {summary['ties']}개

## 품질 점수 비교
- OpenAI 평균 점수: {summary['average_openai_score']:.3f}
- Local AI 평균 점수: {summary['average_local_ai_score']:.3f}
- 평균 품질 차이: {summary['average_quality_difference']:.3f}

## 세부 카테고리별 분석
"""
        
        score_breakdown = summary['score_breakdown']
        for category, scores in score_breakdown.items():
            category_name = {
                'grammar_score': '문법',
                'naturalness_score': '자연스러움',
                'counseling_tone_score': '상담 톤',
                'empathy_score': '공감',
                'cultural_appropriateness_score': '문화적 적절성'
            }.get(category, category)
            
            report += f"""
### {category_name}
- OpenAI: {scores['openai_average']:.3f}
- Local AI: {scores['local_ai_average']:.3f}
- 차이: {scores['difference']:.3f}
"""
        
        # Add recommendations
        if summary['local_ai_win_rate'] >= 0.5:
            report += "\n## 권장사항\nLocal AI가 우수한 성능을 보이고 있습니다. 프로덕션 환경에서 사용을 고려해볼 수 있습니다."
        elif summary['average_local_ai_score'] >= 0.8:
            report += "\n## 권장사항\nLocal AI가 양호한 성능을 보이고 있습니다. 추가 최적화 후 사용을 고려해볼 수 있습니다."
        else:
            report += "\n## 권장사항\nLocal AI의 성능 개선이 필요합니다. 모델 튜닝이나 다른 모델 사용을 고려해보세요."
        
        return report
    
    def test_statistical_significance(self, openai_scores: List[float], 
                                    local_ai_scores: List[float]) -> Dict[str, Any]:
        """
        Test statistical significance of score differences
        
        Args:
            openai_scores: List of OpenAI scores
            local_ai_scores: List of Local AI scores
            
        Returns:
            Statistical significance test results
        """
        if len(openai_scores) != len(local_ai_scores):
            raise ValueError("Score lists must have the same length")
        
        if len(openai_scores) < 2:
            return {
                'p_value': 1.0,
                'is_significant': False,
                'confidence_level': self.confidence_level,
                'test_type': 'insufficient_data'
            }
        
        # Perform paired t-test
        try:
            t_statistic, p_value = stats.ttest_rel(openai_scores, local_ai_scores)
            
            # Determine significance
            alpha = 1 - self.confidence_level
            is_significant = bool(p_value < alpha)  # Convert numpy bool to Python bool
            
            return {
                'p_value': float(p_value),
                't_statistic': float(t_statistic),
                'is_significant': is_significant,
                'confidence_level': self.confidence_level,
                'test_type': 'paired_t_test',
                'alpha': alpha
            }
        
        except Exception as e:
            logger.error(f"Statistical test failed: {e}")
            return {
                'p_value': 1.0,
                'is_significant': False,
                'confidence_level': self.confidence_level,
                'test_type': 'failed',
                'error': str(e)
            }
    
    def set_quality_baseline(self, baseline_score: float):
        """Set quality baseline for comparison"""
        self.baseline_score = max(0.0, min(1.0, baseline_score))
        logger.info(f"Quality baseline set to {self.baseline_score}")
    
    def compare_against_baseline(self, test_score: float) -> Dict[str, Any]:
        """
        Compare score against baseline
        
        Args:
            test_score: Score to compare against baseline
            
        Returns:
            Baseline comparison results
        """
        if self.baseline_score is None:
            raise ValueError("Baseline score not set. Use set_quality_baseline() first.")
        
        percentage_of_baseline = (test_score / self.baseline_score) * 100
        meets_threshold = test_score >= (self.baseline_score * 0.85)  # 85% of baseline
        
        return {
            'baseline_score': self.baseline_score,
            'test_score': test_score,
            'percentage_of_baseline': percentage_of_baseline,
            'meets_threshold': meets_threshold,
            'score_difference': test_score - self.baseline_score,
            'threshold_used': 0.85
        }
    
    def run_continuous_ab_test(self, openai_generator, local_ai_generator, 
                              test_prompts: List[str], num_iterations: int = 100) -> Dict[str, Any]:
        """
        Run continuous A/B test with live response generation
        
        Args:
            openai_generator: Function that generates OpenAI responses
            local_ai_generator: Function that generates Local AI responses
            test_prompts: List of test prompts
            num_iterations: Number of test iterations
            
        Returns:
            Continuous A/B test results
        """
        results = []
        
        for i in range(num_iterations):
            # Select random prompt
            import random
            prompt = random.choice(test_prompts)
            
            try:
                # Generate responses
                openai_response = openai_generator(prompt)
                local_ai_response = local_ai_generator(prompt)
                
                # Compare responses
                comparison = self.compare_responses(openai_response, local_ai_response)
                comparison['prompt'] = prompt
                comparison['iteration'] = i + 1
                
                results.append(comparison)
                
                logger.info(f"Completed iteration {i+1}/{num_iterations}")
                
            except Exception as e:
                logger.error(f"Error in iteration {i+1}: {e}")
                continue
        
        # Calculate summary
        summary = self._calculate_summary_statistics(results)
        
        return {
            'test_results': results,
            'summary': summary,
            'test_metadata': {
                'total_iterations': num_iterations,
                'successful_iterations': len(results),
                'test_prompts_used': len(test_prompts),
                'timestamp': datetime.now()
            }
        }