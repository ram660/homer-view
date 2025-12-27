import pandas as pd
import json
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime
import re

"""
Multi-Source User Insights Analyzer for HomerView

Purpose: Scalable system to analyze user conversations from multiple sources
(Reddit, Facebook, Kijiji, etc.) and generate consolidated insights.

Data Sources:
- Reddit (r/DIY, r/HomeImprovement, r/HomeMaintenance, r/Plumbing, r/fixit)
- Facebook (groups, posts - future)
- Kijiji (listings, inquiries - future)
- Other sources (Instagram, TikTok comments, etc. - future)

Output:
- Consolidated user insights
- Workflow priority rankings
- Pain point analysis
- Content recommendations
- Documentation updates
"""

class UserInsightsAnalyzer:
    """
    Flexible analyzer that can process data from multiple sources
    """
    
    def __init__(self, output_dir='insights_output'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Workflow keywords (adaptable across sources)
        self.workflow_keywords = {
            'Material Calculator': [
                'how much', 'how many', 'quantity', 'square feet', 'gallons', 
                'paint needed', 'tiles needed', 'coverage', 'calculate', 'measure'
            ],
            'Design Studio': [
                'design', 'style', 'color', 'look like', 'aesthetic', 'modern', 
                'rustic', 'renovation', 'transform', 'before after'
            ],
            'Fix & Repair': [
                'fix', 'repair', 'broken', 'leak', 'crack', 'damage', 'problem', 
                'issue', 'help', 'not working', 'diagnose'
            ],
            'Product Comparison': [
                'which', 'vs', 'better', 'recommend', 'best', 'brand', 'compare',
                'quality', 'worth it'
            ],
            'Cost Estimator': [
                'cost', 'price', 'budget', 'expensive', 'cheap', 'afford', 
                'spend', 'worth', 'how much cost'
            ],
            'Installation Assessment': [
                'diy', 'install', 'how to', 'myself', 'professional', 'contractor', 
                'difficult', 'can i do', 'should i hire'
            ],
            'Buyer Report': [
                'buying', 'purchase', 'house', 'inspection', 'worth it', 
                'good deal', 'fixer upper'
            ],
            'Space Filler': [
                'furniture', 'layout', 'empty', 'fill', 'organize', 'space',
                'furnish', 'decorate'
            ]
        }
        
        # Pain point keywords
        self.pain_point_keywords = {
            'Uncertainty': ['don\'t know', 'not sure', 'confused', 'help', 'no idea', 'uncertain'],
            'Fear of Mistakes': ['mistake', 'wrong', 'mess up', 'screw up', 'damage', 'ruin'],
            'Cost Concerns': ['expensive', 'afford', 'budget', 'cheap', 'save money'],
            'DIY vs Pro': ['should i hire', 'need a professional', 'can i do this myself', 'too difficult'],
            'Material Waste': ['leftover', 'extra', 'too much', 'over bought', 'waste']
        }
        
        # Data source configurations
        self.source_configs = {
            'reddit': {
                'title_column': 'title',
                'text_column': 'body',
                'source_column': 'subreddit',
                'weight': 1.0  # Can adjust importance of different sources
            },
            'facebook': {
                'title_column': 'post_title',
                'text_column': 'post_content',
                'source_column': 'group_name',
                'weight': 1.0
            },
            'kijiji': {
                'title_column': 'listing_title',
                'text_column': 'description',
                'source_column': 'category',
                'weight': 0.8  # Listings might be less conversational
            },
            # Add more sources as needed
        }
        
        self.all_data = []
        self.insights = {}
        
    def load_data(self, file_path, source_type='reddit'):
        """
        Load data from any source with flexible column mapping
        """
        try:
            df = pd.read_csv(file_path)
            
            # Get source configuration
            config = self.source_configs.get(source_type, self.source_configs['reddit'])
            
            # Standardize columns
            standardized_df = pd.DataFrame()
            standardized_df['title'] = df.get(config['title_column'], '')
            standardized_df['text'] = df.get(config['text_column'], '')
            standardized_df['source'] = df.get(config['source_column'], source_type)
            standardized_df['source_type'] = source_type
            standardized_df['weight'] = config['weight']
            
            self.all_data.append(standardized_df)
            
            print(f"✓ Loaded {len(df)} rows from {source_type}: {file_path}")
            return len(df)
            
        except Exception as e:
            print(f"✗ Error loading {file_path}: {e}")
            return 0
    
    def analyze_workflows(self):
        """
        Analyze workflow relevance across all data sources
        """
        if not self.all_data:
            print("No data loaded yet!")
            return
        
        combined_df = pd.concat(self.all_data, ignore_index=True)
        total_conversations = len(combined_df)
        
        workflow_matches = {workflow: {'count': 0, 'weighted_count': 0, 'examples': []} 
                           for workflow in self.workflow_keywords}
        
        for idx, row in combined_df.iterrows():
            text = (str(row['title']) + ' ' + str(row['text'])).lower()
            weight = row.get('weight', 1.0)
            
            for workflow, keywords in self.workflow_keywords.items():
                if any(keyword in text for keyword in keywords):
                    workflow_matches[workflow]['count'] += 1
                    workflow_matches[workflow]['weighted_count'] += weight
                    
                    # Collect examples (max 5 per workflow)
                    if len(workflow_matches[workflow]['examples']) < 5:
                        workflow_matches[workflow]['examples'].append({
                            'source': row['source'],
                            'source_type': row['source_type'],
                            'title': row['title'][:100]
                        })
        
        # Calculate percentages
        for workflow, data in workflow_matches.items():
            data['percentage'] = (data['count'] / total_conversations) * 100
            data['weighted_percentage'] = (data['weighted_count'] / total_conversations) * 100
        
        self.insights['workflows'] = workflow_matches
        self.insights['total_conversations'] = total_conversations
        
        return workflow_matches
    
    def analyze_pain_points(self):
        """
        Analyze pain points across all data sources
        """
        if not self.all_data:
            return
        
        combined_df = pd.concat(self.all_data, ignore_index=True)
        
        pain_point_matches = {pain: {'count': 0, 'examples': []} 
                             for pain in self.pain_point_keywords}
        
        for idx, row in combined_df.iterrows():
            text = (str(row['title']) + ' ' + str(row['text'])).lower()
            
            for pain, keywords in self.pain_point_keywords.items():
                if any(keyword in text for keyword in keywords):
                    pain_point_matches[pain]['count'] += 1
                    
                    if len(pain_point_matches[pain]['examples']) < 5:
                        pain_point_matches[pain]['examples'].append({
                            'source': row['source'],
                            'source_type': row['source_type'],
                            'title': row['title'][:100],
                            'snippet': str(row['text'])[:200]
                        })
        
        self.insights['pain_points'] = pain_point_matches
        return pain_point_matches
    
    def generate_report(self):
        """
        Generate comprehensive insights report
        """
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_conversations': self.insights.get('total_conversations', 0),
            'data_sources': self._get_source_summary(),
            'workflow_priorities': self._get_workflow_priorities(),
            'pain_points': self._get_pain_point_summary(),
            'recommendations': self._generate_recommendations()
        }
        
        # Save to JSON
        output_file = self.output_dir / f'insights_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✅ Report saved to: {output_file}")
        return report
    
    def _get_source_summary(self):
        """Get summary of all data sources"""
        if not self.all_data:
            return {}
        
        combined_df = pd.concat(self.all_data, ignore_index=True)
        summary = combined_df.groupby('source_type').size().to_dict()
        return summary
    
    def _get_workflow_priorities(self):
        """Get workflow priority ranking"""
        workflows = self.insights.get('workflows', {})
        
        # Sort by weighted percentage
        sorted_workflows = sorted(
            workflows.items(), 
            key=lambda x: x[1]['weighted_percentage'], 
            reverse=True
        )
        
        return [
            {
                'workflow': name,
                'percentage': data['percentage'],
                'weighted_percentage': data['weighted_percentage'],
                'priority': self._get_priority_level(data['percentage'])
            }
            for name, data in sorted_workflows
        ]
    
    def _get_priority_level(self, percentage):
        """Determine priority level based on percentage"""
        if percentage >= 50:
            return 'CRITICAL'
        elif percentage >= 25:
            return 'HIGH'
        elif percentage >= 15:
            return 'MEDIUM'
        else:
            return 'STANDARD'
    
    def _get_pain_point_summary(self):
        """Get pain point summary"""
        pain_points = self.insights.get('pain_points', {})
        total = self.insights.get('total_conversations', 1)
        
        return [
            {
                'pain_point': name,
                'count': data['count'],
                'percentage': (data['count'] / total) * 100
            }
            for name, data in sorted(pain_points.items(), key=lambda x: x[1]['count'], reverse=True)
        ]
    
    def _generate_recommendations(self):
        """Generate actionable recommendations"""
        workflows = self.insights.get('workflows', {})
        
        # Get top 3 workflows
        top_workflows = sorted(
            workflows.items(),
            key=lambda x: x[1]['percentage'],
            reverse=True
        )[:3]
        
        recommendations = {
            'workflow_showcase_order': [name for name, _ in top_workflows],
            'hero_messaging': self._recommend_hero_message(),
            'content_priorities': self._recommend_content_priorities()
        }
        
        return recommendations
    
    def _recommend_hero_message(self):
        """Recommend hero message based on top pain points"""
        pain_points = self.insights.get('pain_points', {})
        
        if not pain_points:
            return "Professional renovation planning powered by Google AI"
        
        # Get top pain point
        top_pain = max(pain_points.items(), key=lambda x: x[1]['count'])[0]
        
        messages = {
            'Uncertainty': "Stop Guessing. Start Planning.",
            'Fear of Mistakes': "Avoid Costly Mistakes with AI-Powered Guidance",
            'Cost Concerns': "Save Money on Every Project with Smart Planning",
            'DIY vs Pro': "Know When to DIY and When to Hire a Pro",
            'Material Waste': "Never Over-Buy Materials Again"
        }
        
        return messages.get(top_pain, "Professional renovation planning powered by Google AI")
    
    def _recommend_content_priorities(self):
        """Recommend content creation priorities"""
        workflows = self.insights.get('workflows', {})
        
        # Top 5 workflows for content creation
        top_5 = sorted(
            workflows.items(),
            key=lambda x: x[1]['percentage'],
            reverse=True
        )[:5]
        
        return [
            {
                'workflow': name,
                'content_idea': f"How to use {name} for home projects",
                'priority': data['percentage']
            }
            for name, data in top_5
        ]


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("="*100)
    print("MULTI-SOURCE USER INSIGHTS ANALYZER FOR HOMERVIEW")
    print("="*100)
    print()
    
    # Initialize analyzer
    analyzer = UserInsightsAnalyzer(output_dir='insights_output')
    
    # Load Reddit data (existing)
    print("📊 Loading Reddit data...")
    reddit_files = [
        'test-data/home_improvement_data_DIY.csv',
        'test-data/home_improvement_data_HomeImprovement.csv',
        'test-data/home_improvement_data_HomeMaintenance.csv',
        'test-data/home_improvement_data_Plumbing.csv',
        'test-data/home_improvement_data_fixit.csv'
    ]
    
    for file in reddit_files:
        analyzer.load_data(file, source_type='reddit')
    
    # TODO: Load Facebook data when available
    # facebook_files = ['test-data/facebook_home_improvement.csv']
    # for file in facebook_files:
    #     analyzer.load_data(file, source_type='facebook')
    
    # TODO: Load Kijiji data when available
    # kijiji_files = ['test-data/kijiji_home_services.csv']
    # for file in kijiji_files:
    #     analyzer.load_data(file, source_type='kijiji')
    
    print()
    print("="*100)
    print("ANALYZING DATA...")
    print("="*100)
    print()
    
    # Run analysis
    print("🎯 Analyzing workflow relevance...")
    workflows = analyzer.analyze_workflows()
    
    print("\n💡 Analyzing pain points...")
    pain_points = analyzer.analyze_pain_points()
    
    print("\n📈 Generating consolidated report...")
    report = analyzer.generate_report()
    
    # Print summary
    print("\n" + "="*100)
    print("WORKFLOW PRIORITIES (MULTI-SOURCE)")
    print("="*100)
    
    for item in report['workflow_priorities']:
        priority_emoji = {
            'CRITICAL': '🔴',
            'HIGH': '🟠',
            'MEDIUM': '🟡',
            'STANDARD': '🟢'
        }.get(item['priority'], '⚪')
        
        print(f"{priority_emoji} {item['workflow']:30} {item['percentage']:5.1f}% | Priority: {item['priority']}")
    
    print("\n" + "="*100)
    print("RECOMMENDATIONS")
    print("="*100)
    
    print(f"\n📌 Recommended Workflow Order:")
    for i, workflow in enumerate(report['recommendations']['workflow_showcase_order'], 1):
        print(f"   {i}. {workflow}")
    
    print(f"\n💬 Recommended Hero Message:")
    print(f"   \"{report['recommendations']['hero_messaging']}\"")
    
    print("\n✅ Analysis complete! Check insights_output/ for detailed report.")
