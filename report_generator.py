# Report Generator for IPL Match Predictor
import pandas as pd
import numpy as np
from datetime import datetime
import os
from fpdf import FPDF
import json
from io import BytesIO, StringIO

class ReportGenerator:
    def __init__(self):
        self.report_data = []
        
    def generate_prediction_report(self, prediction_results, team_stats, venue_stats):
        """Generate comprehensive prediction report"""
        try:
            report = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total_predictions': len(prediction_results),
                'predictions': [],
                'summary': {},
                'team_analysis': {},
                'venue_analysis': {}
            }
            
            # Process each prediction
            for result in prediction_results:
                pred_data = {
                    'match_id': result.get('match_id', 'N/A'),
                    'team1': result.get('team1', 'N/A'),
                    'team2': result.get('team2', 'N/A'),
                    'predicted_winner': result.get('predicted_winner', 'N/A'),
                    'confidence': result.get('confidence', 0.0),
                    'actual_winner': result.get('actual_winner', 'N/A'),
                    'correct': result.get('correct', False),
                    'venue': result.get('venue', 'N/A'),
                    'toss_winner': result.get('toss_winner', 'N/A'),
                    'toss_decision': result.get('toss_decision', 'N/A'),
                    'prediction_time': result.get('prediction_time', 'N/A')
                }
                report['predictions'].append(pred_data)
            
            # Generate summary statistics
            if prediction_results:
                total_predictions = len(prediction_results)
                correct_predictions = sum(1 for r in prediction_results if r.get('correct', False))
                accuracy = (correct_predictions / total_predictions * 100) if total_predictions > 0 else 0
                
                avg_confidence = np.mean([r.get('confidence', 0.5) for r in prediction_results])
                
                report['summary'] = {
                    'total_predictions': total_predictions,
                    'correct_predictions': correct_predictions,
                    'incorrect_predictions': total_predictions - correct_predictions,
                    'accuracy_percentage': round(accuracy, 2),
                    'average_confidence': round(avg_confidence, 3)
                }
            
            # Add team analysis
            if team_stats:
                report['team_analysis'] = {
                    'total_teams': len(team_stats),
                    'team_performance': {}
                }
                
                for team, stats in team_stats.items():
                    report['team_analysis']['team_performance'][team] = {
                        'total_matches': stats.get('total_matches', 0),
                        'wins': stats.get('wins', 0),
                        'win_rate': round(stats.get('win_rate', 0), 2),
                        'recent_form': round(stats.get('recent_form', 0), 2)
                    }
            
            # Add venue analysis
            if venue_stats:
                report['venue_analysis'] = {
                    'total_venues': len(venue_stats),
                    'venue_performance': {}
                }
                
                for venue, stats in venue_stats.items():
                    report['venue_analysis']['venue_performance'][venue] = {
                        'total_matches': stats.get('total_matches', 0),
                        'bat_first_win_rate': round(stats.get('bat_first_win_rate', 0), 2)
                    }
            
            self.report_data = report
            return report
            
        except Exception as e:
            print(f"Error generating prediction report: {e}")
            return None
    
    def export_to_csv(self, return_bytes=False):
        # Only export the predictions list, not the whole report dict
        predictions = self.report_data.get('predictions', []) if isinstance(self.report_data, dict) else self.report_data
        df = pd.DataFrame(predictions)
        if return_bytes:
            csv_buffer = StringIO()
            df.to_csv(csv_buffer, index=False)
            return csv_buffer.getvalue().encode('utf-8')
        else:
            df.to_csv("prediction_report.csv", index=False)

    def export_to_pdf(self, return_bytes=False, filename=None):
        """Export report data to PDF format, optionally returning bytes for download."""
        try:
            if not self.report_data:
                print("No report data available. Generate report first.")
                return False

            if filename is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"ipl_prediction_report_{timestamp}.pdf"

            pdf = FPDF()
            pdf.add_page()

            # Title
            pdf.set_font('Arial', 'B', 16)
            pdf.cell(0, 10, 'IPL Match Prediction Report', ln=True, align='C')
            pdf.ln(10)

            # Timestamp
            pdf.set_font('Arial', '', 10)
            pdf.cell(0, 10, f'Generated on: {self.report_data.get("timestamp", "N/A")}', ln=True)
            pdf.ln(5)

            # Summary Section
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, 'Summary Statistics', ln=True)
            pdf.ln(5)

            pdf.set_font('Arial', '', 10)
            if 'summary' in self.report_data:
                summary = self.report_data['summary']
                pdf.cell(0, 8, f'Total Predictions: {summary.get("total_predictions", 0)}', ln=True)
                pdf.cell(0, 8, f'Correct Predictions: {summary.get("correct_predictions", 0)}', ln=True)
                pdf.cell(0, 8, f'Accuracy: {summary.get("accuracy_percentage", 0)}%', ln=True)
                pdf.cell(0, 8, f'Average Confidence: {summary.get("average_confidence", 0)}', ln=True)
                pdf.ln(5)

            # Team Performance Section
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, 'Team Performance Analysis', ln=True)
            pdf.ln(5)

            if 'team_analysis' in self.report_data:
                pdf.set_font('Arial', '', 10)
                for team, stats in self.report_data['team_analysis'].get('team_performance', {}).items():
                    pdf.cell(0, 8, f'{team}:', ln=True)
                    pdf.cell(20, 8, '')
                    pdf.cell(0, 8, f'Win Rate: {stats.get("win_rate", 0)}%', ln=True)
                    pdf.cell(20, 8, '')
                    pdf.cell(0, 8, f'Recent Form: {stats.get("recent_form", 0)}%', ln=True)
                    pdf.ln(3)

            # Recent Predictions Section
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, 'Recent Predictions', ln=True)
            pdf.ln(5)

            if 'predictions' in self.report_data:
                pdf.set_font('Arial', '', 8)
                # Table header
                pdf.cell(40, 8, 'Teams', border=1)
                pdf.cell(30, 8, 'Predicted', border=1)
                pdf.cell(20, 8, 'Confidence', border=1)
                pdf.cell(20, 8, 'Correct', border=1)
                pdf.cell(30, 8, 'Venue', border=1)
                pdf.ln()

                # Table data (show last 10 predictions)
                recent_predictions = self.report_data['predictions'][-10:]
                for pred in recent_predictions:
                    teams = f"{pred.get('team1', 'N/A')} vs {pred.get('team2', 'N/A')}"
                    pdf.cell(40, 8, teams[:38], border=1)
                    pdf.cell(30, 8, pred.get('predicted_winner', 'N/A')[:28], border=1)
                    pdf.cell(20, 8, f"{pred.get('confidence', 0):.2f}", border=1)
                    pdf.cell(20, 8, str(pred.get('correct', False)), border=1)
                    pdf.cell(30, 8, pred.get('venue', 'N/A')[:28], border=1)
                    pdf.ln()

            if return_bytes:
                pdf_buffer = BytesIO()
                pdf.output(pdf_buffer)
                pdf_buffer.seek(0)
                return pdf_buffer.read()
            else:
                pdf.output(filename)
                print(f"Report exported to PDF: {filename}")
                return True

        except Exception as e:
            print(f"Error exporting to PDF: {e}")
            return
    
    def export_to_excel(self, return_bytes=False):
        predictions = self.report_data.get('predictions', []) if isinstance(self.report_data, dict) else self.report_data
        df = pd.DataFrame(predictions)
        if return_bytes:
            excel_buffer = BytesIO()
            df.to_excel(excel_buffer, index=False)
            excel_buffer.seek(0)
            return excel_buffer.read()
        else:
            df.to_excel("prediction_report.xlsx", index=False)

    def generate_match_prediction_report(self, match_data, prediction_result, team_stats, venue_stats):
        """Generate detailed report for a single match prediction"""
        try:
            report = {
                'match_info': match_data,
                'prediction': prediction_result,
                'team_analysis': {},
                'venue_analysis': {},
                'prediction_factors': {},
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # Add team analysis
            for team in [match_data.get('team1'), match_data.get('team2')]:
                if team and team in team_stats:
                    report['team_analysis'][team] = {
                        'win_rate': team_stats[team].get('win_rate', 0),
                        'recent_form': team_stats[team].get('recent_form', 0),
                        'venue_performance': team_stats[team].get('venue_performance', {}).get(match_data.get('venue', ''), 0)
                    }
            
            # Add venue analysis
            venue = match_data.get('venue')
            if venue and venue in venue_stats:
                report['venue_analysis'] = {
                    'total_matches': venue_stats[venue].get('total_matches', 0),
                    'bat_first_win_rate': venue_stats[venue].get('bat_first_win_rate', 0),
                    'team_performance': venue_stats[venue].get('team_performance', {})
                }
            
            # Add prediction factors
            report['prediction_factors'] = {
                'team_strength': 'Based on historical win rates and recent form',
                'venue_advantage': 'Considers team performance at specific venues',
                'toss_impact': 'Historical toss winner success rates',
                'head_to_head': 'Previous encounters between teams'
            }
            
            return report
            
        except Exception as e:
            print(f"Error generating match prediction report: {e}")
            return None

def create_sample_prediction_data():
    """Create sample prediction data for testing"""
    sample_data = [
        {
            'match_id': 1,
            'team1': 'Mumbai Indians',
            'team2': 'Chennai Super Kings',
            'predicted_winner': 'Mumbai Indians',
            'confidence': 0.75,
            'actual_winner': 'Mumbai Indians',
            'correct': True,
            'venue': 'Wankhede Stadium',
            'toss_winner': 'Mumbai Indians',
            'toss_decision': 'bat',
            'prediction_time': '2024-01-15 14:30:00'
        },
        {
            'match_id': 2,
            'team1': 'Royal Challengers Bangalore',
            'team2': 'Kolkata Knight Riders',
            'predicted_winner': 'Kolkata Knight Riders',
            'confidence': 0.68,
            'actual_winner': 'Royal Challengers Bangalore',
            'correct': False,
            'venue': 'M Chinnaswamy Stadium',
            'toss_winner': 'Royal Challengers Bangalore',
            'toss_decision': 'field',
            'prediction_time': '2024-01-16 19:30:00'
        }
    ]
    
    return sample_data

if __name__ == "__main__":
    # Test the report generator
    generator = ReportGenerator()
    
    # Create sample data
    sample_predictions = create_sample_prediction_data()
    
    # Generate report
    report = generator.generate_prediction_report(sample_predictions, {}, {})
    
    if report:
        # Export to different formats
        generator.export_to_csv()
        generator.export_to_pdf()
        generator.export_to_excel()
        
        print("Report generation and export completed successfully!")
